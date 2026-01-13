"""
Agent State Schema - Defines the state structure for the LangGraph agent.
This state is passed between all nodes in the agent workflow.
"""

from typing import TypedDict, List, Dict, Any, Optional, Literal


class AgentState(TypedDict, total=False):
    """
    State schema for the PR Agent workflow.

    Fields:
        # User interaction
        user_input: Raw user message
        conversation_history: List of previous messages

        # Extracted entities
        extracted_material_name: Material name from user input
        extracted_quantity: Quantity requested
        extracted_unit: Unit of measure (optional)
        extracted_supplier_name: Supplier name from user input (optional)

        # Material search & validation
        material_candidates: List of potential material matches
        selected_material_id: Final confirmed material ID
        selected_material: Full material record

        # Supplier validation
        supplier_candidates: List of potential supplier matches
        selected_supplier_id: Final confirmed supplier ID
        selected_supplier: Full supplier record

        # Duplicate detection
        duplicate_prs: List of existing duplicate PRs
        duplicate_override: User confirmed to proceed despite duplicates

        # Confirmation
        confirmation_summary: Human-readable PR summary for approval
        user_confirmed: User approved PR creation (True/False)

        # Execution
        created_pr_number: PR Number after successful creation
        created_pr_details: Full PR record after creation

        # Flow control
        current_step: Current workflow step
        needs_clarification: Flag indicating user input needed
        clarification_question: Question to ask user
        error_message: Error details if something went wrong

        # Metadata
        requested_by: User identifier (email/username)
        session_id: Conversation session ID
    """

    # User interaction
    user_input: str
    conversation_history: List[Dict[str, str]]

    # Extracted entities
    extracted_material_name: Optional[str]
    extracted_quantity: Optional[float]
    extracted_unit: Optional[str]
    extracted_supplier_name: Optional[str]
    use_different_supplier: bool  # Flag for "different supplier from last purchase"

    # Material search & validation
    material_candidates: List[Dict[str, Any]]
    selected_material_id: Optional[int]
    selected_material: Optional[Dict[str, Any]]

    # Supplier validation
    supplier_candidates: List[Dict[str, Any]]
    selected_supplier_id: Optional[int]
    selected_supplier: Optional[Dict[str, Any]]

    # Duplicate detection
    duplicate_prs: List[Dict[str, Any]]
    duplicate_override: bool

    # Confirmation
    confirmation_summary: Optional[str]
    user_confirmed: Optional[bool]

    # Execution
    created_pr_number: Optional[str]
    created_pr_details: Optional[Dict[str, Any]]

    # Flow control
    current_step: str
    needs_clarification: bool
    clarification_question: Optional[str]
    error_message: Optional[str]

    # Metadata
    requested_by: str
    session_id: Optional[str]


# Workflow step constants
class WorkflowStep:
    """Constants for workflow steps."""
    START = "start"
    EXTRACTION = "extraction"
    MATERIAL_VALIDATION = "material_validation"
    MATERIAL_SELECTION = "material_selection"
    SUPPLIER_VALIDATION = "supplier_validation"
    SUPPLIER_SELECTION = "supplier_selection"
    DUPLICATE_CHECK = "duplicate_check"
    CONFIRMATION = "confirmation"
    EXECUTION = "execution"
    COMPLETE = "complete"
    ERROR = "error"


# Helper functions for state initialization and updates

def create_initial_state(
    user_input: str,
    requested_by: str = "user@company.com",
    session_id: Optional[str] = None
) -> AgentState:
    """
    Create initial agent state from user input.

    Args:
        user_input: User's message
        requested_by: User identifier
        session_id: Conversation session ID

    Returns:
        Initialized AgentState
    """
    return AgentState(
        user_input=user_input,
        conversation_history=[],
        extracted_material_name=None,
        extracted_quantity=None,
        extracted_unit=None,
        extracted_supplier_name=None,
        use_different_supplier=False,
        material_candidates=[],
        selected_material_id=None,
        selected_material=None,
        supplier_candidates=[],
        selected_supplier_id=None,
        selected_supplier=None,
        duplicate_prs=[],
        duplicate_override=False,
        confirmation_summary=None,
        user_confirmed=None,
        created_pr_number=None,
        created_pr_details=None,
        current_step=WorkflowStep.START,
        needs_clarification=False,
        clarification_question=None,
        error_message=None,
        requested_by=requested_by,
        session_id=session_id
    )


def update_state(state: AgentState, **kwargs) -> AgentState:
    """
    Update agent state with new values.

    Args:
        state: Current state
        **kwargs: Fields to update

    Returns:
        Updated state
    """
    updated = state.copy()
    updated.update(kwargs)
    return updated


def add_to_conversation_history(
    state: AgentState,
    role: Literal["user", "assistant"],
    content: str
) -> AgentState:
    """
    Add a message to conversation history.

    Args:
        state: Current state
        role: Message role (user or assistant)
        content: Message content

    Returns:
        Updated state
    """
    history = state.get("conversation_history", [])
    history.append({"role": role, "content": content})

    updated = state.copy()
    updated["conversation_history"] = history
    return updated


def is_state_complete(state: AgentState) -> bool:
    """
    Check if the workflow has completed successfully.

    Args:
        state: Current state

    Returns:
        True if PR was created successfully
    """
    return (
        state.get("current_step") == WorkflowStep.COMPLETE
        and state.get("created_pr_number") is not None
    )


def has_error(state: AgentState) -> bool:
    """
    Check if the workflow encountered an error.

    Args:
        state: Current state

    Returns:
        True if error occurred
    """
    return (
        state.get("current_step") == WorkflowStep.ERROR
        or state.get("error_message") is not None
    )
