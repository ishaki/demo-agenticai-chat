"""
Supplier Validation Node - Validates supplier selection.
Uses preferred supplier by default or validates user-specified supplier.
"""

from loguru import logger

from src.agent.state import AgentState, WorkflowStep
from src.repositories.supplier_repository import create_supplier_repository
from src.repositories.material_repository import create_material_repository
from src.repositories.pr_repository import create_pr_repository
from src.database.connection import db_manager
from src.llm.prompts import create_supplier_disambiguation_prompt, create_supplier_selection_prompt


def supplier_validation_node(state: AgentState) -> AgentState:
    """
    Validate supplier for the selected material.

    Args:
        state: Current agent state

    Returns:
        Updated state with supplier information
    """
    logger.info("=== SUPPLIER VALIDATION NODE ===")

    material_id = state.get("selected_material_id")
    supplier_name = state.get("extracted_supplier_name")
    use_different_supplier = state.get("use_different_supplier", False)
    requested_by = state.get("requested_by", "user@company.com")

    if not material_id:
        logger.error("No material selected for supplier validation")
        return {
            **state,
            "current_step": WorkflowStep.ERROR,
            "error_message": "Material must be selected before supplier validation"
        }

    try:
        with db_manager.session_scope() as session:
            material_repo = create_material_repository(session)
            supplier_repo = create_supplier_repository(session)
            pr_repo = create_pr_repository(session)

            # Case 0: User wants different supplier from last purchase
            if use_different_supplier:
                logger.info("=== USER REQUESTED DIFFERENT SUPPLIER FROM LAST PURCHASE ===")
                logger.info(f"Material ID: {material_id}, Requested by: {requested_by}")
                
                # Get last PR for this material
                last_pr = pr_repo.get_last_pr_for_material(material_id, requested_by)
                
                if last_pr and last_pr.get("RequestedSupplierID"):
                    last_supplier_id = last_pr["RequestedSupplierID"]
                    last_supplier_name = last_pr.get("SupplierName", "previous supplier")
                    logger.info(f"Last purchase (PR {last_pr.get('PRNumber', 'N/A')}) used supplier: {last_supplier_name} (ID: {last_supplier_id})")
                    
                    # Get alternative suppliers (excluding the last one used)
                    alternative_suppliers = supplier_repo.get_alternative_suppliers(
                        exclude_supplier_id=last_supplier_id,
                        limit=10
                    )
                    logger.info(f"Found {len(alternative_suppliers)} alternative suppliers (excluding {last_supplier_name})")
                    
                    # Check preferred supplier
                    preferred = material_repo.get_preferred_supplier(material_id)
                    if preferred:
                        logger.info(f"Preferred supplier: {preferred['Name']} (ID: {preferred['SupplierID']})")
                    
                    # Priority 1: Use preferred supplier if it's different from last
                    if preferred and preferred['SupplierID'] != last_supplier_id:
                        logger.info(f"✅ Using preferred supplier (different from last): {preferred['Name']}")
                        # Double-check: ensure we're not using the same supplier
                        assert preferred['SupplierID'] != last_supplier_id, "Preferred supplier should be different from last"
                        return {
                            **state,
                            "selected_supplier_id": preferred['SupplierID'],
                            "selected_supplier": preferred,
                            "current_step": WorkflowStep.DUPLICATE_CHECK
                        }
                    
                    # Priority 2: Use first available alternative supplier
                    if alternative_suppliers:
                        selected = alternative_suppliers[0]
                        # Double-check: ensure we're not using the same supplier
                        if selected['SupplierID'] == last_supplier_id:
                            logger.error(f"❌ ERROR: Alternative supplier is the same as last supplier!")
                            # Try next alternative
                            if len(alternative_suppliers) > 1:
                                selected = alternative_suppliers[1]
                            else:
                                raise RuntimeError("No valid alternative suppliers found")
                        
                        logger.info(f"✅ Using alternative supplier: {selected['Name']} (ID: {selected['SupplierID']}) - different from {last_supplier_name}")
                        return {
                            **state,
                            "selected_supplier_id": selected['SupplierID'],
                            "selected_supplier": selected,
                            "current_step": WorkflowStep.DUPLICATE_CHECK
                        }
                    
                    # No alternatives found - cannot fulfill request
                    error_msg = (
                        f"Cannot fulfill 'different supplier' request: "
                        f"Only one supplier ({last_supplier_name}) is available for this material. "
                        f"Please specify a different supplier name or contact procurement."
                    )
                    logger.error(f"❌ {error_msg}")
                    return {
                        **state,
                        "current_step": WorkflowStep.ERROR,
                        "error_message": error_msg,
                        "needs_clarification": True,
                        "clarification_question": error_msg
                    }
                else:
                    # No previous PR found
                    logger.info("No previous purchase found for this material")
                    # Use preferred supplier as normal
                    preferred = material_repo.get_preferred_supplier(material_id)
                    if preferred:
                        logger.info(f"Using preferred supplier: {preferred['Name']} (no previous purchase to compare)")
                        return {
                            **state,
                            "selected_supplier_id": preferred['SupplierID'],
                            "selected_supplier": preferred,
                            "current_step": WorkflowStep.DUPLICATE_CHECK
                        }

            # Case 1: User specified a supplier
            if supplier_name:
                logger.info(f"User requested supplier: {supplier_name}")
                candidates = supplier_repo.search_by_name(supplier_name)

                # No suppliers found
                if len(candidates) == 0:
                    logger.warning(f"No suppliers found for '{supplier_name}'")
                    # Fall back to preferred supplier
                    preferred = material_repo.get_preferred_supplier(material_id)
                    if preferred:
                        logger.info(f"Using preferred supplier: {preferred['Name']}")
                        return {
                            **state,
                            "selected_supplier_id": preferred['SupplierID'],
                            "selected_supplier": preferred,
                            "current_step": WorkflowStep.DUPLICATE_CHECK
                        }
                    else:
                        # No preferred supplier either
                        return {
                            **state,
                            "selected_supplier_id": None,
                            "selected_supplier": None,
                            "current_step": WorkflowStep.DUPLICATE_CHECK
                        }

                # Single supplier match
                if len(candidates) == 1:
                    supplier = candidates[0]
                    logger.info(f"Single supplier match: {supplier['Name']}")
                    return {
                        **state,
                        "selected_supplier_id": supplier['SupplierID'],
                        "selected_supplier": supplier,
                        "supplier_candidates": candidates,
                        "current_step": WorkflowStep.DUPLICATE_CHECK
                    }

                # Multiple suppliers - need disambiguation
                message = create_supplier_disambiguation_prompt(supplier_name, candidates)
                return {
                    **state,
                    "supplier_candidates": candidates,
                    "needs_clarification": True,
                    "clarification_question": message,
                    "current_step": WorkflowStep.SUPPLIER_VALIDATION
                }

            # Case 2: No supplier specified - show available suppliers for selection
            logger.info("No supplier specified - showing available suppliers for selection")
            
            # Get all active suppliers
            all_suppliers = supplier_repo.get_active_suppliers(limit=20)
            
            # Get preferred supplier
            preferred = material_repo.get_preferred_supplier(material_id)
            preferred_id = preferred['SupplierID'] if preferred else None
            
            # Sort suppliers: preferred first, then alphabetically
            if preferred and preferred_id:
                # Put preferred supplier first
                sorted_suppliers = [preferred]
                for s in all_suppliers:
                    if s['SupplierID'] != preferred_id:
                        sorted_suppliers.append(s)
                all_suppliers = sorted_suppliers[:20]  # Limit to 20
            
            if len(all_suppliers) == 0:
                logger.warning("No active suppliers found")
                return {
                    **state,
                    "selected_supplier_id": None,
                    "selected_supplier": None,
                    "current_step": WorkflowStep.DUPLICATE_CHECK,
                    "needs_clarification": True,
                    "clarification_question": "No suppliers are currently available. Please contact procurement."
                }
            
            # Show supplier selection prompt
            selection_message = create_supplier_selection_prompt(all_suppliers, preferred_id)
            
            logger.info(f"Showing {len(all_suppliers)} suppliers for user selection")
            return {
                **state,
                "supplier_candidates": all_suppliers,
                "needs_clarification": True,
                "clarification_question": selection_message,
                "current_step": WorkflowStep.SUPPLIER_SELECTION
            }

    except Exception as e:
        logger.error(f"Supplier validation failed: {e}")
        return {
            **state,
            "current_step": WorkflowStep.ERROR,
            "error_message": f"Supplier validation error: {str(e)}"
        }


def supplier_selection_node(state: AgentState) -> AgentState:
    """
    Handle user selection from supplier candidates.

    Args:
        state: Current agent state with user's selection

    Returns:
        Updated state with selected supplier
    """
    logger.info("=== SUPPLIER SELECTION NODE ===")

    user_input = state.get("user_input", "").strip().lower()
    candidates = state.get("supplier_candidates", [])

    if not candidates:
        logger.error("No supplier candidates to select from")
        return {
            **state,
            "current_step": WorkflowStep.ERROR,
            "error_message": "No suppliers to select from"
        }

    try:
        # Check for "preferred" keyword
        if user_input in ["preferred", "pref", "default", "recommended"]:
            # Find preferred supplier in candidates
            for supplier in candidates:
                # Check if it's marked as preferred (usually first in list)
                if supplier.get('SupplierID'):
                    # Get material to check preferred supplier
                    material_id = state.get("selected_material_id")
                    if material_id:
                        with db_manager.session_scope() as session:
                            from src.repositories.material_repository import create_material_repository
                            material_repo = create_material_repository(session)
                            preferred = material_repo.get_preferred_supplier(material_id)
                            if preferred and preferred['SupplierID'] == supplier['SupplierID']:
                                logger.info(f"User selected preferred supplier: {supplier['Name']}")
                                return {
                                    **state,
                                    "selected_supplier_id": supplier['SupplierID'],
                                    "selected_supplier": supplier,
                                    "needs_clarification": False,
                                    "current_step": WorkflowStep.DUPLICATE_CHECK
                                }
            # If no preferred found, use first one (usually preferred is first)
            selected = candidates[0]
            logger.info(f"Using first supplier (likely preferred): {selected['Name']}")
            return {
                **state,
                "selected_supplier_id": selected['SupplierID'],
                "selected_supplier": selected,
                "needs_clarification": False,
                "current_step": WorkflowStep.DUPLICATE_CHECK
            }

        # Try to parse as number (1, 2, 3, etc.)
        selection_idx = int(user_input) - 1  # Convert to 0-indexed

        if 0 <= selection_idx < len(candidates):
            selected = candidates[selection_idx]
            logger.info(f"User selected supplier {selection_idx + 1}: {selected['Name']}")

            return {
                **state,
                "selected_supplier_id": selected['SupplierID'],
                "selected_supplier": selected,
                "needs_clarification": False,
                "current_step": WorkflowStep.DUPLICATE_CHECK
            }
        else:
            return {
                **state,
                "needs_clarification": True,
                "clarification_question": f"Invalid selection. Please enter a number between 1 and {len(candidates)}, or type 'preferred'.",
                "current_step": WorkflowStep.SUPPLIER_SELECTION
            }

    except ValueError:
        # Not a number and not "preferred" - treat as supplier name search
        logger.info(f"User provided supplier name: {user_input}")
        # Re-run supplier validation with the new input as supplier name
        return {
            **state,
            "extracted_supplier_name": user_input,
            "current_step": WorkflowStep.SUPPLIER_VALIDATION
        }
