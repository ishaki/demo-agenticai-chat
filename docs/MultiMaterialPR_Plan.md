# Implementation Plan: Multi-Material Purchase Requisitions

**Version:** 1.0
**Date:** 2026-01-06
**Status:** Planning (Not Yet Executed)

---

## Overview
Transform the PR Agent to support multiple materials in a single Purchase Requisition. Users can order 2-5 materials either in batch ("I need screws, pipes, and goggles") or sequentially (adding materials one-by-one).

## User Requirements (Confirmed)
- ✅ Each line item can have different suppliers (flexibility)
- ✅ Support both batch and sequential input modes
- ✅ Maximum 5 line items per PR
- ✅ Migrate existing PRs to new header-detail schema

---

## Phase 1: Database Schema Changes

### 1.1 Create New Tables

**File:** `database/scripts/06_create_pr_line_items_table.sql` (NEW)

Create `PRLineItems` table with header-detail pattern:

```sql
-- PurchaseRequisitions (Header) - modified structure
CREATE TABLE dbo.PurchaseRequisitions_New (
    PRID INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    RequestedBy NVARCHAR(100) NOT NULL,
    Status NVARCHAR(20) NOT NULL DEFAULT 'Pending',
    TotalEstimatedCost DECIMAL(18,2) NOT NULL DEFAULT 0,
    RequestedAt DATETIME2 NOT NULL DEFAULT GETDATE(),
    ApprovedBy NVARCHAR(100) NULL,
    ApprovedAt DATETIME2 NULL,
    Notes NVARCHAR(MAX) NULL,
    CreatedAt DATETIME2 NOT NULL DEFAULT GETDATE(),
    UpdatedAt DATETIME2 NOT NULL DEFAULT GETDATE()
);

-- Add computed PRNumber column
ALTER TABLE PurchaseRequisitions_New
ADD PRNumber AS ('PR-' + RIGHT('00000' + CAST(PRID AS VARCHAR(5)), 5)) PERSISTED;

-- PRLineItems (Detail)
CREATE TABLE dbo.PRLineItems (
    LineItemID INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
    PRID INT NOT NULL,
    LineNumber INT NOT NULL,  -- 1, 2, 3, ...
    MaterialID INT NOT NULL,
    Quantity DECIMAL(18,2) NOT NULL,
    UnitPriceAtTime DECIMAL(18,2) NOT NULL,
    RequestedSupplierID INT NULL,
    LineTotal AS (Quantity * UnitPriceAtTime) PERSISTED,
    Notes NVARCHAR(500) NULL,
    CreatedAt DATETIME2 NOT NULL DEFAULT GETDATE(),

    CONSTRAINT FK_LineItem_PR FOREIGN KEY (PRID) REFERENCES PurchaseRequisitions_New(PRID) ON DELETE CASCADE,
    CONSTRAINT FK_LineItem_Material FOREIGN KEY (MaterialID) REFERENCES Materials(MaterialID),
    CONSTRAINT FK_LineItem_Supplier FOREIGN KEY (RequestedSupplierID) REFERENCES Suppliers(SupplierID) ON DELETE SET NULL,
    CONSTRAINT CHK_LineItem_Quantity CHECK (Quantity > 0),
    CONSTRAINT CHK_LineItem_UnitPrice CHECK (UnitPriceAtTime >= 0),
    CONSTRAINT UQ_LineItem_PRLine UNIQUE (PRID, LineNumber)
);

-- Indexes
CREATE INDEX IX_LineItems_PRID ON PRLineItems(PRID);
CREATE INDEX IX_LineItems_MaterialID ON PRLineItems(MaterialID);
```

### 1.2 Data Migration Script

**File:** `database/scripts/07_migrate_prs_to_line_items.sql` (NEW)

Migrate existing PRs from old table to new header-detail structure:

```sql
-- Step 1: Migrate PR headers
INSERT INTO PurchaseRequisitions_New (RequestedBy, Status, RequestedAt, ApprovedBy, ApprovedAt)
SELECT RequestedBy, Status, RequestedAt, ApprovedBy, ApprovedAt
FROM PurchaseRequisitions;

-- Step 2: Create one line item per existing PR
INSERT INTO PRLineItems (PRID, LineNumber, MaterialID, Quantity, UnitPriceAtTime, RequestedSupplierID)
SELECT
    new_pr.PRID,
    1 as LineNumber,  -- All existing PRs become single-line items
    old_pr.MaterialID,
    old_pr.Quantity,
    old_pr.UnitPriceAtTime,
    old_pr.RequestedSupplierID
FROM PurchaseRequisitions old_pr
INNER JOIN PurchaseRequisitions_New new_pr
    ON old_pr.RequestedBy = new_pr.RequestedBy
    AND old_pr.RequestedAt = new_pr.RequestedAt;

-- Step 3: Update TotalEstimatedCost in headers
UPDATE pr
SET TotalEstimatedCost = (SELECT SUM(LineTotal) FROM PRLineItems WHERE PRID = pr.PRID)
FROM PurchaseRequisitions_New pr;

-- Step 4: Rename tables
EXEC sp_rename 'PurchaseRequisitions', 'PurchaseRequisitions_Old';
EXEC sp_rename 'PurchaseRequisitions_New', 'PurchaseRequisitions';
```

**Critical Files:**
- `database/scripts/06_create_pr_line_items_table.sql` (NEW)
- `database/scripts/07_migrate_prs_to_line_items.sql` (NEW)

---

## Phase 2: Repository Layer Updates

### 2.1 Create PRLineItemRepository

**File:** `src/repositories/pr_line_item_repository.py` (NEW)

```python
class PRLineItemRepository:
    def create_line_items(
        self,
        pr_id: int,
        line_items: List[LineItemData]
    ) -> List[Dict[str, Any]]:
        """Create multiple line items for a PR."""

    def get_line_items_by_pr(self, pr_id: int) -> List[Dict[str, Any]]:
        """Get all line items for a specific PR."""

    def delete_line_item(self, line_item_id: int) -> bool:
        """Delete a line item (for draft editing)."""
```

### 2.2 Update PRRepository

**File:** `src/repositories/pr_repository.py` (MODIFY)

```python
class PRRepository:
    def create_pr_with_line_items(
        self,
        requested_by: str,
        line_items: List[LineItemData]  # NEW parameter
    ) -> Dict[str, Any]:
        """Create PR header and multiple line items in a transaction."""
        # 1. INSERT PR header
        # 2. INSERT all line items
        # 3. UPDATE TotalEstimatedCost = SUM(line totals)
        # 4. Return PR with embedded line items
```

### 2.3 Update Database Queries

**File:** `src/database/queries.py` (MODIFY - PRQueries class)

Add new queries:
- `create_pr_header()` - Create PR without line items
- `create_line_items_batch()` - Batch insert line items
- `get_pr_with_line_items()` - JOIN query to fetch PR + all line items
- `check_duplicates_multi_material()` - Check duplicates across multiple materials

**Critical Files:**
- `src/repositories/pr_line_item_repository.py` (NEW)
- `src/repositories/pr_repository.py` (MODIFY)
- `src/database/queries.py` (MODIFY)

---

## Phase 3: Agent State Updates

### 3.1 Extend AgentState

**File:** `src/agent/state.py` (MODIFY)

Add new fields to AgentState TypedDict:

```python
class LineItemState(TypedDict):
    """State for a single line item."""
    line_number: int
    material_id: int
    material_name: str
    material_code: str
    quantity: float
    unit_of_measure: str
    unit_price: float
    supplier_id: int
    supplier_name: str
    line_total: float

class AgentState(TypedDict, total=False):
    # ... existing fields ...

    # NEW: Multi-material support
    line_items: List[LineItemState]  # List of confirmed line items
    current_line_number: int         # Which line we're building (1-5)
    max_line_items: int              # Limit (default: 5)
    awaiting_more_items: bool        # Ask "Add more materials?"
    batch_materials: List[Dict]      # Batch extracted materials (pending validation)
```

**Critical File:**
- `src/agent/state.py` (MODIFY)

---

## Phase 4: LLM Extraction Updates

### 4.1 Update Extraction Prompt

**File:** `src/llm/prompts.py` (MODIFY - EXTRACTION_SYSTEM_PROMPT)

Update prompt to extract **multiple materials**:

```python
EXTRACTION_SYSTEM_PROMPT = """...
Extract information from user requests about materials they want to order.

IMPORTANT: Users can request MULTIPLE materials in one message.

Respond with a JSON object containing an array of materials:
{
    "materials": [
        {
            "material_name": "extracted name",
            "quantity": numeric_value,
            "unit": "extracted unit or null",
            "supplier_name": "extracted supplier or null"
        },
        ...
    ]
}

Examples:
- "I need 10 screws and 5 pipes" →
  {
    "materials": [
      {"material_name": "screws", "quantity": 10, "unit": null, "supplier_name": null},
      {"material_name": "pipes", "quantity": 5, "unit": null, "supplier_name": null}
    ]
  }

- "Get 20 boxes of nails" →
  {
    "materials": [
      {"material_name": "nails", "quantity": 20, "unit": "boxes", "supplier_name": null}
    ]
  }
"""
```

### 4.2 Update Extraction Node

**File:** `src/agent/nodes/extraction.py` (MODIFY)

```python
def extraction_node(state: AgentState) -> AgentState:
    # ... call LLM ...
    extracted = llm.extract_json(response)

    # Handle both old format (single) and new format (multiple)
    materials = extracted.get("materials", [])

    if not materials:
        # Backward compatibility: try old single-material format
        if extracted.get("material_name"):
            materials = [{
                "material_name": extracted.get("material_name"),
                "quantity": extracted.get("quantity"),
                "unit": extracted.get("unit"),
                "supplier_name": extracted.get("supplier_name")
            }]

    return {
        **state,
        "batch_materials": materials,  # Store for processing
        "current_line_number": 1,
        "current_step": WorkflowStep.MATERIAL_VALIDATION
    }
```

**Critical Files:**
- `src/llm/prompts.py` (MODIFY)
- `src/agent/nodes/extraction.py` (MODIFY)

---

## Phase 5: New Workflow Nodes

### 5.1 Create Multi-Material Router Node

**File:** `src/agent/nodes/multi_material_router.py` (NEW)

```python
def multi_material_router_node(state: AgentState) -> AgentState:
    """Route to single or multi-material flow based on batch_materials."""
    batch_materials = state.get("batch_materials", [])

    if len(batch_materials) == 0:
        # No materials - error
        return {**state, "current_step": WorkflowStep.ERROR}
    elif len(batch_materials) == 1:
        # Single material - use existing flow
        return {**state, "current_step": WorkflowStep.MATERIAL_VALIDATION}
    else:
        # Multiple materials - new multi-material flow
        return {**state, "current_step": WorkflowStep.BATCH_PROCESSING}
```

### 5.2 Create Line Item Builder Node

**File:** `src/agent/nodes/line_item_builder.py` (NEW)

```python
def line_item_builder_node(state: AgentState) -> AgentState:
    """Build line items one by one from batch_materials."""
    batch_materials = state.get("batch_materials", [])
    current_line = state.get("current_line_number", 1)
    line_items = state.get("line_items", [])

    if current_line > len(batch_materials):
        # All materials processed
        return {**state, "current_step": WorkflowStep.BATCH_CONFIRMATION}

    # Process current material
    current_material = batch_materials[current_line - 1]

    # Validate material (search, disambiguate if needed)
    # Validate supplier
    # Build LineItemState
    # Add to line_items

    return {
        **state,
        "line_items": line_items + [new_line_item],
        "current_line_number": current_line + 1
    }
```

### 5.3 Create Add More Items Node

**File:** `src/agent/nodes/add_more_items.py` (NEW)

```python
def add_more_items_prompt_node(state: AgentState) -> AgentState:
    """Ask user if they want to add more materials."""
    line_items = state.get("line_items", [])
    max_items = state.get("max_line_items", 5)

    if len(line_items) >= max_items:
        # Max limit reached
        return {**state, "current_step": WorkflowStep.BATCH_CONFIRMATION}

    question = f"""✅ Added {len(line_items)} material(s) to your PR.

Would you like to add more materials? (max {max_items} total)

Reply:
- **Yes** - Add another material
- **No** - Proceed to review"""

    return {
        **state,
        "needs_clarification": True,
        "clarification_question": question,
        "awaiting_more_items": True,
        "current_step": WorkflowStep.AWAITING_MORE_ITEMS
    }
```

**Critical Files (NEW):**
- `src/agent/nodes/multi_material_router.py`
- `src/agent/nodes/line_item_builder.py`
- `src/agent/nodes/add_more_items.py`

---

## Phase 6: Update Confirmation Display

### 6.1 Update Confirmation Prompt

**File:** `src/llm/prompts.py` (MODIFY)

Create new `create_multi_line_confirmation_prompt()`:

```python
def create_multi_line_confirmation_prompt(
    line_items: List[LineItemState],
    total_cost: float
) -> str:
    """Display PR summary with multiple line items in table format."""

    message = """## 📋 Purchase Requisition Summary

| Line | Material | Code | Qty | UoM | Unit Price | Supplier | Line Total |
|------|----------|------|-----|-----|------------|----------|------------|
"""

    for item in line_items:
        message += f"| {item['line_number']} | {item['material_name']} | `{item['material_code']}` | "
        message += f"{item['quantity']} | {item['unit_of_measure']} | "
        message += f"${item['unit_price']:.2f} | {item['supplier_name']} | "
        message += f"**${item['line_total']:.2f}** |\n"

    message += f"""

**Total Estimated Cost:** **${total_cost:.2f}**
**Total Items:** {len(line_items)}

---

Would you like me to create this Purchase Requisition? (Yes/No)
"""

    return message
```

### 6.2 Update Confirmation Node

**File:** `src/agent/nodes/confirmation.py` (MODIFY)

```python
def confirmation_node(state: AgentState) -> AgentState:
    line_items = state.get("line_items", [])

    if len(line_items) == 0:
        # Error - no items
        return {**state, "current_step": WorkflowStep.ERROR}
    elif len(line_items) == 1:
        # Single item - use existing confirmation
        return create_single_item_confirmation(state)
    else:
        # Multi-item - use table format
        total_cost = sum(item["line_total"] for item in line_items)
        summary = create_multi_line_confirmation_prompt(line_items, total_cost)

        return {
            **state,
            "confirmation_summary": summary,
            "current_step": WorkflowStep.CONFIRMATION,
            "needs_clarification": True,
            "clarification_question": summary
        }
```

**Critical Files:**
- `src/llm/prompts.py` (MODIFY)
- `src/agent/nodes/confirmation.py` (MODIFY)

---

## Phase 7: Update Execution Logic

### 7.1 Update Execution Node

**File:** `src/agent/nodes/execution.py` (MODIFY)

```python
def execution_node(state: AgentState) -> AgentState:
    line_items = state.get("line_items", [])
    requested_by = state.get("requested_by")

    if not line_items or not requested_by:
        return {**state, "current_step": WorkflowStep.ERROR}

    # Verify user confirmed
    if not state.get("user_confirmed"):
        return {**state, "current_step": WorkflowStep.ERROR}

    try:
        with db_manager.session_scope() as session:
            pr_repo = create_pr_repository(session)

            # Create PR with all line items in transaction
            pr_record = pr_repo.create_pr_with_line_items(
                requested_by=requested_by,
                line_items=line_items
            )

        success_msg = create_success_prompt(
            pr_record['PRNumber'],
            pr_record['TotalEstimatedCost']
        )

        return {
            **state,
            "created_pr_number": pr_record['PRNumber'],
            "created_pr_details": pr_record,
            "current_step": WorkflowStep.COMPLETE,
            "clarification_question": success_msg
        }
    except Exception as e:
        # Handle error
        pass
```

**Critical File:**
- `src/agent/nodes/execution.py` (MODIFY)

---

## Phase 8: Update LangGraph Workflow

### 8.1 Update Workflow Graph

**File:** `src/agent/graph.py` (MODIFY)

Add new workflow path for multi-material:

```
extraction
    ↓
multi_material_router
    ├─→ [single material] → material_validation (existing flow)
    └─→ [multiple materials] → batch_material_processor
            ↓
        line_item_builder (loop through batch_materials)
            ↓
        add_more_items_prompt?
            ├─→ [yes] → extraction (for next item)
            └─→ [no] → batch_confirmation
                    ↓
                confirmation (table format)
                    ↓
                execution (create PR + line items)
                    ↓
                END
```

Add new nodes:
- `multi_material_router`
- `line_item_builder`
- `add_more_items_prompt`
- `batch_confirmation`

Add new WorkflowStep constants:
- `BATCH_PROCESSING`
- `AWAITING_MORE_ITEMS`
- `BATCH_CONFIRMATION`

**Critical Files:**
- `src/agent/graph.py` (MODIFY)
- `src/agent/state.py` (MODIFY - add WorkflowStep constants)

---

## Phase 9: Update UI Commands

### 9.1 Add Slash Commands

**File:** `ui/app.py` (MODIFY)

Add new commands:
- `/add-item` - Add another material to current PR draft
- `/remove-item [line]` - Remove a line item from draft
- `/review-draft` - Show current PR draft with all line items
- `/clear-draft` - Clear draft and start over

### 9.2 Update Help Documentation

**File:** `src/llm/prompts.py` (MODIFY - HELP_PROMPT)

Add multi-material commands to help text.

**Critical File:**
- `ui/app.py` (MODIFY)
- `src/llm/prompts.py` (MODIFY)

---

## Phase 10: Testing & Validation

### 10.1 Unit Tests

Create/update tests:
- `tests/test_pr_line_item_repository.py` (NEW)
- `tests/test_multi_material_extraction.py` (NEW)
- `tests/test_line_item_builder.py` (NEW)

### 10.2 Integration Tests

Test scenarios:
1. Single material PR (backward compatibility)
2. Batch input: "I need screws, pipes, and goggles"
3. Sequential input: Add materials one-by-one
4. Max limit: Try adding 6th item (should reject)
5. Different suppliers per line item
6. Error handling: Invalid material in batch

### 10.3 Migration Testing

Test data migration:
1. Backup production data
2. Run migration script
3. Verify all PRs migrated correctly
4. Verify old queries still work

---

## Execution Order

**Phase 1:** Database Schema (Most Critical)
1. Create `database/scripts/06_create_pr_line_items_table.sql`
2. Create `database/scripts/07_migrate_prs_to_line_items.sql`
3. Test migration on dev database

**Phase 2:** Repository Layer
4. Create `src/repositories/pr_line_item_repository.py`
5. Update `src/repositories/pr_repository.py`
6. Update `src/database/queries.py`

**Phase 3:** State & Extraction
7. Update `src/agent/state.py` (add LineItemState, new fields)
8. Update `src/llm/prompts.py` (multi-material extraction prompt)
9. Update `src/agent/nodes/extraction.py` (parse multiple materials)

**Phase 4:** New Workflow Nodes
10. Create `src/agent/nodes/multi_material_router.py`
11. Create `src/agent/nodes/line_item_builder.py`
12. Create `src/agent/nodes/add_more_items.py`

**Phase 5:** Confirmation & Execution
13. Update `src/llm/prompts.py` (table confirmation)
14. Update `src/agent/nodes/confirmation.py`
15. Update `src/agent/nodes/execution.py`

**Phase 6:** Workflow Graph
16. Update `src/agent/graph.py` (new nodes, edges, conditional routing)

**Phase 7:** UI & Commands
17. Update `ui/app.py` (slash commands)
18. Update help documentation

**Phase 8:** Testing
19. Write unit tests
20. Write integration tests
21. Test migration

---

## Risk Mitigation

**Risk: Data loss during migration**
- Mitigation: Test migration on dev/staging first
- Always backup production before migration
- Keep old table as `PurchaseRequisitions_Old` for rollback

**Risk: Breaking existing workflows**
- Mitigation: Maintain backward compatibility
- Single-material PRs use same flow with `line_items` containing 1 item
- Test existing PR creation thoroughly

**Risk: Complex state management**
- Mitigation: Start with batch mode only, add sequential later
- Limit to 5 line items to keep state manageable
- Use clear state transitions

**Risk: LLM extraction failures**
- Mitigation: Fallback to sequential mode if batch fails
- Validate each material individually
- Allow user to correct misunderstood materials

---

## Success Criteria

✅ User can create PR with 2-5 materials in one conversation
✅ Batch mode: "I need screws, pipes, goggles" → creates 3-line PR
✅ Sequential mode: Add materials one-by-one with "Add more?" prompt
✅ Each line item can have different supplier
✅ Confirmation shows table with all line items
✅ Total cost calculated across all line items
✅ PR created successfully in database (header + line items)
✅ Existing single-material PRs still work
✅ Migration script successfully migrates old PRs

---

## Files Changed Summary

### NEW Files (9):
1. `database/scripts/06_create_pr_line_items_table.sql`
2. `database/scripts/07_migrate_prs_to_line_items.sql`
3. `src/repositories/pr_line_item_repository.py`
4. `src/agent/nodes/multi_material_router.py`
5. `src/agent/nodes/line_item_builder.py`
6. `src/agent/nodes/add_more_items.py`
7. `tests/test_pr_line_item_repository.py`
8. `tests/test_multi_material_extraction.py`
9. `tests/test_line_item_builder.py`

### MODIFIED Files (10):
10. `src/agent/state.py` (add LineItemState, new fields)
11. `src/agent/graph.py` (new workflow nodes/edges)
12. `src/agent/nodes/extraction.py` (handle multiple materials)
13. `src/agent/nodes/confirmation.py` (table display)
14. `src/agent/nodes/execution.py` (create multi-line PR)
15. `src/llm/prompts.py` (extraction + confirmation prompts)
16. `src/repositories/pr_repository.py` (create_pr_with_line_items)
17. `src/database/queries.py` (new queries for line items)
18. `ui/app.py` (slash commands)
19. `docs/PRD_Multi_Material_PR.md` (already created)

---

**Total Estimated Effort:** 2-3 weeks for complete implementation and testing
**Complexity:** High - involves database schema change, state management, workflow updates
**Priority:** High - significant feature enhancement with business value

---

## Next Steps

1. **Review this plan** and provide feedback
2. **Execute Phase 1** (Database schema) when ready
3. **Test migration** on dev environment
4. **Proceed with implementation** phase by phase
5. **Conduct thorough testing** before production deployment
