"""
Agent Orchestrator - Main entry point for PR Agent interactions.
Manages conversation flow and state across multiple turns.
"""

from typing import Optional, Dict, Any
from uuid import uuid4
from loguru import logger

from src.agent.state import AgentState, create_initial_state, WorkflowStep
from src.agent.graph import get_pr_agent_graph


class PRAgentOrchestrator:
    """
    Orchestrator for managing PR Agent conversations.
    Handles stateful multi-turn conversations and workflow execution.
    """

    def __init__(self, requested_by: str = "user@company.com"):
        """
        Initialize orchestrator.

        Args:
            requested_by: User identifier (email/username)
        """
        self.requested_by = requested_by
        self.session_id = str(uuid4())
        self.current_state: Optional[AgentState] = None
        self.graph = get_pr_agent_graph()

        logger.info(f"PR Agent Orchestrator initialized for {requested_by}")

    def start_new_conversation(self, user_input: str) -> str:
        """
        Start a new PR creation conversation.

        Args:
            user_input: User's initial message

        Returns:
            Agent's response
        """
        logger.info(f"=== NEW CONVERSATION STARTED ===")
        logger.info(f"User input: {user_input}")

        # Create initial state
        self.current_state = create_initial_state(
            user_input=user_input,
            requested_by=self.requested_by,
            session_id=self.session_id
        )

        # Run the workflow
        return self._execute_workflow()

    def continue_conversation(self, user_input: str) -> str:
        """
        Continue an existing conversation.

        Args:
            user_input: User's message

        Returns:
            Agent's response
        """
        if not self.current_state:
            logger.warning("No active conversation, starting new one")
            return self.start_new_conversation(user_input)

        logger.info(f"=== CONTINUING CONVERSATION ===")
        logger.info(f"User input: {user_input}")
        logger.info(f"Current step: {self.current_state.get('current_step')}")

        # Update state with new user input
        self.current_state["user_input"] = user_input

        # Add to conversation history
        history = self.current_state.get("conversation_history", [])
        history.append({"role": "user", "content": user_input})
        self.current_state["conversation_history"] = history

        # Reset clarification flags
        self.current_state["needs_clarification"] = False
        self.current_state["clarification_question"] = None

        # Special handling: route to appropriate response node based on current step
        current_step = self.current_state.get("current_step")
        
        if current_step == WorkflowStep.CONFIRMATION:
            logger.info("At confirmation step, routing to confirmation_response_node")
            from src.agent.nodes.confirmation import confirmation_response_node
            # Process the confirmation response
            self.current_state = confirmation_response_node(self.current_state)
            # If confirmed, directly invoke execution node; otherwise workflow ends
            if self.current_state.get("user_confirmed"):
                from src.agent.nodes.execution import execution_node
                self.current_state = execution_node(self.current_state)
            # Generate response from final state
            response = self._generate_response(self.current_state)
            # Add agent response to history
            history = self.current_state.get("conversation_history", [])
            history.append({"role": "assistant", "content": response})
            self.current_state["conversation_history"] = history
            return response
        
        elif current_step == WorkflowStep.MATERIAL_SELECTION:
            logger.info("At material selection step, routing to material_selection_node")
            from src.agent.nodes.material_validation import material_selection_node
            # Process the material selection
            self.current_state = material_selection_node(self.current_state)
            # Continue workflow from the updated state
            return self._execute_workflow()
        
        elif current_step == WorkflowStep.DUPLICATE_CHECK:
            logger.info("At duplicate check step, routing to duplicate_override_node")
            from src.agent.nodes.duplicate_check import duplicate_override_node
            # Process the duplicate override response
            self.current_state = duplicate_override_node(self.current_state)
            # Continue workflow from the updated state
            return self._execute_workflow()
        
        elif current_step == WorkflowStep.SUPPLIER_SELECTION:
            logger.info("At supplier selection step, routing to supplier_selection_node")
            from src.agent.nodes.supplier_validation import supplier_selection_node
            # Process the supplier selection
            self.current_state = supplier_selection_node(self.current_state)
            # Continue workflow from the updated state
            return self._execute_workflow()

        # Run the workflow from current state
        return self._execute_workflow()

    def _execute_workflow(self) -> str:
        """
        Execute the workflow graph and return agent response.

        Returns:
            Agent's response message
        """
        try:
            # Run the graph
            logger.debug(f"Executing workflow from step: {self.current_state.get('current_step')}")

            result_state = self.graph.invoke(self.current_state)

            # Update current state
            self.current_state = result_state

            # Extract response
            response = self._generate_response(result_state)

            # Add agent response to history
            history = result_state.get("conversation_history", [])
            history.append({"role": "assistant", "content": response})
            self.current_state["conversation_history"] = history

            logger.info(f"Workflow completed. Current step: {result_state.get('current_step')}")

            return response

        except Exception as e:
            logger.error(f"Workflow execution failed: {e}", exc_info=True)
            error_response = (
                f"I encountered an error while processing your request: {str(e)}\n\n"
                "Please try again or contact support if the problem persists."
            )
            return error_response

    def _generate_response(self, state: AgentState) -> str:
        """
        Generate appropriate response based on agent state.

        Args:
            state: Current agent state

        Returns:
            Response message for user
        """
        # Check if there's a clarification question
        if state.get("clarification_question"):
            return state["clarification_question"]

        # Check if workflow completed successfully
        if state.get("current_step") == WorkflowStep.COMPLETE:
            if state.get("created_pr_number"):
                return (
                    f"✅ **Purchase Requisition Created Successfully!**\n\n"
                    f"**PR Number:** {state['created_pr_number']}\n"
                    f"**Total Cost:** ${state['created_pr_details']['TotalEstimatedCost']:.2f}\n\n"
                    "The PR has been submitted and is pending approval.\n\n"
                    "Is there anything else I can help you with?"
                )
            else:
                return "How else can I assist you today?"

        # Check for errors
        if state.get("error_message"):
            return f"❌ Error: {state['error_message']}\n\nPlease try again."

        # Default response
        return "I'm processing your request. Please wait..."

    def get_current_step(self) -> Optional[str]:
        """
        Get current workflow step.

        Returns:
            Current step name or None
        """
        return self.current_state.get("current_step") if self.current_state else None

    def is_conversation_complete(self) -> bool:
        """
        Check if conversation has completed.

        Returns:
            True if workflow is complete or in error state
        """
        if not self.current_state:
            return False

        current_step = self.current_state.get("current_step")
        return current_step in [WorkflowStep.COMPLETE, WorkflowStep.ERROR]

    def reset(self):
        """Reset the orchestrator state for a new conversation."""
        self.current_state = None
        self.session_id = str(uuid4())
        logger.info("Orchestrator reset for new conversation")

    def get_conversation_history(self) -> list:
        """
        Get full conversation history.

        Returns:
            List of conversation messages
        """
        return self.current_state.get("conversation_history", []) if self.current_state else []


# Convenience function for simple usage
def create_pr_from_text(
    user_input: str,
    requested_by: str = "user@company.com"
) -> Dict[str, Any]:
    """
    Simple function to create a PR from text input.
    Handles the entire conversation flow automatically.

    Args:
        user_input: User's request
        requested_by: User identifier

    Returns:
        Dict with PR details or error information
    """
    orchestrator = PRAgentOrchestrator(requested_by=requested_by)

    # This is a simplified version - in reality, you'd need to handle
    # multi-turn conversations interactively
    response = orchestrator.start_new_conversation(user_input)

    return {
        "response": response,
        "state": orchestrator.current_state,
        "complete": orchestrator.is_conversation_complete()
    }


# For testing
if __name__ == "__main__":
    import sys

    print("Testing PR Agent Orchestrator...")
    print("=" * 60)

    # Test simple conversation
    orchestrator = PRAgentOrchestrator(requested_by="test@company.com")

    print("\n[User]: I need 10 boxes of steel screws")
    response = orchestrator.start_new_conversation("I need 10 boxes of steel screws")
    print(f"\n[Agent]: {response}")

    print("\n" + "=" * 60)
    print(f"Current step: {orchestrator.get_current_step()}")
    print(f"Conversation complete: {orchestrator.is_conversation_complete()}")
    print("\n✓ Orchestrator test completed!")
