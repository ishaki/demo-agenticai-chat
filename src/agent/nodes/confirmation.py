"""
Confirmation Node - Shows PR summary and requests user approval.
Human-in-the-loop gate before creating the PR.
"""

from loguru import logger

from src.agent.state import AgentState, WorkflowStep
from src.repositories.material_repository import create_material_repository
from src.database.connection import db_manager
from src.llm.prompts import create_confirmation_prompt


def confirmation_node(state: AgentState) -> AgentState:
    """
    Generate PR confirmation summary.

    Args:
        state: Current agent state

    Returns:
        Updated state with confirmation summary
    """
    logger.info("=== CONFIRMATION NODE ===")

    material = state.get("selected_material")
    supplier = state.get("selected_supplier")
    quantity = state.get("extracted_quantity")

    if not all([material, quantity]):
        logger.error("Missing required data for confirmation")
        return {
            **state,
            "current_step": WorkflowStep.ERROR,
            "error_message": "Missing material or quantity for confirmation"
        }

    try:
        # Ensure quantity is float
        quantity = float(quantity) if quantity is not None else None
        if quantity is None or quantity <= 0:
            logger.error(f"Invalid quantity for confirmation: {quantity}")
            return {
                **state,
                "current_step": WorkflowStep.ERROR,
                "error_message": "Invalid quantity for confirmation"
            }
        
        # Calculate total cost
        with db_manager.session_scope() as session:
            material_repo = create_material_repository(session)
            total_cost = material_repo.calculate_estimated_cost(
                material['MaterialID'],
                quantity
            )
            
            if total_cost is None:
                logger.error("Failed to calculate total cost")
                return {
                    **state,
                    "current_step": WorkflowStep.ERROR,
                    "error_message": "Failed to calculate total cost"
                }
            
            # Ensure total_cost is float
            total_cost = float(total_cost)

        # Use default supplier info if none selected
        if not supplier:
            supplier = {
                "Name": "Default Supplier",
                "SupplierID": None
            }

        # Generate confirmation message
        confirmation_message = create_confirmation_prompt(
            material,
            quantity,
            supplier,
            total_cost
        )

        logger.info(f"Confirmation summary generated for {quantity} x {material['MaterialName']}")

        return {
            **state,
            "confirmation_summary": confirmation_message,
            "needs_clarification": True,
            "clarification_question": confirmation_message,
            "current_step": WorkflowStep.CONFIRMATION
        }

    except Exception as e:
        logger.error(f"Confirmation generation failed: {e}")
        return {
            **state,
            "current_step": WorkflowStep.ERROR,
            "error_message": f"Confirmation error: {str(e)}"
        }


def confirmation_response_node(state: AgentState) -> AgentState:
    """
    Handle user's confirmation response.

    Args:
        state: Current agent state with user's decision

    Returns:
        Updated state based on user's choice
    """
    logger.info("=== CONFIRMATION RESPONSE NODE ===")

    user_input = state.get("user_input", "").strip().lower()

    # Check if user confirmed
    confirmed = user_input in ["yes", "y", "approve", "confirm", "create", "ok"]

    if confirmed:
        logger.info("User approved PR creation")
        return {
            **state,
            "user_confirmed": True,
            "needs_clarification": False,
            "current_step": WorkflowStep.EXECUTION
        }
    else:
        logger.info("User declined PR creation")
        return {
            **state,
            "user_confirmed": False,
            "current_step": WorkflowStep.COMPLETE,
            "clarification_question": "PR creation cancelled. How else can I help you?"
        }
