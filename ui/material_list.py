"""
Helper functions for listing materials from the database.
Provides formatted material lists for the Chainlit UI.
"""

from typing import List, Dict, Any, Optional
from sqlalchemy import text
from loguru import logger

from src.database.connection import db_manager


def get_all_materials(
    status_filter: Optional[str] = "Active",
    sort_by: str = "MaterialName",
    sort_order: str = "ASC",
    limit: int = 100
) -> List[Dict[str, Any]]:
    """
    Get all materials from the database with optional filtering and sorting.

    Args:
        status_filter: Status filter ('Active', 'Discontinued', 'OutOfStock', or None for all)
        sort_by: Column to sort by (MaterialName, UnitPrice, MaterialCode)
        sort_order: Sort order (ASC or DESC)
        limit: Maximum number of results

    Returns:
        List of material dictionaries
    """
    # Build WHERE clause
    where_clauses = []
    params = {"limit": limit}

    if status_filter:
        where_clauses.append("M.Status = :status")
        params["status"] = status_filter

    where_clause = "WHERE " + " AND ".join(where_clauses) if where_clauses else ""

    # Validate sort column
    valid_sort_columns = {
        "MaterialName": "M.MaterialName",
        "MaterialCode": "M.MaterialCode",
        "UnitPrice": "M.UnitPrice",
        "Name": "M.MaterialName",  # Alias
        "Price": "M.UnitPrice",    # Alias
        "Code": "M.MaterialCode"   # Alias
    }
    sort_column = valid_sort_columns.get(sort_by, "M.MaterialName")

    # Validate sort order
    sort_order = sort_order.upper() if sort_order.upper() in ["ASC", "DESC"] else "ASC"

    query = text(f"""
        SELECT TOP (:limit)
            M.MaterialID,
            M.MaterialCode,
            M.MaterialName,
            M.Description,
            M.UnitPrice,
            M.UnitOfMeasure,
            M.Status,
            M.PreferredSupplierID,
            S.Name AS PreferredSupplierName
        FROM dbo.Materials M
        LEFT JOIN dbo.Suppliers S ON M.PreferredSupplierID = S.SupplierID
        {where_clause}
        ORDER BY {sort_column} {sort_order}
    """)

    with db_manager.get_session() as session:
        result = session.execute(query, params)
        materials = [dict(row._mapping) for row in result]

    logger.info(f"Retrieved {len(materials)} materials with filters: status={status_filter}")
    return materials


def get_status_counts() -> Dict[str, int]:
    """
    Get count of materials by status.

    Returns:
        Dictionary mapping status to count
    """
    query = text("""
        SELECT Status, COUNT(*) AS Count
        FROM dbo.Materials
        GROUP BY Status
    """)

    with db_manager.get_session() as session:
        result = session.execute(query)
        counts = {row[0]: row[1] for row in result}

    return counts


def format_material_list(
    materials: List[Dict[str, Any]],
    status_filter: Optional[str] = "Active",
    sort_by: str = "MaterialName",
    sort_order: str = "ASC"
) -> str:
    """
    Format materials list as markdown table for Chainlit display.

    Args:
        materials: List of material dictionaries
        status_filter: Applied status filter
        sort_by: Applied sort column
        sort_order: Applied sort order

    Returns:
        Formatted markdown string
    """
    if not materials:
        return "No materials found with the current filters."

    # Build header
    filter_str = f"Status: **{status_filter}**" if status_filter else "**All Materials**"
    sort_str = f"{sort_by} ({sort_order})"

    response = f"# 📦 Materials Catalog\n\n"
    response += f"**Filters:** {filter_str}\n"
    response += f"**Sort:** {sort_str}\n"
    response += f"**Total:** {len(materials)} materials\n\n"
    response += "---\n\n"

    # Create table header
    response += "| Status | Code | Material Name | Unit Price | UoM | Preferred Supplier |\n"
    response += "|--------|------|---------------|------------|-----|--------------------|\n"

    # Add table rows
    for material in materials:
        response += _format_material_row(material)

    return response


def _format_material_row(material: Dict[str, Any]) -> str:
    """
    Format a single material as a markdown table row.

    Args:
        material: Material dictionary

    Returns:
        Formatted markdown table row
    """
    # Status emoji
    status_emoji = {
        "Active": "✅",
        "Discontinued": "⛔",
        "OutOfStock": "📦"
    }
    emoji = status_emoji.get(material.get("Status"), "❓")

    # Format price
    price = material.get("UnitPrice", 0)
    price_str = f"${float(price):.2f}" if price else "N/A"

    # Format unit of measure
    uom = material.get("UnitOfMeasure", "unit")

    # Material name (truncate if too long)
    material_name = material['MaterialName']
    if len(material_name) > 40:
        material_name = material_name[:37] + "..."

    # Supplier info (truncate if too long)
    supplier = material.get("PreferredSupplierName", "None")
    if supplier and len(supplier) > 25:
        supplier = supplier[:22] + "..."

    # Code
    code = material['MaterialCode']

    # Build table row
    row = f"| {emoji} | `{code}` | {material_name} | {price_str} | {uom} | {supplier} |\n"

    return row


# If run directly, test the functions
if __name__ == "__main__":
    print("Testing material list functions...")

    materials = get_all_materials(limit=10)
    print(f"\nFound {len(materials)} materials")

    status_counts = get_status_counts()
    print(f"Status counts: {status_counts}")

    print("\n" + format_material_list(materials))
