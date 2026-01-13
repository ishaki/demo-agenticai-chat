"""
Duplicate Check Node - Detects duplicate PRs within 24-hour window.
Warns user and requires confirmation to proceed.
"""

from loguru import logger

from src.agent.state import AgentState, WorkflowStep
from src.repositories.pr_repository import create_pr_repository
from src.database.connection import db_manager
from src.llm.prompts import create_duplicate_warning_prompt


def duplicate_check_node(state: AgentState) -> AgentState:
    """
    Check for duplicate pending PRs within last 24 hours.

    Args:
        state: Current agent state

    Returns:
        Updated state with duplicate check results
    """
    logger.info("=== DUPLICATE CHECK NODE ===")

    material_id = state.get("selected_material_id")
    material = state.get("selected_material")

    if not material_id:
        logger.error("No material selected for duplicate check")
        return {
            **state,
            "current_step": WorkflowStep.ERROR,
            "error_message": "Material must be selected before duplicate check"
        }

    try:
        with db_manager.session_scope() as session:
            pr_repo = create_pr_repository(session)

            # Check for duplicates in last 24 hours
            duplicates = pr_repo.check_duplicates(material_id, hours_back=24)

        # No duplicates found - proceed to confirmation
        if len(duplicates) == 0:
            logger.info("No duplicate PRs found")
            return {
                **state,
                "duplicate_prs": [],
                "current_step": WorkflowStep.CONFIRMATION
            }

        # Duplicates found - warn user
        logger.warning(f"Found {len(duplicates)} duplicate PR(s)")
        material_name = material.get("MaterialName", "this material")
        warning_message = create_duplicate_warning_prompt(duplicates, material_name)

        return {
            **state,
            "duplicate_prs": duplicates,
            "needs_clarification": True,
            "clarification_question": warning_message,
            "current_step": WorkflowStep.DUPLICATE_CHECK
        }

    except Exception as e:
        logger.error(f"Duplicate check failed: {e}")
        return {
            **state,
            "current_step": WorkflowStep.ERROR,
            "error_message": f"Duplicate check error: {str(e)}"
        }


def duplicate_override_node(state: AgentState) -> AgentState:
    """
    Handle user's response to duplicate warning.

    Args:
        state: Current agent state with user's decision

    Returns:
        Updated state based on user's choice
    """
    logger.info("=== DUPLICATE OVERRIDE NODE ===")

    user_input = state.get("user_input", "").strip().lower()

    # Check if user confirmed to proceed
    confirmed = user_input in ["yes", "y", "proceed", "continue", "create"]

    if confirmed:
        logger.info("User confirmed to proceed despite duplicates")
        return {
            **state,
            "duplicate_override": True,
            "needs_clarification": False,
            "current_step": WorkflowStep.CONFIRMATION
        }
    else:
        logger.info("User cancelled due to duplicates")
        return {
            **state,
            "duplicate_override": False,
            "current_step": WorkflowStep.COMPLETE,
            "clarification_question": "PR creation cancelled. Is there anything else I can help you with?"
        }
