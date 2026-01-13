"""
Chainlit UI for AI-Powered Purchase Requisition Agent.
Main application entry point for the chat interface.
"""

import os
import sys
from pathlib import Path
from typing import Optional

# Add project root to Python path
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import chainlit as cl
from loguru import logger

# Import agent orchestrator
from src.agent.orchestrator import PRAgentOrchestrator
from src.llm.prompts import create_help_prompt


# Configure logging
logger.add(
    "logs/chainlit_app.log",
    rotation="1 day",
    retention="7 days",
    level="INFO"
)


@cl.on_chat_start
async def start():
    """
    Initialize chat session when user connects.
    """
    logger.info("New chat session started")

    # Get user identity (if available)
    user = cl.user_session.get("user")
    user_email = user.identifier if user else "user@company.com"

    # Create agent orchestrator for this session
    orchestrator = PRAgentOrchestrator(requested_by=user_email)
    cl.user_session.set("orchestrator", orchestrator)
    cl.user_session.set("user_email", user_email)

    logger.info(f"Orchestrator created for user: {user_email}")

    # Send welcome message with markdown formatting
    welcome_message = f"""# 🛒 Welcome to PR Agent

**Your Intelligent Purchase Requisition Assistant**

I'm here to help you create purchase requisitions quickly and easily using natural language.

---

## 🚀 Quick Start

**Just tell me what you need:**

- `"I need 10 boxes of steel screws"`
- `"Order 5 meters of copper pipe from ABC Hardware"`
- `"Get 20 safety goggles"`

I'll guide you through the entire process and confirm all details before creating your PR.

---

## 💡 Quick Tips

- Be specific or keep it simple - I'll ask if I need clarification
- You can choose suppliers from a list or specify one by name
- Type `/list-materials` to browse our complete materials catalog
- Type `/help` for detailed instructions anytime

---

👤 **Logged in as:** `{user_email}`
"""

    await cl.Message(content=welcome_message).send()


@cl.on_message
async def main(message: cl.Message):
    """
    Handle incoming user messages.

    Args:
        message: User's message from Chainlit
    """
    user_input = message.content.strip()
    logger.info(f"User message: {user_input}")

    # Get orchestrator from session
    orchestrator: PRAgentOrchestrator = cl.user_session.get("orchestrator")

    if not orchestrator:
        logger.error("No orchestrator found in session")
        await cl.Message(
            content="❌ Session error. Please refresh the page to restart."
        ).send()
        return

    # Handle special commands
    if user_input.lower() in ["/help", "help"]:
        help_text = create_help_prompt()
        await cl.Message(content=help_text).send()
        return

    if user_input.lower() in ["/reset", "reset", "start over"]:
        orchestrator.reset()
        await cl.Message(
            content="✅ Conversation reset. What would you like to order?"
        ).send()
        return

    if user_input.lower() in ["/history", "history", "my prs"]:
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from ui.pr_history import get_recent_prs, format_pr_history
        user_email = cl.user_session.get("user_email")
        prs = get_recent_prs(user_email, days_back=7, limit=10)
        history_text = format_pr_history(prs)
        await cl.Message(content=history_text).send()
        return

    if user_input.lower() in ["/stats", "stats"]:
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from ui.pr_history import get_pr_summary_stats, format_pr_stats
        user_email = cl.user_session.get("user_email")
        stats = get_pr_summary_stats(user_email, days_back=30)
        stats_text = format_pr_stats(stats, days_back=30)
        await cl.Message(content=stats_text).send()
        return

    # Handle /summary command with optional grouping
    if user_input.lower().startswith("/summary"):
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from ui.pr_list import (
            get_pr_summary_by_status,
            get_pr_summary_by_supplier,
            get_pr_summary_by_year_month,
            format_summary_by_status,
            format_summary_by_supplier,
            format_summary_by_year_month
        )
        
        # Parse grouping parameter
        parts = user_input.split()
        grouping = "status"  # default
        
        if len(parts) > 1:
            grouping_param = parts[1].lower()
            if grouping_param in ["supplier", "suppliers"]:
                grouping = "supplier"
            elif grouping_param in ["month", "year", "yearmonth", "date", "time"]:
                grouping = "yearmonth"
            elif grouping_param in ["status", "statuses"]:
                grouping = "status"
        
        # Get and format summary based on grouping
        if grouping == "supplier":
            summaries = get_pr_summary_by_supplier()
            summary_text = format_summary_by_supplier(summaries)
        elif grouping == "yearmonth":
            summaries = get_pr_summary_by_year_month()
            summary_text = format_summary_by_year_month(summaries)
        else:  # status (default)
            summaries = get_pr_summary_by_status()
            summary_text = format_summary_by_status(summaries)
        
        # Add usage instructions
        summary_text += "\n\n---\n\n"
        summary_text += "### Summary Options\n\n"
        summary_text += "**Grouping options:**\n"
        summary_text += "- `/summary` or `/summary status` - Group by Status (default)\n"
        summary_text += "- `/summary supplier` - Group by Supplier\n"
        summary_text += "- `/summary month` or `/summary year` - Group by Year/Month\n"
        
        await cl.Message(content=summary_text).send()
        return

    if user_input.lower() in ["/list", "/prs", "/all", "list all prs", "show all prs"]:
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from ui.pr_list import get_all_prs, format_pr_list, get_status_counts
        
        # Get filter and sort from session or use defaults
        status_filter = cl.user_session.get("pr_status_filter", "All")
        sort_by = cl.user_session.get("pr_sort_by", "RequestedAt")
        sort_order = cl.user_session.get("pr_sort_order", "DESC")
        
        # Get PRs
        prs = get_all_prs(status_filter=status_filter if status_filter != "All" else None, 
                         sort_by=sort_by, sort_order=sort_order, limit=100)
        
        # Get status counts
        status_counts = get_status_counts()
        
        # Format response with filter options
        response = format_pr_list(prs, status_filter, sort_by, sort_order)
        
        # Add filter and sort instructions
        response += "\n\n---\n\n"
        response += "### Filter & Sort Options\n\n"
        response += "**Status Filter:**\n"
        response += f"- Type `/filter All` to show all PRs\n"
        response += f"- Type `/filter Pending` to show only Pending PRs\n"
        response += f"- Type `/filter Approved` to show only Approved PRs\n"
        response += f"- Type `/filter Rejected` to show only Rejected PRs\n"
        response += f"- Type `/filter Cancelled` to show only Cancelled PRs\n\n"
        response += "**Sort Options:**\n"
        response += f"- Type `/sort RequestedAt` or `/sort Date` to sort by date\n"
        response += f"- Type `/sort PRNumber` to sort by PR number\n"
        response += f"- Type `/sort TotalEstimatedCost` or `/sort Cost` to sort by cost\n"
        response += f"- Type `/sort Status` to sort by status\n"
        response += f"- Add ` ASC` or ` DESC` to control order (e.g., `/sort Date ASC`)\n\n"
        response += "**Status Summary:**\n"
        response += f"- ⏳ Pending: {status_counts.get('Pending', 0)}\n"
        response += f"- ✅ Approved: {status_counts.get('Approved', 0)}\n"
        response += f"- ❌ Rejected: {status_counts.get('Rejected', 0)}\n"
        response += f"- 🚫 Cancelled: {status_counts.get('Cancelled', 0)}\n"
        
        await cl.Message(content=response).send()
        return

    # Handle filter command
    if user_input.lower().startswith("/filter "):
        filter_value = user_input[8:].strip()
        valid_filters = ["All", "Pending", "Approved", "Rejected", "Cancelled"]
        if filter_value in valid_filters:
            cl.user_session.set("pr_status_filter", filter_value)
            await cl.Message(content=f"✅ Filter set to: **{filter_value}**. Type `/list` to see filtered results.").send()
        else:
            await cl.Message(content=f"❌ Invalid filter. Valid options: {', '.join(valid_filters)}").send()
        return

    # Handle sort command
    if user_input.lower().startswith("/sort "):
        sort_parts = user_input[6:].strip().split()
        if len(sort_parts) == 0:
            await cl.Message(content="❌ Please specify a sort field (e.g., `/sort RequestedAt` or `/sort Date DESC`)").send()
            return

        sort_field = sort_parts[0]
        sort_order_part = sort_parts[1].upper() if len(sort_parts) > 1 else "DESC"

        # Map aliases
        field_mapping = {
            "Date": "RequestedAt",
            "Cost": "TotalEstimatedCost",
            "RequestedAt": "RequestedAt",
            "PRNumber": "PRNumber",
            "TotalEstimatedCost": "TotalEstimatedCost",
            "Status": "Status"
        }

        mapped_field = field_mapping.get(sort_field, sort_field)
        valid_fields = ["RequestedAt", "PRNumber", "TotalEstimatedCost", "Status"]

        if mapped_field in valid_fields:
            if sort_order_part in ["ASC", "DESC"]:
                cl.user_session.set("pr_sort_by", mapped_field)
                cl.user_session.set("pr_sort_order", sort_order_part)
                await cl.Message(content=f"✅ Sort set to: **{mapped_field} {sort_order_part}**. Type `/list` to see sorted results.").send()
            else:
                await cl.Message(content="❌ Invalid sort order. Use `ASC` or `DESC`").send()
        else:
            await cl.Message(content=f"❌ Invalid sort field. Valid options: {', '.join(valid_fields)}").send()
        return

    # Handle /list-materials command
    if user_input.lower() in ["/list-materials", "/materials", "list materials", "show materials"]:
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from ui.material_list import get_all_materials, format_material_list, get_status_counts

        # Get filter and sort from session or use defaults
        status_filter = cl.user_session.get("material_status_filter", "Active")
        sort_by = cl.user_session.get("material_sort_by", "MaterialName")
        sort_order = cl.user_session.get("material_sort_order", "ASC")

        # Get materials
        materials = get_all_materials(
            status_filter=status_filter if status_filter != "All" else None,
            sort_by=sort_by,
            sort_order=sort_order,
            limit=100
        )

        # Get status counts
        status_counts = get_status_counts()

        # Format response
        response = format_material_list(materials, status_filter, sort_by, sort_order)

        # Add filter and sort instructions
        response += "\n\n---\n\n"
        response += "### Filter & Sort Options\n\n"
        response += "**Status Filter:**\n"
        response += f"- Type `/filter-material All` to show all materials\n"
        response += f"- Type `/filter-material Active` to show only Active materials (default)\n"
        response += f"- Type `/filter-material Discontinued` to show only Discontinued materials\n"
        response += f"- Type `/filter-material OutOfStock` to show only Out of Stock materials\n\n"
        response += "**Sort Options:**\n"
        response += f"- Type `/sort-material MaterialName` or `/sort-material Name` to sort by name\n"
        response += f"- Type `/sort-material MaterialCode` or `/sort-material Code` to sort by code\n"
        response += f"- Type `/sort-material UnitPrice` or `/sort-material Price` to sort by price\n"
        response += f"- Add ` ASC` or ` DESC` to control order (e.g., `/sort-material Price DESC`)\n\n"
        response += "**Status Summary:**\n"
        for status, count in status_counts.items():
            status_emoji = {"Active": "✅", "Discontinued": "⛔", "OutOfStock": "📦"}.get(status, "❓")
            response += f"- {status_emoji} {status}: {count}\n"

        await cl.Message(content=response).send()
        return

    # Handle /filter-material command
    if user_input.lower().startswith("/filter-material "):
        filter_value = user_input[17:].strip()
        valid_filters = ["All", "Active", "Discontinued", "OutOfStock"]

        if filter_value in valid_filters:
            cl.user_session.set("material_status_filter", filter_value)
            await cl.Message(content=f"✅ Status filter set to: **{filter_value}**. Type `/list-materials` to see filtered results.").send()
        else:
            await cl.Message(content=f"❌ Invalid filter. Valid options: {', '.join(valid_filters)}").send()
        return

    # Handle /sort-material command
    if user_input.lower().startswith("/sort-material "):
        sort_parts = user_input[15:].strip().split()
        if len(sort_parts) == 0:
            await cl.Message(content="❌ Please specify a sort field (e.g., `/sort-material MaterialName` or `/sort-material Price DESC`)").send()
            return

        sort_field = sort_parts[0]
        sort_order_part = sort_parts[1].upper() if len(sort_parts) > 1 else "ASC"

        # Map aliases
        field_mapping = {
            "Name": "MaterialName",
            "MaterialName": "MaterialName",
            "Code": "MaterialCode",
            "MaterialCode": "MaterialCode",
            "Price": "UnitPrice",
            "UnitPrice": "UnitPrice"
        }

        mapped_field = field_mapping.get(sort_field, sort_field)
        valid_fields = ["MaterialName", "MaterialCode", "UnitPrice"]

        if mapped_field in valid_fields:
            if sort_order_part in ["ASC", "DESC"]:
                cl.user_session.set("material_sort_by", mapped_field)
                cl.user_session.set("material_sort_order", sort_order_part)
                await cl.Message(content=f"✅ Sort set to: **{mapped_field} {sort_order_part}**. Type `/list-materials` to see sorted results.").send()
            else:
                await cl.Message(content="❌ Invalid sort order. Use `ASC` or `DESC`").send()
        else:
            await cl.Message(content=f"❌ Invalid sort field. Valid options: {', '.join(valid_fields)}").send()
        return

    # Show typing indicator
    async with cl.Step(name="Processing", type="tool") as step:
        step.input = user_input

        try:
            # Determine if this is a new conversation or continuation
            current_step = orchestrator.get_current_step()

            if current_step is None:
                # New conversation
                logger.info("Starting new conversation")
                response = orchestrator.start_new_conversation(user_input)
            else:
                # Continue existing conversation
                logger.info(f"Continuing conversation from step: {current_step}")
                response = orchestrator.continue_conversation(user_input)

            step.output = response
            logger.info(f"Agent response: {response[:100]}...")

        except Exception as e:
            logger.error(f"Error processing message: {e}", exc_info=True)
            response = (
                "❌ I encountered an error while processing your request.\n\n"
                f"Error: {str(e)}\n\n"
                "Please try again or type `/reset` to start over."
            )
            step.output = response

    # Send agent response
    await cl.Message(content=response).send()


@cl.on_chat_end
async def end():
    """
    Clean up when chat session ends.
    """
    logger.info("Chat session ended")
    orchestrator: PRAgentOrchestrator = cl.user_session.get("orchestrator")
    if orchestrator:
        orchestrator.reset()


# For running with chainlit run ui/app.py
if __name__ == "__main__":
    from chainlit.cli import run_chainlit
    run_chainlit(__file__)
