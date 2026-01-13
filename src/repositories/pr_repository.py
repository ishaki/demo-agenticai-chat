"""
Purchase Requisition Repository - Data access layer for PurchaseRequisitions table.
Provides methods for duplicate detection, PR creation, and retrieval.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from loguru import logger

from src.database.queries import PRQueries


class PRRepository:
    """Repository for Purchase Requisition data access operations."""

    def __init__(self, session: Session):
        """
        Initialize repository with database session.

        Args:
            session: SQLAlchemy database session
        """
        self.session = session

    def check_duplicates(
        self,
        material_id: int,
        hours_back: int = 24
    ) -> List[Dict[str, Any]]:
        """
        Check for duplicate pending PRs within specified time window.

        Args:
            material_id: Material ID to check
            hours_back: Number of hours to look back (default: 24)

        Returns:
            List of existing pending PRs for the same material
        """
        duplicates = PRQueries.check_duplicates(
            self.session,
            material_id,
            hours_back
        )

        if duplicates:
            logger.warning(
                f"Found {len(duplicates)} duplicate PR(s) for MaterialID {material_id} "
                f"within last {hours_back} hours"
            )
            for dup in duplicates:
                logger.debug(
                    f"  - {dup['PRNumber']}: Qty {dup['Quantity']}, "
                    f"Requested by {dup['RequestedBy']} at {dup['RequestedAt']}"
                )
        else:
            logger.info(
                f"No duplicate PRs found for MaterialID {material_id} "
                f"within last {hours_back} hours"
            )

        return duplicates

    def has_recent_duplicate(
        self,
        material_id: int,
        hours_back: int = 24
    ) -> bool:
        """
        Quick check if duplicate PRs exist.

        Args:
            material_id: Material ID to check
            hours_back: Number of hours to look back

        Returns:
            True if duplicates exist, False otherwise
        """
        duplicates = self.check_duplicates(material_id, hours_back)
        return len(duplicates) > 0

    def create_pr(
        self,
        material_id: int,
        quantity: float,
        requested_by: str,
        requested_supplier_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Create a new Purchase Requisition with snapshot pricing.

        Args:
            material_id: Material ID
            quantity: Quantity to requisition
            requested_by: Username/email of requester
            requested_supplier_id: Supplier ID (optional, uses preferred if None)

        Returns:
            Created PR record with PRNumber

        Raises:
            RuntimeError: If PR creation fails
        """
        try:
            pr_record = PRQueries.create_pr(
                self.session,
                material_id,
                quantity,
                requested_supplier_id,
                requested_by
            )

            logger.info(
                f"Successfully created {pr_record['PRNumber']}: "
                f"MaterialID {material_id}, Qty {quantity}, "
                f"Total ${pr_record['TotalEstimatedCost']:.2f}"
            )

            return pr_record

        except Exception as e:
            logger.error(f"Failed to create PR: {e}")
            raise RuntimeError(f"PR creation failed: {str(e)}") from e

    def get_by_pr_number(self, pr_number: str) -> Optional[Dict[str, Any]]:
        """
        Get PR by PR Number with material and supplier details.

        Args:
            pr_number: PR Number (e.g., PR-00001)

        Returns:
            PR record with related data, or None if not found
        """
        pr = PRQueries.get_by_pr_number(self.session, pr_number)

        if pr:
            logger.debug(f"Retrieved {pr_number}: {pr['MaterialName']}")
        else:
            logger.warning(f"PR {pr_number} not found")

        return pr

    def get_last_pr_for_material(
        self,
        material_id: int,
        requested_by: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Get the most recent PR for a material.

        Args:
            material_id: Material ID
            requested_by: Optional user filter

        Returns:
            Most recent PR record or None
        """
        pr = PRQueries.get_last_pr_for_material(
            self.session,
            material_id,
            requested_by
        )

        if pr:
            logger.debug(
                f"Last PR for MaterialID {material_id}: "
                f"{pr['PRNumber']} with supplier {pr.get('SupplierName', 'N/A')}"
            )
        else:
            logger.debug(f"No previous PR found for MaterialID {material_id}")

        return pr

    def get_recent_prs(
        self,
        requested_by: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get recent PRs, optionally filtered by user or status.

        Args:
            requested_by: Filter by requester (optional)
            status: Filter by status (optional)
            limit: Maximum number of results

        Returns:
            List of recent PR records
        """
        # Note: This would require a new query method in PRQueries
        # For now, we'll return empty list as placeholder
        logger.info(
            f"Getting recent PRs: requested_by={requested_by}, "
            f"status={status}, limit={limit}"
        )
        # TODO: Implement PRQueries.get_recent_prs()
        return []

    def format_pr_summary(self, pr: Dict[str, Any]) -> str:
        """
        Format PR details as a human-readable summary.

        Args:
            pr: PR record from database

        Returns:
            Formatted summary string
        """
        summary = f"""
Purchase Requisition: {pr['PRNumber']}
─────────────────────────────────────
Material: {pr.get('MaterialName', 'N/A')} ({pr.get('MaterialCode', 'N/A')})
Quantity: {pr['Quantity']} {pr.get('UnitOfMeasure', 'units')}
Unit Price: ${pr['UnitPriceAtTime']:.2f}
Total Cost: ${pr['TotalEstimatedCost']:.2f}
Supplier: {pr.get('SupplierName', 'Default Supplier')}
Status: {pr['Status']}
Requested By: {pr['RequestedBy']}
Requested At: {pr['RequestedAt'].strftime('%Y-%m-%d %H:%M:%S') if isinstance(pr['RequestedAt'], datetime) else pr['RequestedAt']}
"""
        if pr.get('ApprovedBy'):
            summary += f"Approved By: {pr['ApprovedBy']}\n"
            if pr.get('ApprovedAt'):
                approved_at = pr['ApprovedAt']
                if isinstance(approved_at, datetime):
                    summary += f"Approved At: {approved_at.strftime('%Y-%m-%d %H:%M:%S')}\n"

        return summary.strip()

    def format_duplicate_warning(self, duplicates: List[Dict[str, Any]]) -> str:
        """
        Format duplicate PR warning message.

        Args:
            duplicates: List of duplicate PR records

        Returns:
            Formatted warning message
        """
        if not duplicates:
            return ""

        warning = "⚠️  DUPLICATE ALERT ⚠️\n\n"
        warning += f"Found {len(duplicates)} pending PR(s) for this material:\n\n"

        for dup in duplicates:
            requested_at = dup['RequestedAt']
            if isinstance(requested_at, datetime):
                time_str = requested_at.strftime('%Y-%m-%d %H:%M')
            else:
                time_str = str(requested_at)

            warning += f"• {dup['PRNumber']}: Qty {dup['Quantity']}, "
            warning += f"${dup['TotalEstimatedCost']:.2f}\n"
            warning += f"  Requested by {dup['RequestedBy']} on {time_str}\n\n"

        warning += "Do you still want to create a new PR for this material?"

        return warning


# Convenience factory function
def create_pr_repository(session: Session) -> PRRepository:
    """
    Factory function to create a PRRepository.

    Args:
        session: Database session

    Returns:
        PRRepository instance
    """
    return PRRepository(session)
