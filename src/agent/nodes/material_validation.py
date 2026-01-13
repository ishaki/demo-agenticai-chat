"""
Material Validation Node - Validates and disambiguates material selection.
Handles: single match, multiple matches, no match scenarios.
"""

from loguru import logger

from src.agent.state import AgentState, WorkflowStep
from src.repositories.material_repository import create_material_repository
from src.database.connection import db_manager
from src.llm.prompts import (
    create_material_disambiguation_prompt,
    create_no_material_found_prompt,
    create_quantity_clarification_prompt
)


def material_validation_node(state: AgentState) -> AgentState:
    """
    Validate material and handle disambiguation.

    Args:
        state: Current agent state

    Returns:
        Updated state with material validation results
    """
    logger.info("=== MATERIAL VALIDATION NODE ===")

    material_name = state.get("extracted_material_name")

    # Check if material name was extracted
    if not material_name:
        logger.warning("No material name extracted from user input")
        return {
            **state,
            "current_step": WorkflowStep.ERROR,
            "needs_clarification": True,
            "clarification_question": "I couldn't identify what material you need. Please specify the material name."
        }

    try:
        # Search for materials
        with db_manager.session_scope() as session:
            repo = create_material_repository(session)
            candidates = repo.search_by_name(material_name, include_inactive=False)

        logger.info(f"Found {len(candidates)} material candidates for '{material_name}'")

        # Scenario A: No matches found
        if len(candidates) == 0:
            message = create_no_material_found_prompt(material_name)
            return {
                **state,
                "material_candidates": [],
                "needs_clarification": True,
                "clarification_question": message,
                "current_step": WorkflowStep.MATERIAL_SELECTION
            }

        # Scenario B: Single match - auto-select
        if len(candidates) == 1:
            material = candidates[0]
            logger.info(f"Single material match: {material['MaterialName']} (ID: {material['MaterialID']})")

            # Check if quantity is available
            quantity = state.get("extracted_quantity")
            if not quantity:
                message = create_quantity_clarification_prompt(material['MaterialName'])
                return {
                    **state,
                    "material_candidates": candidates,
                    "selected_material_id": material['MaterialID'],
                    "selected_material": material,
                    "needs_clarification": True,
                    "clarification_question": message,
                    "current_step": WorkflowStep.MATERIAL_SELECTION
                }

            # Material and quantity confirmed
            return {
                **state,
                "material_candidates": candidates,
                "selected_material_id": material['MaterialID'],
                "selected_material": material,
                "needs_clarification": False,
                "current_step": WorkflowStep.SUPPLIER_VALIDATION
            }

        # Scenario C: Multiple matches - need disambiguation
        message = create_material_disambiguation_prompt(material_name, candidates)
        return {
            **state,
            "material_candidates": candidates,
            "needs_clarification": True,
            "clarification_question": message,
            "current_step": WorkflowStep.MATERIAL_SELECTION
        }

    except Exception as e:
        logger.error(f"Material validation failed: {e}")
        return {
            **state,
            "current_step": WorkflowStep.ERROR,
            "error_message": f"Material validation error: {str(e)}"
        }


def material_selection_node(state: AgentState) -> AgentState:
    """
    Handle user selection from material candidates.

    Args:
        state: Current agent state with user's selection

    Returns:
        Updated state with selected material
    """
    logger.info("=== MATERIAL SELECTION NODE ===")

    user_input = state.get("user_input", "").strip()
    candidates = state.get("material_candidates", [])

    if not candidates:
        logger.error("No material candidates to select from")
        return {
            **state,
            "current_step": WorkflowStep.ERROR,
            "error_message": "No materials to select from"
        }

    try:
        # Try to parse as number (1, 2, 3, etc.)
        selection_idx = int(user_input) - 1  # Convert to 0-indexed

        if 0 <= selection_idx < len(candidates):
            selected = candidates[selection_idx]
            logger.info(f"User selected material {selection_idx + 1}: {selected['MaterialName']}")

            # Check if quantity is available
            quantity = state.get("extracted_quantity")
            if not quantity:
                message = create_quantity_clarification_prompt(selected['MaterialName'])
                return {
                    **state,
                    "selected_material_id": selected['MaterialID'],
                    "selected_material": selected,
                    "needs_clarification": True,
                    "clarification_question": message,
                    "current_step": WorkflowStep.MATERIAL_SELECTION
                }

            # Selection confirmed with quantity
            return {
                **state,
                "selected_material_id": selected['MaterialID'],
                "selected_material": selected,
                "needs_clarification": False,
                "current_step": WorkflowStep.SUPPLIER_VALIDATION
            }
        else:
            return {
                **state,
                "needs_clarification": True,
                "clarification_question": f"Invalid selection. Please enter a number between 1 and {len(candidates)}.",
                "current_step": WorkflowStep.MATERIAL_SELECTION
            }

    except ValueError:
        # Not a number - treat as new search term
        logger.info(f"User provided new material description: {user_input}")
        # Re-run extraction with new input
        return {
            **state,
            "current_step": WorkflowStep.EXTRACTION
        }
