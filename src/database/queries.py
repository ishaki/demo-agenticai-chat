"""
SQL query templates and helper functions.
Provides parameterized queries for all database operations.
"""

from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from loguru import logger


class MaterialQueries:
    """Queries for Materials table."""

    @staticmethod
    def search_by_name(session: Session, search_term: str, include_inactive: bool = False) -> List[Dict[str, Any]]:
        """
        Search materials by name using fuzzy matching.

        Args:
            session: Database session
            search_term: Material name or partial name
            include_inactive: Include inactive materials in results

        Returns:
            List of material records
        """
        status_filter = "" if include_inactive else "AND Status = 'Active'"

        query = text(f"""
            SELECT
                MaterialID,
                MaterialCode,
                MaterialName,
                Description,
                UnitPrice,
                UnitOfMeasure,
                PreferredSupplierID,
                Status
            FROM dbo.Materials
            WHERE MaterialName LIKE :search_term
            {status_filter}
            ORDER BY
                CASE
                    WHEN MaterialName = :exact_term THEN 1
                    WHEN MaterialName LIKE :exact_term + '%' THEN 2
                    ELSE 3
                END,
                MaterialName
        """)

        result = session.execute(
            query,
            {
                "search_term": f"%{search_term}%",
                "exact_term": search_term
            }
        )

        materials = [dict(row._mapping) for row in result]
        logger.info(f"Found {len(materials)} materials matching '{search_term}'")
        return materials

    @staticmethod
    def get_by_id(session: Session, material_id: int) -> Optional[Dict[str, Any]]:
        """
        Get material by ID.

        Args:
            session: Database session
            material_id: Material ID

        Returns:
            Material record or None
        """
        query = text("""
            SELECT
                MaterialID,
                MaterialCode,
                MaterialName,
                Description,
                UnitPrice,
                UnitOfMeasure,
                PreferredSupplierID,
                Status
            FROM dbo.Materials
            WHERE MaterialID = :material_id
        """)

        result = session.execute(query, {"material_id": material_id})
        row = result.fetchone()

        return dict(row._mapping) if row else None

    @staticmethod
    def get_preferred_supplier(session: Session, material_id: int) -> Optional[Dict[str, Any]]:
        """
        Get preferred supplier for a material.

        Args:
            session: Database session
            material_id: Material ID

        Returns:
            Supplier record or None
        """
        query = text("""
            SELECT
                S.SupplierID,
                S.Name,
                S.ContactEmail,
                S.ContactPhone,
                S.Status
            FROM dbo.Materials M
            INNER JOIN dbo.Suppliers S ON M.PreferredSupplierID = S.SupplierID
            WHERE M.MaterialID = :material_id
        """)

        result = session.execute(query, {"material_id": material_id})
        row = result.fetchone()

        return dict(row._mapping) if row else None


class SupplierQueries:
    """Queries for Suppliers table."""

    @staticmethod
    def search_by_name(session: Session, search_term: str, include_inactive: bool = False) -> List[Dict[str, Any]]:
        """
        Search suppliers by name.

        Args:
            session: Database session
            search_term: Supplier name or partial name
            include_inactive: Include inactive suppliers

        Returns:
            List of supplier records
        """
        status_filter = "" if include_inactive else "AND Status = 'Active'"

        query = text(f"""
            SELECT
                SupplierID,
                Name,
                ContactEmail,
                ContactPhone,
                Status
            FROM dbo.Suppliers
            WHERE Name LIKE :search_term
            {status_filter}
            ORDER BY Name
        """)

        result = session.execute(query, {"search_term": f"%{search_term}%"})
        suppliers = [dict(row._mapping) for row in result]

        logger.info(f"Found {len(suppliers)} suppliers matching '{search_term}'")
        return suppliers

    @staticmethod
    def get_by_id(session: Session, supplier_id: int) -> Optional[Dict[str, Any]]:
        """
        Get supplier by ID.

        Args:
            session: Database session
            supplier_id: Supplier ID

        Returns:
            Supplier record or None
        """
        query = text("""
            SELECT
                SupplierID,
                Name,
                ContactEmail,
                ContactPhone,
                Status
            FROM dbo.Suppliers
            WHERE SupplierID = :supplier_id
        """)

        result = session.execute(query, {"supplier_id": supplier_id})
        row = result.fetchone()

        return dict(row._mapping) if row else None


class PRQueries:
    """Queries for PurchaseRequisitions table."""

    @staticmethod
    def check_duplicates(
        session: Session,
        material_id: int,
        hours_back: int = 24
    ) -> List[Dict[str, Any]]:
        """
        Check for duplicate PRs within specified time window.

        Args:
            session: Database session
            material_id: Material ID to check
            hours_back: Number of hours to look back (default: 24)

        Returns:
            List of existing PRs for the same material
        """
        cutoff_time = datetime.now() - timedelta(hours=hours_back)

        query = text("""
            SELECT
                PRID,
                PRNumber,
                MaterialID,
                Quantity,
                TotalEstimatedCost,
                Status,
                RequestedBy,
                RequestedAt
            FROM dbo.PurchaseRequisitions
            WHERE MaterialID = :material_id
              AND Status = 'Pending'
              AND RequestedAt >= :cutoff_time
            ORDER BY RequestedAt DESC
        """)

        result = session.execute(
            query,
            {
                "material_id": material_id,
                "cutoff_time": cutoff_time
            }
        )

        duplicates = [dict(row._mapping) for row in result]

        if duplicates:
            logger.warning(f"Found {len(duplicates)} potential duplicate PRs for MaterialID {material_id}")

        return duplicates

    @staticmethod
    def create_pr(
        session: Session,
        material_id: int,
        quantity: float,
        requested_supplier_id: Optional[int],
        requested_by: str
    ) -> Dict[str, Any]:
        """
        Create a new Purchase Requisition with snapshot pricing.

        Args:
            session: Database session
            material_id: Material ID
            quantity: Quantity to requisition
            requested_supplier_id: Supplier ID (optional, uses preferred if None)
            requested_by: Username/email of requester

        Returns:
            Created PR record with PRNumber
        """
        # Step 1: Insert the PR using OUTPUT clause to get PRID
        insert_query = text("""
            INSERT INTO dbo.PurchaseRequisitions (
                MaterialID,
                Quantity,
                UnitPriceAtTime,
                RequestedSupplierID,
                RequestedBy
            )
            OUTPUT INSERTED.PRID
            SELECT
                :material_id,
                :quantity,
                M.UnitPrice,  -- Snapshot current price
                COALESCE(:requested_supplier_id, M.PreferredSupplierID),
                :requested_by
            FROM dbo.Materials M
            WHERE M.MaterialID = :material_id
        """)

        # Execute INSERT and get the PRID from OUTPUT
        result = session.execute(
            insert_query,
            {
                "material_id": material_id,
                "quantity": quantity,
                "requested_supplier_id": requested_supplier_id,
                "requested_by": requested_by
            }
        )
        
        # Get the inserted PRID from OUTPUT clause
        prid_result = result.fetchone()
        if not prid_result:
            raise RuntimeError("Failed to create Purchase Requisition - no PRID returned from OUTPUT clause")
        
        # Extract PRID from the result row
        # OUTPUT INSERTED.PRID returns a single column, access by index
        prid = prid_result[0]
        
        # Commit the transaction so SCOPE_IDENTITY() works, or use the PRID we got
        session.flush()  # Flush to ensure INSERT is committed within transaction
        
        # Step 2: Fetch the complete created record with material and supplier details
        select_query = text("""
            SELECT
                PR.PRID,
                PR.PRNumber,
                PR.MaterialID,
                PR.Quantity,
                PR.UnitPriceAtTime,
                PR.TotalEstimatedCost,
                PR.RequestedSupplierID,
                PR.Status,
                PR.RequestedBy,
                PR.RequestedAt,
                M.MaterialName,
                M.MaterialCode,
                M.UnitOfMeasure,
                S.Name AS SupplierName
            FROM dbo.PurchaseRequisitions PR
            INNER JOIN dbo.Materials M ON PR.MaterialID = M.MaterialID
            LEFT JOIN dbo.Suppliers S ON PR.RequestedSupplierID = S.SupplierID
            WHERE PR.PRID = :prid
        """)

        result = session.execute(select_query, {"prid": prid})
        pr_record = result.fetchone()

        if not pr_record:
            raise RuntimeError(f"Failed to retrieve created Purchase Requisition with PRID {prid}")

        pr_data = dict(pr_record._mapping)
        logger.info(f"Created PR {pr_data['PRNumber']} for MaterialID {material_id}")

        return pr_data

    @staticmethod
    def get_by_pr_number(session: Session, pr_number: str) -> Optional[Dict[str, Any]]:
        """
        Get PR by PR Number.

        Args:
            session: Database session
            pr_number: PR Number (e.g., PR-00001)

        Returns:
            PR record with material and supplier details
        """
        query = text("""
            SELECT
                PR.PRID,
                PR.PRNumber,
                PR.MaterialID,
                M.MaterialName,
                M.MaterialCode,
                PR.Quantity,
                PR.UnitPriceAtTime,
                PR.TotalEstimatedCost,
                PR.RequestedSupplierID,
                S.Name AS SupplierName,
                PR.Status,
                PR.RequestedBy,
                PR.RequestedAt,
                PR.ApprovedBy,
                PR.ApprovedAt
            FROM dbo.PurchaseRequisitions PR
            INNER JOIN dbo.Materials M ON PR.MaterialID = M.MaterialID
            LEFT JOIN dbo.Suppliers S ON PR.RequestedSupplierID = S.SupplierID
            WHERE PR.PRNumber = :pr_number
        """)

        result = session.execute(query, {"pr_number": pr_number})
        row = result.fetchone()

        return dict(row._mapping) if row else None

    @staticmethod
    def get_last_pr_for_material(
        session: Session,
        material_id: int,
        requested_by: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Get the most recent PR for a material (optionally filtered by user).

        Args:
            session: Database session
            material_id: Material ID
            requested_by: Optional user filter

        Returns:
            Most recent PR record or None
        """
        query_conditions = "WHERE PR.MaterialID = :material_id"
        params = {"material_id": material_id}

        if requested_by:
            query_conditions += " AND PR.RequestedBy = :requested_by"
            params["requested_by"] = requested_by

        query = text(f"""
            SELECT TOP 1
                PR.PRID,
                PR.PRNumber,
                PR.MaterialID,
                PR.RequestedSupplierID,
                S.Name AS SupplierName,
                PR.Quantity,
                PR.RequestedAt,
                PR.Status
            FROM dbo.PurchaseRequisitions PR
            LEFT JOIN dbo.Suppliers S ON PR.RequestedSupplierID = S.SupplierID
            {query_conditions}
            ORDER BY PR.RequestedAt DESC
        """)

        result = session.execute(query, params)
        row = result.fetchone()

        return dict(row._mapping) if row else None


# If run directly, demonstrate query usage
if __name__ == "__main__":
    from src.database.connection import db_manager

    logger.info("Testing database queries...")

    with db_manager.session_scope() as session:
        # Test material search
        print("\n=== Testing Material Search ===")
        materials = MaterialQueries.search_by_name(session, "steel")
        for mat in materials[:5]:
            print(f"  {mat['MaterialCode']}: {mat['MaterialName']} - ${mat['UnitPrice']}")

        # Test supplier search
        print("\n=== Testing Supplier Search ===")
        suppliers = SupplierQueries.search_by_name(session, "ABC")
        for sup in suppliers:
            print(f"  {sup['Name']} ({sup['Status']})")

        # Test duplicate check
        print("\n=== Testing Duplicate Check ===")
        duplicates = PRQueries.check_duplicates(session, material_id=1)
        if duplicates:
            for dup in duplicates:
                print(f"  {dup['PRNumber']}: Qty {dup['Quantity']} - {dup['Status']}")
        else:
            print("  No duplicates found")

    print("\n✓ Query tests completed!")
