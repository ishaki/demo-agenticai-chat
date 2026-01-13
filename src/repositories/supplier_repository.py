"""
Supplier Repository - Data access layer for Suppliers table.
Provides methods for searching, retrieving, and validating suppliers.
"""

from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from loguru import logger

from src.database.queries import SupplierQueries


class SupplierRepository:
    """Repository for Supplier data access operations."""

    def __init__(self, session: Session):
        """
        Initialize repository with database session.

        Args:
            session: SQLAlchemy database session
        """
        self.session = session

    def search_by_name(
        self,
        search_term: str,
        include_inactive: bool = False,
        max_results: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search suppliers by name using fuzzy matching.

        Args:
            search_term: Supplier name or partial name
            include_inactive: Include inactive/suspended suppliers
            max_results: Maximum number of results to return

        Returns:
            List of supplier records
        """
        suppliers = SupplierQueries.search_by_name(
            self.session,
            search_term,
            include_inactive
        )

        # Limit results
        limited_results = suppliers[:max_results]

        logger.info(
            f"Supplier search for '{search_term}': "
            f"found {len(suppliers)} matches, returning {len(limited_results)}"
        )

        return limited_results

    def get_by_id(self, supplier_id: int) -> Optional[Dict[str, Any]]:
        """
        Get supplier by ID.

        Args:
            supplier_id: Supplier ID

        Returns:
            Supplier record or None if not found
        """
        supplier = SupplierQueries.get_by_id(self.session, supplier_id)

        if supplier:
            logger.debug(f"Retrieved supplier ID {supplier_id}: {supplier['Name']}")
        else:
            logger.warning(f"Supplier ID {supplier_id} not found")

        return supplier

    def validate_supplier_exists(self, supplier_id: int) -> bool:
        """
        Check if a supplier exists and is active.

        Args:
            supplier_id: Supplier ID to validate

        Returns:
            True if supplier exists and is active, False otherwise
        """
        supplier = self.get_by_id(supplier_id)

        if not supplier:
            return False

        is_active = supplier.get('Status') == 'Active'

        if not is_active:
            logger.warning(
                f"Supplier {supplier_id} exists but has status: {supplier.get('Status')}"
            )

        return is_active

    def find_best_match(self, search_term: str) -> Optional[Dict[str, Any]]:
        """
        Find the best matching supplier for a search term.
        Returns None if no clear match (to prompt user for clarification).

        Args:
            search_term: Supplier name to search

        Returns:
            Single supplier if exact match, None if ambiguous or not found
        """
        suppliers = self.search_by_name(search_term)

        if len(suppliers) == 0:
            logger.info(f"No suppliers found for '{search_term}'")
            return None

        if len(suppliers) == 1:
            logger.info(f"Exact match found for '{search_term}': {suppliers[0]['Name']}")
            return suppliers[0]

        # Check for exact name match
        for supplier in suppliers:
            if supplier['Name'].lower() == search_term.lower():
                logger.info(f"Exact name match for '{search_term}': {supplier['Name']}")
                return supplier

        # Multiple matches, ambiguous
        logger.info(
            f"Multiple suppliers match '{search_term}': "
            f"{', '.join([s['Name'] for s in suppliers])}"
        )
        return None

    def get_active_suppliers(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get all active suppliers.

        Args:
            limit: Maximum number of suppliers to return

        Returns:
            List of active supplier records
        """
        # Use empty search term to get all
        suppliers = SupplierQueries.search_by_name(
            self.session,
            "",
            include_inactive=False
        )

        return suppliers[:limit]

    def get_alternative_suppliers(
        self,
        exclude_supplier_id: int,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get active suppliers excluding a specific supplier.

        Args:
            exclude_supplier_id: Supplier ID to exclude
            limit: Maximum number of suppliers to return

        Returns:
            List of alternative supplier records
        """
        all_suppliers = self.get_active_suppliers(limit=100)
        alternatives = [
            s for s in all_suppliers 
            if s['SupplierID'] != exclude_supplier_id
        ]
        
        logger.info(
            f"Found {len(alternatives)} alternative suppliers "
            f"(excluding SupplierID {exclude_supplier_id})"
        )
        
        return alternatives[:limit]


# Convenience factory function
def create_supplier_repository(session: Session) -> SupplierRepository:
    """
    Factory function to create a SupplierRepository.

    Args:
        session: Database session

    Returns:
        SupplierRepository instance
    """
    return SupplierRepository(session)
