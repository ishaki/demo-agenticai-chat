"""
Material Repository - Data access layer for Materials table.
Provides methods for searching, retrieving, and validating materials.
"""

from typing import List, Dict, Any, Optional
from decimal import Decimal
from sqlalchemy.orm import Session
from loguru import logger

from src.database.queries import MaterialQueries


class MaterialRepository:
    """Repository for Material data access operations."""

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
        Search materials by name using fuzzy matching.

        Args:
            search_term: Material name or partial name
            include_inactive: Include discontinued/out-of-stock materials
            max_results: Maximum number of results to return

        Returns:
            List of material records sorted by relevance
        """
        materials = MaterialQueries.search_by_name(
            self.session,
            search_term,
            include_inactive
        )

        # Limit results
        limited_results = materials[:max_results]

        logger.info(
            f"Material search for '{search_term}': "
            f"found {len(materials)} matches, returning {len(limited_results)}"
        )

        return limited_results

    def get_by_id(self, material_id: int) -> Optional[Dict[str, Any]]:
        """
        Get material by ID.

        Args:
            material_id: Material ID

        Returns:
            Material record or None if not found
        """
        material = MaterialQueries.get_by_id(self.session, material_id)

        if material:
            logger.debug(f"Retrieved material ID {material_id}: {material['MaterialName']}")
        else:
            logger.warning(f"Material ID {material_id} not found")

        return material

    def get_preferred_supplier(self, material_id: int) -> Optional[Dict[str, Any]]:
        """
        Get preferred supplier for a material.

        Args:
            material_id: Material ID

        Returns:
            Supplier record or None
        """
        supplier = MaterialQueries.get_preferred_supplier(self.session, material_id)

        if supplier:
            logger.debug(
                f"Preferred supplier for material {material_id}: "
                f"{supplier['Name']} (ID: {supplier['SupplierID']})"
            )
        else:
            logger.debug(f"No preferred supplier set for material {material_id}")

        return supplier

    def validate_material_exists(self, material_id: int) -> bool:
        """
        Check if a material exists and is active.

        Args:
            material_id: Material ID to validate

        Returns:
            True if material exists and is active, False otherwise
        """
        material = self.get_by_id(material_id)

        if not material:
            return False

        is_active = material.get('Status') == 'Active'

        if not is_active:
            logger.warning(
                f"Material {material_id} exists but has status: {material.get('Status')}"
            )

        return is_active

    def get_material_with_supplier(self, material_id: int) -> Optional[Dict[str, Any]]:
        """
        Get material details along with preferred supplier information.

        Args:
            material_id: Material ID

        Returns:
            Combined material and supplier data, or None if not found
        """
        material = self.get_by_id(material_id)
        if not material:
            return None

        supplier = self.get_preferred_supplier(material_id)

        # Combine data
        result = {
            **material,
            'PreferredSupplier': supplier
        }

        return result

    def calculate_estimated_cost(self, material_id: int, quantity: float) -> Optional[float]:
        """
        Calculate estimated cost for a material and quantity.

        Args:
            material_id: Material ID
            quantity: Quantity to order

        Returns:
            Estimated total cost, or None if material not found
        """
        material = self.get_by_id(material_id)
        if not material:
            return None

        unit_price_value = material.get('UnitPrice', 0)
        # Convert Decimal to float if needed (SQL Server returns Decimal)
        if isinstance(unit_price_value, Decimal):
            unit_price = float(unit_price_value)
        else:
            unit_price = float(unit_price_value) if unit_price_value is not None else 0.0
        
        # Ensure quantity is float
        quantity = float(quantity) if quantity is not None else 0.0
        
        total_cost = unit_price * quantity

        logger.debug(
            f"Estimated cost for {quantity} x {material['MaterialName']}: "
            f"${total_cost:.2f}"
        )

        return total_cost


# Convenience factory function
def create_material_repository(session: Session) -> MaterialRepository:
    """
    Factory function to create a MaterialRepository.

    Args:
        session: Database session

    Returns:
        MaterialRepository instance
    """
    return MaterialRepository(session)
