"""
Execution Node - Creates the Purchase Requisition in the database.
Final step that writes to the database after all validations.
"""

from loguru import logger

from src.agent.state import AgentState, WorkflowStep
from src.repositories.pr_repository import create_pr_repository
from src.database.connection import db_manager
from src.llm.prompts import create_success_prompt, create_error_prompt
from src.email.service import EmailService


def execution_node(state: AgentState) -> AgentState:
    """
    Execute PR creation in the database.

    Args:
        state: Current agent state

    Returns:
        Updated state with created PR details
    """
    logger.info("=== EXECUTION NODE ===")

    # Verify all required data is present
    material_id = state.get("selected_material_id")
    quantity = state.get("extracted_quantity")
    requested_by = state.get("requested_by", "user@company.com")
    supplier_id = state.get("selected_supplier_id")

    if not all([material_id, quantity]):
        logger.error("Missing required data for PR creation")
        error_msg = create_error_prompt("Missing material or quantity information")
        return {
            **state,
            "current_step": WorkflowStep.ERROR,
            "error_message": "Missing required data",
            "clarification_question": error_msg
        }

    # Verify user confirmed
    if not state.get("user_confirmed"):
        logger.error("PR execution called without user confirmation")
        return {
            **state,
            "current_step": WorkflowStep.ERROR,
            "error_message": "User confirmation required before PR creation"
        }

    try:
        with db_manager.session_scope() as session:
            pr_repo = create_pr_repository(session)

            # Create the PR
            pr_record = pr_repo.create_pr(
                material_id=material_id,
                quantity=quantity,
                requested_by=requested_by,
                requested_supplier_id=supplier_id
            )

        logger.info(f"PR created successfully: {pr_record['PRNumber']}")

        # Send approval email
        try:
            email_service = EmailService()
            email_sent = email_service.send_approval_email(pr_record)
            if email_sent:
                logger.info(f"Approval email sent for {pr_record['PRNumber']}")
            else:
                logger.warning(f"Failed to send approval email for {pr_record['PRNumber']}")
        except Exception as e:
            logger.error(f"Error sending approval email: {e}")
            # Don't fail PR creation if email fails

        # Generate success message
        success_message = create_success_prompt(
            pr_record['PRNumber'],
            pr_record['TotalEstimatedCost']
        )

        return {
            **state,
            "created_pr_number": pr_record['PRNumber'],
            "created_pr_details": pr_record,
            "current_step": WorkflowStep.COMPLETE,
            "needs_clarification": False,
            "clarification_question": success_message
        }

    except Exception as e:
        logger.error(f"PR creation failed: {e}")
        error_msg = create_error_prompt(str(e))
        return {
            **state,
            "current_step": WorkflowStep.ERROR,
            "error_message": str(e),
            "clarification_question": error_msg
        }
