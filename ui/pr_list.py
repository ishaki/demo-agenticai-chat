"""
PR List Page - Display all PRs with filtering and sorting.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
from decimal import Decimal
from sqlalchemy import text
from loguru import logger

from src.database.connection import db_manager


def get_all_prs(
    status_filter: Optional[str] = None,
    sort_by: str = "RequestedAt",
    sort_order: str = "DESC",
    limit: int = 100
) -> List[Dict[str, Any]]:
    """
    Get all PRs with optional filtering and sorting.

    Args:
        status_filter: Filter by status (Pending, Approved, Rejected, Cancelled) or None for all
        sort_by: Field to sort by (RequestedAt, PRNumber, TotalEstimatedCost)
        sort_order: Sort order (ASC or DESC)
        limit: Maximum number of PRs to return

    Returns:
        List of PR records
    """
    try:
        with db_manager.session_scope() as session:
            # Build WHERE clause
            where_clause = ""
            params = {}
            
            if status_filter and status_filter != "All":
                where_clause = "WHERE PR.Status = :status_filter"
                params["status_filter"] = status_filter
            
            # Validate sort_by field
            valid_sort_fields = {
                "RequestedAt": "PR.RequestedAt",
                "PRNumber": "PR.PRNumber",
                "TotalEstimatedCost": "PR.TotalEstimatedCost",
                "Status": "PR.Status"
            }
            sort_field = valid_sort_fields.get(sort_by, "PR.RequestedAt")
            
            # Validate sort_order
            sort_order = "ASC" if sort_order.upper() == "ASC" else "DESC"
            
            query = text(f"""
                SELECT
                    PR.PRID,
                    PR.PRNumber,
                    M.MaterialName,
                    M.MaterialCode,
                    PR.Quantity,
                    M.UnitOfMeasure,
                    PR.UnitPriceAtTime,
                    PR.TotalEstimatedCost,
                    S.Name AS SupplierName,
                    PR.Status,
                    PR.RequestedBy,
                    PR.RequestedAt,
                    PR.ApprovedBy,
                    PR.ApprovedAt
                FROM dbo.PurchaseRequisitions PR
                INNER JOIN dbo.Materials M ON PR.MaterialID = M.MaterialID
                LEFT JOIN dbo.Suppliers S ON PR.RequestedSupplierID = S.SupplierID
                {where_clause}
                ORDER BY {sort_field} {sort_order}
                OFFSET 0 ROWS
                FETCH NEXT :limit ROWS ONLY
            """)
            
            params["limit"] = limit
            
            result = session.execute(query, params)
            prs = [dict(row._mapping) for row in result]
            
            logger.info(f"Found {len(prs)} PRs (filter: {status_filter}, sort: {sort_by} {sort_order})")
            return prs

    except Exception as e:
        logger.error(f"Failed to fetch PRs: {e}", exc_info=True)
        return []


def format_pr_list(
    prs: List[Dict[str, Any]],
    status_filter: Optional[str] = None,
    sort_by: str = "RequestedAt",
    sort_order: str = "DESC"
) -> str:
    """
    Format PR list as markdown table.

    Args:
        prs: List of PR records
        status_filter: Current status filter
        sort_by: Current sort field
        sort_order: Current sort order

    Returns:
        Formatted markdown string
    """
    if not prs:
        filter_text = f" with status '{status_filter}'" if status_filter and status_filter != "All" else ""
        return f"## All Purchase Requisitions\n\nNo PRs found{filter_text}."
    
    # Build markdown table
    markdown = "## All Purchase Requisitions\n\n"
    
    # Show current filter and sort
    if status_filter and status_filter != "All":
        markdown += f"**Filter:** {status_filter} | "
    markdown += f"**Sort:** {sort_by} ({sort_order}) | "
    markdown += f"**Total:** {len(prs)} PRs\n\n"
    
    markdown += "| PR Number | Material | Quantity | Unit Price | Total Cost | Supplier | Status | Requested By | Requested Date |\n"
    markdown += "|-----------|----------|----------|------------|------------|----------|--------|--------------|----------------|\n"
    
    for pr in prs:
        pr_number = pr['PRNumber']
        material = f"{pr['MaterialName'][:25]}..." if len(pr['MaterialName']) > 25 else pr['MaterialName']
        quantity = f"{pr['Quantity']:.0f} {pr['UnitOfMeasure']}"
        unit_price = f"${pr['UnitPriceAtTime']:.2f}"
        total_cost = f"${pr['TotalEstimatedCost']:.2f}"
        supplier = pr.get('SupplierName', 'N/A')[:20] if pr.get('SupplierName') else 'N/A'
        status = pr['Status']
        requested_by = pr['RequestedBy'][:20] if len(pr['RequestedBy']) > 20 else pr['RequestedBy']
        
        # Format date
        requested_at = pr['RequestedAt']
        if isinstance(requested_at, datetime):
            date_str = requested_at.strftime("%Y-%m-%d %H:%M")
        else:
            date_str = str(requested_at)[:16]
        
        # Status emoji
        status_emoji = {
            "Pending": "⏳",
            "Approved": "✅",
            "Rejected": "❌",
            "Cancelled": "🚫"
        }.get(status, "")
        
        markdown += f"| {pr_number} | {material} | {quantity} | {unit_price} | {total_cost} | {supplier} | {status_emoji} {status} | {requested_by} | {date_str} |\n"
    
    return markdown


def get_status_counts() -> Dict[str, int]:
    """
    Get count of PRs by status.

    Returns:
        Dict with status counts
    """
    try:
        with db_manager.session_scope() as session:
            query = text("""
                SELECT
                    Status,
                    COUNT(*) AS Count
                FROM dbo.PurchaseRequisitions
                GROUP BY Status
            """)
            
            result = session.execute(query)
            counts = {row[0]: row[1] for row in result}
            
            # Ensure all statuses are present
            all_statuses = ["Pending", "Approved", "Rejected", "Cancelled"]
            return {status: counts.get(status, 0) for status in all_statuses}
    
    except Exception as e:
        logger.error(f"Failed to fetch status counts: {e}")
        return {"Pending": 0, "Approved": 0, "Rejected": 0, "Cancelled": 0}


def get_pr_summary_by_status() -> List[Dict[str, Any]]:
    """
    Get PR summary grouped by status.

    Returns:
        List of dicts with Status, Count, TotalCost
    """
    try:
        with db_manager.session_scope() as session:
            query = text("""
                SELECT
                    Status,
                    COUNT(*) AS Count,
                    SUM(TotalEstimatedCost) AS TotalCost
                FROM dbo.PurchaseRequisitions
                GROUP BY Status
                ORDER BY Status
            """)
            
            result = session.execute(query)
            summaries = [dict(row._mapping) for row in result]
            
            # Ensure all statuses are present with 0 values
            all_statuses = ["Pending", "Approved", "Rejected", "Cancelled"]
            status_dict = {s['Status']: s for s in summaries}
            result_list = []
            for status in all_statuses:
                if status in status_dict:
                    result_list.append(status_dict[status])
                else:
                    result_list.append({
                        'Status': status,
                        'Count': 0,
                        'TotalCost': 0.0
                    })
            
            logger.info(f"PR summary by status: {len(result_list)} groups")
            return result_list
    
    except Exception as e:
        logger.error(f"Failed to fetch PR summary by status: {e}", exc_info=True)
        return []


def get_pr_summary_by_supplier() -> List[Dict[str, Any]]:
    """
    Get PR summary grouped by supplier.

    Returns:
        List of dicts with SupplierName, Count, TotalCost
    """
    try:
        with db_manager.session_scope() as session:
            query = text("""
                SELECT
                    COALESCE(S.Name, 'No Supplier') AS SupplierName,
                    COUNT(*) AS Count,
                    SUM(PR.TotalEstimatedCost) AS TotalCost
                FROM dbo.PurchaseRequisitions PR
                LEFT JOIN dbo.Suppliers S ON PR.RequestedSupplierID = S.SupplierID
                GROUP BY COALESCE(S.Name, 'No Supplier')
                ORDER BY TotalCost DESC, Count DESC
            """)
            
            result = session.execute(query)
            summaries = [dict(row._mapping) for row in result]
            
            logger.info(f"PR summary by supplier: {len(summaries)} groups")
            return summaries
    
    except Exception as e:
        logger.error(f"Failed to fetch PR summary by supplier: {e}", exc_info=True)
        return []


def get_pr_summary_by_year_month() -> List[Dict[str, Any]]:
    """
    Get PR summary grouped by year and month.

    Returns:
        List of dicts with YearMonth, Year, Month, Count, TotalCost
    """
    try:
        with db_manager.session_scope() as session:
            query = text("""
                SELECT
                    FORMAT(PR.RequestedAt, 'yyyy-MM') AS YearMonth,
                    YEAR(PR.RequestedAt) AS Year,
                    MONTH(PR.RequestedAt) AS Month,
                    COUNT(*) AS Count,
                    SUM(PR.TotalEstimatedCost) AS TotalCost
                FROM dbo.PurchaseRequisitions PR
                GROUP BY FORMAT(PR.RequestedAt, 'yyyy-MM'), YEAR(PR.RequestedAt), MONTH(PR.RequestedAt)
                ORDER BY Year DESC, Month DESC
            """)
            
            result = session.execute(query)
            summaries = [dict(row._mapping) for row in result]
            
            logger.info(f"PR summary by year/month: {len(summaries)} groups")
            return summaries
    
    except Exception as e:
        logger.error(f"Failed to fetch PR summary by year/month: {e}", exc_info=True)
        return []


def format_summary_by_status(summaries: List[Dict[str, Any]]) -> str:
    """
    Format PR summary grouped by status.

    Args:
        summaries: List of summary dicts

    Returns:
        Formatted markdown string
    """
    if not summaries:
        return "## PR Summary by Status\n\nNo PRs found."
    
    markdown = "## PR Summary by Status\n\n"
    markdown += "| Status | Count | Total Cost |\n"
    markdown += "|--------|-------|------------|\n"
    
    total_count = 0
    total_cost = 0.0
    
    status_emoji = {
        "Pending": "⏳",
        "Approved": "✅",
        "Rejected": "❌",
        "Cancelled": "🚫"
    }
    
    for summary in summaries:
        status = summary['Status']
        count = summary['Count']
        cost_value = summary['TotalCost']
        # Convert Decimal to float if needed
        cost = float(cost_value) if cost_value is not None else 0.0
        emoji = status_emoji.get(status, "")
        
        markdown += f"| {emoji} {status} | {count} | ${cost:.2f} |\n"
        
        total_count += count
        total_cost += cost
    
    markdown += f"\n**Grand Total:** {total_count} PRs | ${total_cost:.2f}\n"
    
    return markdown


def format_summary_by_supplier(summaries: List[Dict[str, Any]]) -> str:
    """
    Format PR summary grouped by supplier.

    Args:
        summaries: List of summary dicts

    Returns:
        Formatted markdown string
    """
    if not summaries:
        return "## PR Summary by Supplier\n\nNo PRs found."
    
    markdown = "## PR Summary by Supplier\n\n"
    markdown += "| Supplier | Count | Total Cost |\n"
    markdown += "|----------|-------|------------|\n"
    
    total_count = 0
    total_cost = 0.0
    
    for summary in summaries:
        supplier = summary['SupplierName']
        count = summary['Count']
        cost_value = summary['TotalCost']
        # Convert Decimal to float if needed
        cost = float(cost_value) if cost_value is not None else 0.0
        
        markdown += f"| {supplier} | {count} | ${cost:.2f} |\n"
        
        total_count += count
        total_cost += cost
    
    markdown += f"\n**Grand Total:** {total_count} PRs | ${total_cost:.2f}\n"
    
    return markdown


def format_summary_by_year_month(summaries: List[Dict[str, Any]]) -> str:
    """
    Format PR summary grouped by year/month.

    Args:
        summaries: List of summary dicts

    Returns:
        Formatted markdown string
    """
    if not summaries:
        return "## PR Summary by Year/Month\n\nNo PRs found."
    
    markdown = "## PR Summary by Year/Month\n\n"
    markdown += "| Period | Count | Total Cost |\n"
    markdown += "|--------|-------|------------|\n"
    
    total_count = 0
    total_cost = 0.0
    
    month_names = {
        1: "January", 2: "February", 3: "March", 4: "April",
        5: "May", 6: "June", 7: "July", 8: "August",
        9: "September", 10: "October", 11: "November", 12: "December"
    }
    
    for summary in summaries:
        year = summary['Year']
        month = summary['Month']
        period = f"{year}-{month:02d} ({month_names.get(month, 'Unknown')} {year})"
        count = summary['Count']
        cost_value = summary['TotalCost']
        # Convert Decimal to float if needed
        cost = float(cost_value) if cost_value is not None else 0.0
        
        markdown += f"| {period} | {count} | ${cost:.2f} |\n"
        
        total_count += count
        total_cost += cost
    
    markdown += f"\n**Grand Total:** {total_count} PRs | ${total_cost:.2f}\n"
    
    return markdown

