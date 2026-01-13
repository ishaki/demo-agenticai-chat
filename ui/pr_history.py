"""
PR History Helper - Display recent PRs for user.
"""

from typing import List, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy import text
from loguru import logger

from src.database.connection import db_manager


def get_recent_prs(
    requested_by: str,
    days_back: int = 7,
    limit: int = 10
) -> List[Dict[str, Any]]:
    """
    Get recent PRs for a user.

    Args:
        requested_by: User email/identifier
        days_back: Number of days to look back
        limit: Maximum number of PRs to return

    Returns:
        List of PR records
    """
    try:
        cutoff_date = datetime.now() - timedelta(days=days_back)

        with db_manager.session_scope() as session:
            query = text("""
                SELECT
                    PR.PRNumber,
                    M.MaterialName,
                    M.MaterialCode,
                    PR.Quantity,
                    M.UnitOfMeasure,
                    PR.TotalEstimatedCost,
                    S.Name AS SupplierName,
                    PR.Status,
                    PR.RequestedAt,
                    PR.ApprovedAt
                FROM dbo.PurchaseRequisitions PR
                INNER JOIN dbo.Materials M ON PR.MaterialID = M.MaterialID
                LEFT JOIN dbo.Suppliers S ON PR.RequestedSupplierID = S.SupplierID
                WHERE PR.RequestedBy = :requested_by
                  AND PR.RequestedAt >= :cutoff_date
                ORDER BY PR.RequestedAt DESC
                OFFSET 0 ROWS
                FETCH NEXT :limit ROWS ONLY
            """)

            result = session.execute(
                query,
                {
                    "limit": limit,
                    "requested_by": requested_by,
                    "cutoff_date": cutoff_date
                }
            )

            prs = [dict(row._mapping) for row in result]
            logger.info(f"Found {len(prs)} recent PRs for {requested_by}")
            return prs

    except Exception as e:
        logger.error(f"Failed to fetch PR history: {e}")
        return []


def format_pr_history(prs: List[Dict[str, Any]]) -> str:
    """
    Format PR history as markdown table.

    Args:
        prs: List of PR records

    Returns:
        Formatted markdown string
    """
    if not prs:
        return "No recent PRs found in the last 7 days."

    # Build markdown table
    markdown = "## Your Recent Purchase Requisitions\n\n"
    markdown += "| PR Number | Material | Quantity | Total Cost | Status | Date |\n"
    markdown += "|-----------|----------|----------|------------|--------|------|\n"

    for pr in prs:
        pr_number = pr['PRNumber']
        material = f"{pr['MaterialName'][:30]}..." if len(pr['MaterialName']) > 30 else pr['MaterialName']
        quantity = f"{pr['Quantity']:.0f} {pr['UnitOfMeasure']}"
        cost = f"${pr['TotalEstimatedCost']:.2f}"
        status = pr['Status']

        # Format date
        requested_at = pr['RequestedAt']
        if isinstance(requested_at, datetime):
            date_str = requested_at.strftime("%Y-%m-%d")
        else:
            date_str = str(requested_at)[:10]

        # Status emoji
        status_emoji = {
            "Pending": "⏳",
            "Approved": "✅",
            "Rejected": "❌",
            "Cancelled": "🚫"
        }.get(status, "")

        markdown += f"| {pr_number} | {material} | {quantity} | {cost} | {status_emoji} {status} | {date_str} |\n"

    markdown += f"\n*Showing last {len(prs)} PRs from the past 7 days*"

    return markdown


def get_pr_summary_stats(requested_by: str, days_back: int = 30) -> Dict[str, Any]:
    """
    Get summary statistics for user's PRs.

    Args:
        requested_by: User email/identifier
        days_back: Number of days to analyze

    Returns:
        Dict with summary statistics
    """
    try:
        cutoff_date = datetime.now() - timedelta(days=days_back)

        with db_manager.session_scope() as session:
            query = text("""
                SELECT
                    COUNT(*) AS total_prs,
                    SUM(CASE WHEN Status = 'Pending' THEN 1 ELSE 0 END) AS pending_count,
                    SUM(CASE WHEN Status = 'Approved' THEN 1 ELSE 0 END) AS approved_count,
                    SUM(CASE WHEN Status = 'Rejected' THEN 1 ELSE 0 END) AS rejected_count,
                    SUM(TotalEstimatedCost) AS total_spend
                FROM dbo.PurchaseRequisitions
                WHERE RequestedBy = :requested_by
                  AND RequestedAt >= :cutoff_date
            """)

            result = session.execute(
                query,
                {
                    "requested_by": requested_by,
                    "cutoff_date": cutoff_date
                }
            )

            row = result.fetchone()
            if row:
                stats = dict(row._mapping)
                logger.info(f"PR stats for {requested_by}: {stats}")
                return stats
            else:
                return {
                    "total_prs": 0,
                    "pending_count": 0,
                    "approved_count": 0,
                    "rejected_count": 0,
                    "total_spend": 0
                }

    except Exception as e:
        logger.error(f"Failed to fetch PR stats: {e}")
        return {
            "total_prs": 0,
            "pending_count": 0,
            "approved_count": 0,
            "rejected_count": 0,
            "total_spend": 0
        }


def format_pr_stats(stats: Dict[str, Any], days_back: int = 30) -> str:
    """
    Format PR statistics as markdown.

    Args:
        stats: Statistics dict
        days_back: Number of days analyzed

    Returns:
        Formatted markdown string
    """
    total = stats['total_prs']
    pending = stats['pending_count']
    approved = stats['approved_count']
    rejected = stats['rejected_count']
    total_spend = stats['total_spend'] or 0

    markdown = f"## Your PR Summary (Last {days_back} Days)\n\n"
    markdown += f"📊 **Total PRs:** {total}\n\n"

    if total > 0:
        markdown += f"- ⏳ **Pending:** {pending}\n"
        markdown += f"- ✅ **Approved:** {approved}\n"
        markdown += f"- ❌ **Rejected:** {rejected}\n"
        markdown += f"\n💰 **Total Estimated Spend:** ${total_spend:.2f}\n"
    else:
        markdown += "*No PRs created in this period*\n"

    return markdown
