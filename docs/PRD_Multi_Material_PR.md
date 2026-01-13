# Product Requirements Document: Multi-Material Purchase Requisitions

**Feature:** Support Multiple Materials in a Single Purchase Requisition
**Version:** 1.0
**Date:** 2026-01-06
**Status:** Planning

---

## 1. Executive Summary

Currently, the PR Agent only supports creating Purchase Requisitions with a single material per PR. This enhancement will enable users to request multiple materials in a single Purchase Requisition, aligning with real-world procurement processes and improving operational efficiency.

### Business Value
- **Reduced Administrative Overhead:** Users can submit one PR instead of multiple separate PRs
- **Better Organization:** Related materials can be grouped together in a single request
- **Improved Approval Workflow:** Approvers can review related items together
- **Efficiency:** Faster requisition process for users ordering multiple items

---

## 2. Current State

### Current System Capabilities
- ✅ Create PR with single material
- ✅ Natural language extraction of material name and quantity
- ✅ Material validation and disambiguation
- ✅ Supplier selection
- ✅ Duplicate detection (24-hour window)
- ✅ Human-in-the-loop confirmation

### Current Limitations
- ❌ Cannot order multiple materials in one PR
- ❌ Users must create separate PRs for each material
- ❌ No batch ordering capability
- ❌ No line-item level tracking

### Current Database Schema
```
PurchaseRequisitions (1:1 with Materials)
├── PRID
├── PRNumber
├── MaterialID (Single material only)
├── Quantity
├── UnitPriceAtTime
├── TotalEstimatedCost
└── RequestedSupplierID
```

---

## 3. Proposed Solution

### 3.1 New Database Schema

Implement a **header-detail** pattern with two tables:

**PurchaseRequisitions (Header)**
```sql
PurchaseRequisitions
├── PRID (Primary Key)
├── PRNumber (e.g., "PR-00001")
├── RequestedBy
├── Status (Pending, Approved, Rejected, Cancelled)
├── TotalEstimatedCost (Sum of all line items)
├── RequestedAt
├── ApprovedBy
├── ApprovedAt
└── Notes
```

**PRLineItems (Detail)**
```sql
PRLineItems
├── LineItemID (Primary Key)
├── PRID (FK to PurchaseRequisitions)
├── LineNumber (1, 2, 3, ...)
├── MaterialID (FK to Materials)
├── Quantity
├── UnitPriceAtTime (Snapshot at creation)
├── RequestedSupplierID (FK to Suppliers)
├── LineTotal (Calculated: Quantity × UnitPriceAtTime)
└── Notes (Line-specific notes)
```

### 3.2 Key Relationships
- One PR can have **multiple line items**
- Each line item references **one material**
- Each line item can have a **different supplier** (flexibility)
- Total PR cost = Sum of all line item totals

---

## 4. User Experience

### 4.1 Conversational Patterns

**Pattern 1: Sequential Addition**
```
User: I need 10 boxes of steel screws
Agent: ✅ Found "Stainless Steel Screw M8x20mm". Add this to your PR? (Yes/No/Change)
User: Yes
Agent: ✅ Added to line 1. Would you like to add more materials? (Yes/No)
User: Yes, I also need 5 meters of copper pipe
Agent: ✅ Found "Copper Pipe - 2 inch". Add this to line 2? (Yes/No/Change)
User: Yes
Agent: ✅ Added to line 2. Anything else? (Yes/No)
User: No
Agent: [Shows PR summary with all line items in a table]
```

**Pattern 2: Batch Request**
```
User: I need 10 boxes of screws, 5 meters of copper pipe, and 20 safety goggles
Agent: I found these materials:
       1. Stainless Steel Screw M8x20mm - 10 boxes
       2. Copper Pipe 2 inch - 5 meters
       3. Safety Goggles Standard - 20 pieces

       Is this correct? (Yes/No/Modify)
User: Yes
Agent: [Shows PR summary with all line items]
```

**Pattern 3: Add to Existing**
```
User: Add 15 kg of adhesive to my current PR
Agent: ✅ Added "Construction Adhesive" as line 3
       Your PR now has 3 items. Review? (Yes/No)
```

### 4.2 PR Confirmation Display

Show line items in a table format:
```markdown
## 📋 Purchase Requisition Summary

| Line | Material | Code | Qty | UoM | Unit Price | Supplier | Line Total |
|------|----------|------|-----|-----|------------|----------|------------|
| 1 | Stainless Steel Screw | MAT-001 | 10 | box | $2.50 | ABC Hardware | $25.00 |
| 2 | Copper Pipe 2" | MAT-015 | 5 | meter | $15.00 | XYZ Plumbing | $75.00 |
| 3 | Safety Goggles | MAT-203 | 20 | piece | $3.50 | Safety Corp | $70.00 |

**Total Estimated Cost:** $170.00

Would you like to create this Purchase Requisition? (Yes/No)
```

### 4.3 Commands

New slash commands:
- `/add-item` - Add another material to current PR draft
- `/remove-item [line]` - Remove a line item from current PR draft
- `/review` - Review current PR draft before submission
- `/clear-draft` - Clear current PR draft and start over

---

## 5. Functional Requirements

### 5.1 Core Requirements

| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| FR-1 | Support multiple materials in a single PR | Must Have | Planning |
| FR-2 | Extract multiple materials from single user message | Must Have | Planning |
| FR-3 | Allow sequential addition of materials | Must Have | Planning |
| FR-4 | Display line items in table format | Must Have | Planning |
| FR-5 | Calculate total cost across all line items | Must Have | Planning |
| FR-6 | Support different suppliers per line item | Should Have | Planning |
| FR-7 | Allow editing/removing line items before submission | Should Have | Planning |
| FR-8 | Maintain line item order | Must Have | Planning |

### 5.2 Validation Requirements

| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| VR-1 | Validate each material exists and is active | Must Have | Planning |
| VR-2 | Validate quantities for each line item | Must Have | Planning |
| VR-3 | Check for duplicate line items in same PR | Should Have | Planning |
| VR-4 | Duplicate PR check across all line items | Should Have | Planning |

### 5.3 LLM/NLP Requirements

| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| NLP-1 | Extract multiple materials from comma-separated list | Must Have | Planning |
| NLP-2 | Handle "and" conjunction between materials | Must Have | Planning |
| NLP-3 | Associate quantities with correct materials | Must Have | Planning |
| NLP-4 | Disambiguate materials individually | Must Have | Planning |

---

## 6. Non-Functional Requirements

### 6.1 Performance
- PR creation with 10 line items should complete within 10 seconds
- Database queries should remain efficient with indexes on PRID

### 6.2 Usability
- Users should understand they're building a multi-line PR
- Clear feedback on which line item is being processed
- Easy to review all items before submission

### 6.3 Data Integrity
- Transactions: PR header and all line items created atomically
- Foreign key constraints maintained
- No orphan line items if PR creation fails

### 6.4 Backward Compatibility
- Existing single-material PRs should migrate cleanly
- Old PR records remain queryable
- API endpoints maintain compatibility

---

## 7. Technical Design Overview

### 7.1 Database Changes

**Migration Strategy:**
1. Create new `PRLineItems` table
2. Migrate existing `PurchaseRequisitions` data to header-detail model
3. Create one line item per existing PR
4. Archive old table structure
5. Update foreign key constraints

**New Indexes:**
```sql
-- Performance indexes
CREATE INDEX IX_PRLineItems_PRID ON PRLineItems(PRID);
CREATE INDEX IX_PRLineItems_MaterialID ON PRLineItems(MaterialID);
CREATE INDEX IX_PR_RequestedBy ON PurchaseRequisitions(RequestedBy);
```

### 7.2 Agent State Changes

Update `AgentState` to track multiple materials:

```python
class AgentState(TypedDict):
    user_input: str
    requested_by: str

    # NEW: Support multiple line items
    line_items: List[LineItemState]  # NEW
    current_line_number: int         # NEW

    # Keep for backward compatibility
    extracted_material_name: Optional[str]
    extracted_quantity: Optional[float]

    material_candidates: List[Dict]
    selected_material_id: Optional[int]
    selected_supplier_id: Optional[int]

    needs_clarification: bool
    clarification_question: str
    current_step: Optional[str]

    # NEW: Multi-item flags
    add_more_items: bool             # NEW
    awaiting_more_items: bool        # NEW
```

```python
class LineItemState(TypedDict):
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
    status: str  # 'draft', 'confirmed', 'failed'
```

### 7.3 LangGraph Workflow Changes

**New/Modified Nodes:**
- `extraction_node` - Extract multiple materials if present
- `multi_material_router_node` - NEW: Route to single vs multi-material flow
- `line_item_builder_node` - NEW: Build line items one by one
- `add_more_prompt_node` - NEW: Ask if user wants to add more items
- `line_items_summary_node` - NEW: Display all line items in table
- `batch_validation_node` - NEW: Validate all line items
- `confirmation_node` - Modified: Show multi-line summary
- `execution_node` - Modified: Create PR with multiple line items

**Updated Workflow:**
```
extraction → multi_material_router → [FORK]
                                     ├─→ single_material_flow (existing)
                                     └─→ multi_material_flow (new)
                                         ├─→ line_item_builder (loop)
                                         ├─→ add_more_prompt
                                         ├─→ batch_validation
                                         ├─→ line_items_summary
                                         ├─→ confirmation
                                         └─→ execution
```

### 7.4 Repository Changes

**New Repository: `PRLineItemRepository`**
```python
class PRLineItemRepository:
    def create_line_items(self, pr_id: int, line_items: List[LineItemData]) -> List[Dict]
    def get_line_items_by_pr(self, pr_id: int) -> List[Dict]
    def delete_line_item(self, line_item_id: int) -> bool
    def update_line_item(self, line_item_id: int, updates: Dict) -> Dict
```

**Updated: `PRRepository`**
```python
class PRRepository:
    def create_pr_with_line_items(
        self,
        requested_by: str,
        line_items: List[LineItemData]
    ) -> Dict  # Returns PR header with embedded line items
```

---

## 8. Implementation Phases

### Phase 1: Database Schema (Week 1)
- Create `PRLineItems` table
- Write migration script for existing data
- Create indexes
- Update database documentation

### Phase 2: Repository Layer (Week 1-2)
- Create `PRLineItemRepository`
- Update `PRRepository.create_pr_with_line_items()`
- Write unit tests for repositories
- Test transactions and rollbacks

### Phase 3: Agent State & Extraction (Week 2)
- Update `AgentState` with `line_items` field
- Modify extraction prompt to handle multiple materials
- Update extraction node to parse multiple materials
- Write tests for multi-material extraction

### Phase 4: LangGraph Workflow (Week 3)
- Create new nodes (multi_material_router, line_item_builder, etc.)
- Update existing nodes (confirmation, execution)
- Wire new workflow paths
- Test single-material backward compatibility

### Phase 5: UI & Formatting (Week 3-4)
- Update confirmation prompt to show table
- Create line item summary formatters
- Add slash commands (/add-item, /remove-item, /review)
- Update help documentation

### Phase 6: Testing & Refinement (Week 4)
- End-to-end testing
- Edge case handling (empty list, invalid materials)
- Performance testing with 10+ line items
- User acceptance testing

---

## 9. Success Metrics

### Quantitative Metrics
- **Adoption Rate:** 50% of users create multi-material PRs within 1 month
- **Efficiency Gain:** Average time to create PRs for multiple items reduced by 60%
- **PR Volume:** Total number of PRs decreases by 30% (consolidation)
- **Error Rate:** < 5% of multi-material PRs fail validation

### Qualitative Metrics
- Users find multi-material PR creation intuitive
- Feedback indicates improved workflow efficiency
- No increase in support tickets related to PR creation

---

## 10. Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Complex user input causes extraction failures | High | Medium | Implement robust multi-material parsing with fallback to sequential mode |
| Performance degradation with many line items | Medium | Low | Add pagination, limit line items per PR to 20 |
| Data migration issues | High | Low | Thoroughly test migration script, maintain backups, allow rollback |
| Backward compatibility breaks existing PRs | High | Low | Maintain old PR query paths, comprehensive regression testing |
| Users confused by new workflow | Medium | Medium | Clear UI guidance, progressive disclosure, help documentation |

---

## 11. Future Enhancements (Out of Scope)

- Copy/duplicate existing PRs
- PR templates for common material sets
- Bulk import from CSV/Excel
- Material substitution suggestions
- Line-item level approval workflow
- Shopping cart metaphor in UI

---

## 12. Acceptance Criteria

### Must Have for Launch
- ✅ User can create PR with 2-10 materials in one conversation
- ✅ Each line item shows material, quantity, price, supplier
- ✅ Total cost calculated correctly across all line items
- ✅ PR created successfully with all line items in database
- ✅ Existing single-material PRs continue to work
- ✅ Help documentation updated

### Nice to Have
- ✅ User can add/remove line items before submission
- ✅ Duplicate detection across all line items
- ✅ Support for different suppliers per line item

---

## 13. Open Questions

1. **Q:** What's the maximum number of line items per PR?
   **A:** Set limit to 20 line items per PR to maintain performance and usability

2. **Q:** Should we support editing line items after PR creation?
   **A:** Out of scope for v1. PRs are immutable after creation (standard procurement practice)

3. **Q:** How to handle partial failures (some materials validated, others fail)?
   **A:** Allow user to proceed with valid materials or cancel entire PR

4. **Q:** Should line items have individual status tracking?
   **A:** Out of scope for v1. Entire PR has single status

---

## 14. Approval & Sign-off

| Role | Name | Date | Signature |
|------|------|------|-----------|
| Product Owner | | | |
| Technical Lead | | | |
| QA Lead | | | |

---

**Document Version History:**
- v1.0 (2026-01-06): Initial PRD for multi-material PR support
