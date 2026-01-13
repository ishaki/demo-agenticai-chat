"""
Extraction Node - Extracts entities from user input using LLM.
Identifies: material name, quantity, unit, supplier name.
"""

from loguru import logger

from src.agent.state import AgentState, WorkflowStep
from src.llm.client import get_llm_client
from src.llm.prompts import create_extraction_prompt


def extraction_node(state: AgentState) -> AgentState:
    """
    Extract structured entities from user input.

    Args:
        state: Current agent state

    Returns:
        Updated state with extracted entities
    """
    logger.info("=== EXTRACTION NODE ===")

    user_input = state.get("user_input", "")
    if not user_input:
        logger.error("No user input provided")
        return {
            **state,
            "current_step": WorkflowStep.ERROR,
            "error_message": "No user input provided"
        }

    try:
        # Get LLM client
        llm = get_llm_client()

        # Create extraction prompt
        messages = create_extraction_prompt(user_input)

        # Call LLM for extraction (JSON mode)
        response = llm.chat(
            messages,
            response_format="json",
            temperature=0.3,  # Low temperature for more consistent extraction
            max_tokens=500
        )

        # Parse JSON response
        extracted = llm.extract_json(response)

        logger.info(f"Extracted entities: {extracted}")

        # Handle use_different_supplier flag - convert various truthy values to boolean
        use_different = extracted.get("use_different_supplier", False)
        if isinstance(use_different, str):
            use_different = use_different.lower() in ["true", "yes", "1"]
        elif use_different is None:
            use_different = False
        else:
            use_different = bool(use_different)

        if use_different:
            logger.info("✅ Detected 'use_different_supplier' flag in extraction")

        # Validate and convert quantity
        quantity = extracted.get("quantity")
        if quantity is not None:
            # Convert to float if it's a string or other type
            if isinstance(quantity, str):
                try:
                    # Try to parse string numbers (e.g., "20", "20.5")
                    quantity = float(quantity)
                    logger.info(f"Converted quantity from string '{extracted.get('quantity')}' to float: {quantity}")
                except (ValueError, TypeError):
                    logger.warning(f"Could not parse quantity as number: {quantity}, setting to None")
                    quantity = None
            elif isinstance(quantity, (int, float)):
                quantity = float(quantity)
            else:
                logger.warning(f"Unexpected quantity type: {type(quantity)}, value: {quantity}, setting to None")
                quantity = None
            
            if quantity is not None and quantity <= 0:
                logger.warning(f"Invalid quantity (<= 0): {quantity}, setting to None")
                quantity = None
        
        if quantity is not None:
            logger.info(f"✅ Extracted quantity: {quantity} {extracted.get('unit', 'units')}")
        else:
            logger.info("⚠️ No quantity extracted from user input")

        # Update state with extracted information
        updated_state = {
            **state,
            "extracted_material_name": extracted.get("material_name"),
            "extracted_quantity": quantity,
            "extracted_unit": extracted.get("unit"),
            "extracted_supplier_name": extracted.get("supplier_name"),
            "use_different_supplier": use_different,
            "current_step": WorkflowStep.MATERIAL_VALIDATION
        }

        return updated_state

    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        return {
            **state,
            "current_step": WorkflowStep.ERROR,
            "error_message": f"Failed to extract information: {str(e)}"
        }
