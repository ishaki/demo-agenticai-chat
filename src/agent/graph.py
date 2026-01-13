"""
LangGraph Workflow - Builds the state graph for the PR Agent.
Defines nodes and conditional edges for the ReAct pattern workflow.
"""

from typing import Literal
from langgraph.graph import StateGraph, END
from loguru import logger

from src.agent.state import AgentState, WorkflowStep
from src.agent.nodes.extraction import extraction_node
from src.agent.nodes.material_validation import (
    material_validation_node,
    material_selection_node
)
from src.agent.nodes.supplier_validation import (
    supplier_validation_node,
    supplier_selection_node
)
from src.agent.nodes.duplicate_check import (
    duplicate_check_node,
    duplicate_override_node
)
from src.agent.nodes.confirmation import (
    confirmation_node,
    confirmation_response_node
)
from src.agent.nodes.execution import execution_node


def should_continue_from_material_validation(
    state: AgentState
) -> Literal["material_selection", "supplier_validation"]:
    """
    Determine next step after material validation.

    Returns:
        - "material_selection" if user needs to clarify/select
        - "supplier_validation" if material is confirmed
    """
    needs_clarification = state.get("needs_clarification", False)

    if needs_clarification:
        logger.debug("Material validation requires user input")
        return "material_selection"
    else:
        logger.debug("Material validated, proceeding to supplier validation")
        return "supplier_validation"


def should_continue_from_duplicate_check(
    state: AgentState
) -> Literal["duplicate_override", "confirmation"]:
    """
    Determine next step after duplicate check.

    Returns:
        - "duplicate_override" if duplicates found and need user decision
        - "confirmation" if no duplicates or override confirmed
    """
    has_duplicates = len(state.get("duplicate_prs", [])) > 0
    already_overridden = state.get("duplicate_override", False)

    if has_duplicates and not already_overridden:
        logger.debug("Duplicates found, requesting user override")
        return "duplicate_override"
    else:
        logger.debug("No duplicates or override confirmed, proceeding to confirmation")
        return "confirmation"


def should_continue_from_confirmation(
    state: AgentState
):
    """
    Determine next step after showing confirmation.

    Returns:
        - END if waiting for user approval (stop workflow and wait for user input)
        - "execution" if already approved
        - END if user declined
    """
    user_confirmed = state.get("user_confirmed")

    if user_confirmed is None:
        # Stop workflow and wait for user input
        logger.debug("Waiting for user confirmation - stopping workflow")
        return END
    elif user_confirmed:
        logger.debug("User confirmed, proceeding to execution")
        return "execution"
    else:
        logger.debug("User declined, ending workflow")
        return END


def build_pr_agent_graph() -> StateGraph:
    """
    Build the LangGraph state graph for the PR Agent.

    Workflow:
        START
          ↓
        extraction (LLM extracts entities)
          ↓
        material_validation (search & validate material)
          ↓
        [if clarification needed] → material_selection → [back to extraction or continue]
          ↓
        supplier_validation (validate/use preferred supplier)
          ↓
        duplicate_check (24-hour duplicate detection)
          ↓
        [if duplicates] → duplicate_override → [continue or cancel]
          ↓
        confirmation (show summary, request approval)
          ↓
        confirmation_response (wait for yes/no)
          ↓
        [if approved] → execution (create PR in database)
          ↓
        END

    Returns:
        Compiled StateGraph
    """
    logger.info("Building PR Agent workflow graph...")

    # Initialize graph
    workflow = StateGraph(AgentState)

    # Add all nodes
    workflow.add_node("extraction", extraction_node)
    workflow.add_node("material_validation", material_validation_node)
    workflow.add_node("material_selection", material_selection_node)
    workflow.add_node("supplier_validation", supplier_validation_node)
    workflow.add_node("supplier_selection", supplier_selection_node)
    workflow.add_node("duplicate_check", duplicate_check_node)
    workflow.add_node("duplicate_override", duplicate_override_node)
    workflow.add_node("confirmation", confirmation_node)
    workflow.add_node("confirmation_response", confirmation_response_node)
    workflow.add_node("execution", execution_node)

    # Set entry point
    workflow.set_entry_point("extraction")

    # Define edges
    # extraction → material_validation
    workflow.add_edge("extraction", "material_validation")

    # material_validation → [conditional] → material_selection OR supplier_validation
    workflow.add_conditional_edges(
        "material_validation",
        should_continue_from_material_validation,
        {
            "material_selection": "material_selection",
            "supplier_validation": "supplier_validation"
        }
    )

    # material_selection → extraction (if new search term) OR supplier_validation (if selected)
    # Note: This is handled within material_selection_node by updating current_step
    workflow.add_edge("material_selection", "supplier_validation")

    # supplier_validation → [conditional] → END (wait for user) OR duplicate_check
    def should_continue_from_supplier_validation(
        state: AgentState
    ):
        """
        Determine next step after supplier validation.
        
        Returns:
            - END if user needs to select from options (stop workflow and wait for user input)
            - "duplicate_check" if supplier is confirmed
        """
        needs_clarification = state.get("needs_clarification", False)
        selected_supplier_id = state.get("selected_supplier_id")
        current_step = state.get("current_step")
        
        if needs_clarification and not selected_supplier_id and current_step == WorkflowStep.SUPPLIER_SELECTION:
            logger.debug("Supplier validation requires user selection - stopping workflow")
            return END
        else:
            logger.debug("Supplier validated, proceeding to duplicate check")
            return "duplicate_check"
    
    workflow.add_conditional_edges(
        "supplier_validation",
        should_continue_from_supplier_validation,
        {
            END: END,
            "duplicate_check": "duplicate_check"
        }
    )

    # duplicate_check → [conditional] → duplicate_override OR confirmation
    workflow.add_conditional_edges(
        "duplicate_check",
        should_continue_from_duplicate_check,
        {
            "duplicate_override": "duplicate_override",
            "confirmation": "confirmation"
        }
    )

    # duplicate_override → confirmation
    workflow.add_edge("duplicate_override", "confirmation")

    # confirmation → [conditional] → END (wait for user input) OR execution (if already confirmed)
    workflow.add_conditional_edges(
        "confirmation",
        should_continue_from_confirmation,
        {
            "execution": "execution",
            END: END
        }
    )

    # confirmation_response → [conditional] → execution OR END
    workflow.add_conditional_edges(
        "confirmation_response",
        should_continue_from_confirmation,
        {
            "confirmation_response": "confirmation_response",
            "execution": "execution",
            END: END
        }
    )

    # execution → END
    workflow.add_edge("execution", END)

    # Compile the graph
    logger.info("PR Agent workflow graph compiled successfully")
    return workflow.compile()


# Singleton graph instance
_pr_agent_graph = None


def get_pr_agent_graph():
    """
    Get singleton PR Agent graph instance.

    Returns:
        Compiled StateGraph
    """
    global _pr_agent_graph
    if _pr_agent_graph is None:
        _pr_agent_graph = build_pr_agent_graph()
    return _pr_agent_graph
