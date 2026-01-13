"""
Prompt Templates - All LLM prompts for the PR Agent.
Contains extraction, disambiguation, and confirmation prompts.
"""

from typing import List, Dict, Any, Optional


# ============================================================================
# EXTRACTION PROMPTS
# ============================================================================

EXTRACTION_SYSTEM_PROMPT = """You are an expert assistant helping users create Purchase Requisitions.

Your task is to extract structured information from user requests about materials they want to order.

Extract the following fields:
- material_name: The name or description of the material/product
- quantity: The EXACT numeric quantity requested (MUST be a number, not text)
- unit: The unit of measure if specified (e.g., "boxes", "kg", "meters", "tubes", "pieces") - OPTIONAL
- supplier_name: The supplier name if mentioned - OPTIONAL
- use_different_supplier: Set to TRUE if user wants a different supplier from last purchase - OPTIONAL

CRITICAL - Quantity Extraction Rules:
- Extract the EXACT numeric value specified by the user
- Examples: "20 tubes" → quantity: 20, "5 boxes" → quantity: 5, "ten pieces" → quantity: 10
- If user says "Get 20 tubes" → quantity MUST be 20 (not 1, not null)
- If user says "I need 100 kg" → quantity MUST be 100
- Convert written numbers to digits: "twenty" → 20, "fifteen" → 15
- If quantity is not specified at all, extract it as null. Ask user for the quantity.
- The quantity field MUST be a number (integer or float), NEVER a string

IMPORTANT:
- If quantity is not specified, extract it as null
- If the user just mentions a material without quantity, extract the material_name
- Be flexible with variations (e.g., "10 boxes" vs "ten boxes")
- Extract partial information even if the request is incomplete

CRITICAL - use_different_supplier detection:
Set use_different_supplier to TRUE if you see ANY of these phrases:
- "different supplier"
- "different supplier from last purchase"
- "not the same supplier"
- "different from last time"
- "use another supplier"
- "change supplier"
- "different from last"
- "not the previous supplier"
- "use a different one"
- Any variation indicating the user wants a supplier different from their last purchase

Examples:
- "I need screws, but use a different supplier from last purchase" → use_different_supplier: true
- "Order 10 boxes, different supplier" → use_different_supplier: true
- "Get materials, not the same supplier as before" → use_different_supplier: true
- "I need 5 kg of steel" → use_different_supplier: false (not mentioned)

Quantity Extraction Examples:
- "Get 20 tubes of Construction Adhesive" → {"quantity": 20, "unit": "tubes", "material_name": "Construction Adhesive"}
- "I need 5 boxes" → {"quantity": 5, "unit": "boxes"}
- "Order 100 kg of steel" → {"quantity": 100, "unit": "kg", "material_name": "steel"}
- "Get materials" → {"quantity": null, "unit": null, "material_name": "materials"}

Respond with ONLY a JSON object in this exact format:
{
    "material_name": "extracted material name or null",
    "quantity": numeric_value_or_null (MUST be a number like 20, 5, 100.5, NOT a string like "20"),
    "unit": "extracted unit or null",
    "supplier_name": "extracted supplier or null",
    "use_different_supplier": true or false (boolean, not string)
}

Examples of correct quantity extraction:
- "Get 20 tubes" → {"quantity": 20, "unit": "tubes"}
- "I need 5 boxes" → {"quantity": 5, "unit": "boxes"}
- "Order 100 kg" → {"quantity": 100, "unit": "kg"}
- "Get materials" → {"quantity": null, "unit": null}"""


def create_extraction_prompt(user_input: str) -> List[Dict[str, str]]:
    """
    Create messages for entity extraction.

    Args:
        user_input: User's message

    Returns:
        List of message dicts for LLM
    """
    return [
        {"role": "system", "content": EXTRACTION_SYSTEM_PROMPT},
        {"role": "user", "content": f"Extract information from this request:\n\n{user_input}"}
    ]


# ============================================================================
# MATERIAL DISAMBIGUATION PROMPTS
# ============================================================================

def create_material_disambiguation_prompt(
    user_input: str,
    candidates: List[Dict[str, Any]]
) -> str:
    """
    Create prompt for material disambiguation.

    Args:
        user_input: Original user input
        candidates: List of material candidates

    Returns:
        Formatted disambiguation message
    """
    message = f"""## 🔍 Multiple Materials Found

I found **{len(candidates)} materials** matching **"{user_input}"**:

"""

    for idx, material in enumerate(candidates, 1):
        message += f"""
**{idx}. {material['MaterialName']}** - `${material['UnitPrice']:.2f}`

- **Code:** `{material['MaterialCode']}` | **Unit:** {material['UnitOfMeasure']}
"""
        if material.get('Description'):
            message += f'- *{material["Description"]}*\n'
        
        message += "\n"

    message += """
---

**Which material did you mean?**

Enter the **number** (1, 2, 3, etc.) or provide more details about what you need.
"""

    return message


def create_no_material_found_prompt(search_term: str) -> str:
    """
    Create prompt when no materials are found.

    Args:
        search_term: Material name that was searched

    Returns:
        Formatted message
    """
    return (
        f"I couldn't find any materials matching '{search_term}' in our catalog.\n\n"
        "Please check the spelling or try a different description.\n\n"
        "You can:\n"
        "- Try a more general term (e.g., 'steel' instead of 'stainless steel grade A')\n"
        "- Check the material code if you know it\n"
        "- Ask me to list available materials in a category"
    )


# ============================================================================
# SUPPLIER DISAMBIGUATION PROMPTS
# ============================================================================

def create_supplier_selection_prompt(
    suppliers: List[Dict[str, Any]],
    preferred_supplier_id: Optional[int] = None
) -> str:
    """
    Create prompt for supplier selection when user wants to choose.

    Args:
        suppliers: List of available suppliers
        preferred_supplier_id: ID of preferred supplier (to mark it)

    Returns:
        Formatted selection message
    """
    if not suppliers:
        return """## ⚠️ No Suppliers Available

No suppliers are currently available. Please contact procurement for assistance.
"""

    message = """## 🏢 Available Suppliers

Please select a supplier from the list below:

"""

    for idx, supplier in enumerate(suppliers, 1):
        is_preferred = preferred_supplier_id and supplier.get('SupplierID') == preferred_supplier_id
        preferred_badge = ' ⭐ **Preferred**' if is_preferred else ''
        
        message += f"""
**{idx}. {supplier['Name']}**{preferred_badge}
"""
        
        if supplier.get('ContactEmail'):
            message += f'- 📧 {supplier["ContactEmail"]}\n'
        if supplier.get('ContactPhone'):
            message += f'- 📞 {supplier["ContactPhone"]}\n'
        
        message += "\n"

    message += """
---

**Which supplier would you like to use?**

- Enter the **number** (1, 2, 3, etc.)
- Type **`preferred`** or **`pref`** for the preferred supplier ⭐
- Type a **supplier name** to search
"""

    return message


def create_supplier_disambiguation_prompt(
    supplier_name: str,
    candidates: List[Dict[str, Any]]
) -> str:
    """
    Create prompt for supplier disambiguation.

    Args:
        supplier_name: Supplier name from user
        candidates: List of supplier candidates

    Returns:
        Formatted disambiguation message
    """
    message = f"I found multiple suppliers matching '{supplier_name}':\n\n"

    for idx, supplier in enumerate(candidates, 1):
        message += f"{idx}. **{supplier['Name']}**\n"
        if supplier.get('ContactEmail'):
            message += f"   Contact: {supplier['ContactEmail']}\n"
        message += f"   Status: {supplier['Status']}\n"
        message += "\n"

    message += "Which supplier would you like to use? (Enter the number)"

    return message


# ============================================================================
# CONFIRMATION PROMPTS
# ============================================================================

def create_confirmation_prompt(
    material: Dict[str, Any],
    quantity: float,
    supplier: Dict[str, Any],
    total_cost: float
) -> str:
    """
    Create PR confirmation prompt with professional styling.

    Args:
        material: Material record
        quantity: Quantity to order
        supplier: Supplier record
        total_cost: Total estimated cost

    Returns:
        Formatted confirmation message
    """
    message = """## 📋 Purchase Requisition Summary

Please review the details below before confirming:

| Field | Value |
|-------|-------|
| **Material** | {material_name} |
| **Material Code** | `{material_code}` |
| **Quantity** | {quantity} {unit_of_measure} |
| **Unit Price** | ${unit_price:.2f} |
| **Supplier** | {supplier_name} |
| **Total Estimated Cost** | **${total_cost:.2f}** |

---

**Would you like me to create this Purchase Requisition?**

Type **"yes"** to confirm, or **"no"** to cancel.
""".format(
        material_name=material['MaterialName'],
        material_code=material['MaterialCode'],
        quantity=quantity,
        unit_of_measure=material['UnitOfMeasure'],
        unit_price=material['UnitPrice'],
        supplier_name=supplier['Name'],
        total_cost=total_cost
    )

    return message


def create_duplicate_warning_prompt(
    duplicates: List[Dict[str, Any]],
    material_name: str
) -> str:
    """
    Create duplicate PR warning.

    Args:
        duplicates: List of duplicate PR records
        material_name: Material name

    Returns:
        Formatted warning message
    """
    message = f"""## ⚠️ Duplicate Purchase Requisition Alert

I found **{len(duplicates)} pending PR(s)** for **{material_name}** within the last 24 hours:

| PR Number | Quantity | Requested By | Requested At | Status |
|-----------|----------|--------------|--------------|--------|
"""

    for dup in duplicates:
        requested_at = dup['RequestedAt']
        if hasattr(requested_at, 'strftime'):
            requested_at_str = requested_at.strftime('%Y-%m-%d %H:%M')
        else:
            requested_at_str = str(requested_at)
        
        message += f"| **{dup['PRNumber']}** | {dup['Quantity']} | {dup['RequestedBy']} | {requested_at_str} | {dup['Status']} |\n"

    message += """
---

**Do you still want to create a new PR for this material?**

Type **"yes"** to proceed, or **"no"** to cancel.
"""

    return message


# ============================================================================
# SUCCESS/ERROR PROMPTS
# ============================================================================

def create_success_prompt(pr_number: str, total_cost: float) -> str:
    """
    Create success message after PR creation with professional styling.

    Args:
        pr_number: Created PR number
        total_cost: Total cost

    Returns:
        Formatted success message
    """
    message = f"""## ✅ Purchase Requisition Created Successfully!

Your purchase requisition has been submitted and is pending approval.

---

### PR Number: **{pr_number}**

**Total Cost:** ${total_cost:.2f}

---

📧 You will receive a confirmation email shortly.  
📊 Track your PR status in the procurement system.

---

Is there anything else I can help you with?
"""

    return message


def create_error_prompt(error_details: str) -> str:
    """
    Create error message.

    Args:
        error_details: Error description

    Returns:
        Formatted error message
    """
    message = "❌ **Error**\n\n"
    message += f"I encountered an issue: {error_details}\n\n"
    message += "Please try again or contact support if the problem persists."

    return message


# ============================================================================
# HELP PROMPTS
# ============================================================================

HELP_PROMPT = """I'm your AI assistant for creating Purchase Requisitions!

**What I can do:**
- Create PRs by understanding your natural language requests
- Search for materials in our catalog
- Validate suppliers
- Detect duplicate PRs
- Provide cost estimates

**How to use me:**

*Simple examples:*
- "I need 10 boxes of steel screws"
- "Order 5 meters of copper pipe"
- "Get 20 units of safety goggles from ABC Hardware"

*I'll help you by:*
1. Understanding what material you need
2. Finding the right item in our catalog
3. Checking for duplicates
4. Showing you the cost
5. Creating the PR after your confirmation

**Tips:**
- You can specify supplier (optional)
- I'll ask for clarification if I'm unsure
- I'll warn you about duplicate PRs
- You must confirm before I create a PR

**Available Commands:**

*PR Management:*
- `/help` - Show this help message
- `/reset` - Start a new conversation
- `/history` or `/my prs` - View your recent PRs
- `/stats` - View your personal PR statistics
- `/summary [grouping]` - View PR summaries (default: by Status, options: supplier, month)
- `/list` or `/prs` or `/all` - View all PRs with filtering and sorting
- `/filter [Status]` - Filter PRs by status (All, Pending, Approved, Rejected, Cancelled)
- `/sort [Field] [ASC/DESC]` - Sort PRs (e.g., `/sort Date DESC` or `/sort Cost ASC`)

*Materials Catalog:*
- `/list-materials` or `/materials` - View all available materials
- `/filter-material [Status]` - Filter materials by status (Active, Discontinued, OutOfStock, All)
- `/sort-material [Field] [ASC/DESC]` - Sort materials by Name, Code, or Price (e.g., `/sort-material Price DESC`)

What would you like to order?"""


def create_help_prompt() -> str:
    """
    Create help/welcome message.

    Returns:
        Help message
    """
    return HELP_PROMPT


# ============================================================================
# QUANTITY CLARIFICATION
# ============================================================================

def create_quantity_clarification_prompt(material_name: str) -> str:
    """
    Ask for quantity when not provided.

    Args:
        material_name: Material that was identified

    Returns:
        Clarification question
    """
    return f"How many units of **{material_name}** would you like to order?"
