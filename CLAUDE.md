# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI-Powered Purchase Requisition (PR) Agent - an intelligent conversational agent that creates Purchase Requisitions through natural language using LangGraph (ReAct pattern), SQL Server, and LLMs (OpenAI GPT-4o, Anthropic Claude 3.5 Sonnet, or Google Gemini).

## Common Commands

### Running the Application

```bash
# Launch Chainlit UI (recommended)
python run_app.py
# OR
chainlit run ui/app.py -w

# Test database connection
python -m src.database.connection
```

### Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_material_repository.py
```

### Database Setup

```bash
# Execute scripts in order:
# 1. database/scripts/00_create_database.sql
# 2. database/scripts/01_create_suppliers_table.sql
# 3. database/scripts/02_create_materials_table.sql
# 4. database/scripts/03_create_purchase_requisitions_table.sql
# 5. database/seed_data/seed_suppliers.sql
# 6. database/seed_data/seed_materials.sql

# OR use master script (SQL Server only)
# sqlcmd -S localhost -U sa -P password -i database/scripts/99_setup_all.sql
```

### Environment Configuration

Copy `.env.template` to `.env` and configure:
- Database connection (DB_SERVER, DB_NAME, DB_USERNAME, DB_PASSWORD)
- LLM provider and API key (OPENAI_API_KEY or ANTHROPIC_API_KEY or GOOGLE_API_KEY)
- LLM_PROVIDER (openai/anthropic/gemini)
- LLM_MODEL (gpt-4o/claude-3-5-sonnet-20241022/gemini-1.5-flash)

### Python Version Requirements

**Critical:** This project requires **Python 3.10 to 3.13**. Python 3.14+ is NOT supported because:
- Python 3.14 is still in alpha/beta (pre-release)
- Key dependencies (anyio, chainlit, starlette) have not been updated for 3.14 compatibility
- Using Python 3.14 causes runtime errors in async/await code and file operations

**Verify your Python version:**
```bash
python --version  # Must show 3.10.x, 3.11.x, 3.12.x, or 3.13.x
```

**If you have Python 3.14, downgrade to 3.13 or 3.12 before installation.**

## Architecture

### LangGraph Workflow

The agent uses a **stateful ReAct pattern** implemented with LangGraph. The workflow is defined in `src/agent/graph.py` and follows these steps:

```
extraction → material_validation → [material_selection if needed] →
supplier_validation → [supplier_selection if needed] →
duplicate_check → [duplicate_override if needed] →
confirmation → [wait for user approval] → execution → END
```

**Key architectural points:**

1. **State Management**: All workflow state is maintained in `AgentState` (src/agent/state.py) - a TypedDict that flows through all nodes
2. **Conditional Edges**: Workflow uses conditional routing based on state (e.g., needs_clarification flag)
3. **Human-in-the-Loop**: Workflow pauses at confirmation step and supplier selection, waiting for user input via `END` edges
4. **Session Management**: `PRAgentOrchestrator` (src/agent/orchestrator.py) manages multi-turn conversations and routes user responses to appropriate nodes

### Core Components

**Agent Layer** (src/agent/):
- `state.py`: Defines AgentState schema and WorkflowStep constants
- `graph.py`: LangGraph workflow definition with nodes and conditional edges
- `orchestrator.py`: Main entry point, manages conversation state and routing
- `nodes/`: Individual workflow nodes (extraction, validation, confirmation, execution)
  - Each node is a function that takes AgentState and returns updated AgentState
  - Nodes use LLM for NLP tasks (extraction, clarification) and repositories for data access

**Repository Layer** (src/repositories/):
- `material_repository.py`: Material search (fuzzy matching), retrieval, cost calculation
- `supplier_repository.py`: Supplier search and validation
- `pr_repository.py`: PR creation, duplicate detection (24-hour window)
- All repositories use SQLAlchemy sessions from `src/database/connection.py`

**LLM Layer** (src/llm/):
- `client.py`: Unified LLM client supporting OpenAI, Anthropic, and Gemini with retry logic
  - Singleton pattern via `get_llm_client()`
  - Handles provider-specific message formatting and JSON mode
- `prompts.py`: Prompt templates for extraction, validation, clarification

**Database Layer** (src/database/):
- `connection.py`: SQLAlchemy connection pooling and session management
- `queries.py`: Raw SQL queries for fuzzy search and complex operations

**UI Layer** (ui/):
- `app.py`: Chainlit chat interface
  - Uses `@cl.on_chat_start` to initialize orchestrator
  - Uses `@cl.on_message` to handle user input and route to orchestrator
  - Implements slash commands for PR management and materials catalog browsing
- `pr_history.py`: Helper functions for fetching and formatting user's PR history
- `pr_list.py`: Helper functions for listing and summarizing all PRs
- `material_list.py`: Helper functions for listing and filtering materials from the catalog

**Available Slash Commands:**
- **PR Management:**
  - `/help` - Show help message with all commands
  - `/reset` - Start a new conversation
  - `/history` or `/my prs` - View recent PRs for current user
  - `/stats` - View personal PR statistics (last 30 days)
  - `/summary [grouping]` - View PR summaries (options: status, supplier, month)
  - `/list` or `/prs` or `/all` - List all PRs with filtering/sorting
  - `/filter [Status]` - Set PR status filter (All, Pending, Approved, Rejected, Cancelled)
  - `/sort [Field] [ASC/DESC]` - Sort PRs (by RequestedAt, PRNumber, TotalEstimatedCost, Status)
- **Materials Catalog:**
  - `/list-materials` or `/materials` - Browse all available materials
  - `/filter-material [Status]` - Filter materials by status (Active, Discontinued, OutOfStock, All)
  - `/sort-material [Field] [ASC/DESC]` - Sort materials (by MaterialName, MaterialCode, UnitPrice)

### Data Model

**Tables:**
- `Materials`: MaterialID, MaterialName, Description, Category, UnitPrice, Status, PreferredSupplierID
- `Suppliers`: SupplierID, Name, ContactName, Email, Phone, Address, Rating, Status
- `PurchaseRequisitions`: PRID, PRNumber, MaterialID, SupplierID, Quantity, UnitPriceSnapshot, TotalEstimatedCost, RequestedBy, CreatedAt, Status

**Key relationships:**
- Material → Supplier (PreferredSupplierID)
- PurchaseRequisition → Material (MaterialID)
- PurchaseRequisition → Supplier (SupplierID)

### Workflow Node Routing

When continuing a conversation (user provides input mid-workflow):

1. **At CONFIRMATION step**: Route to `confirmation_response_node` → if approved, call `execution_node` directly
2. **At MATERIAL_SELECTION step**: Route to `material_selection_node` → continue workflow
3. **At SUPPLIER_SELECTION step**: Route to `supplier_selection_node` → continue workflow
4. **At DUPLICATE_CHECK step**: Route to `duplicate_override_node` → continue workflow

This routing logic is in `orchestrator.py:continue_conversation()` and handles the human-in-the-loop pattern.

## Important Patterns

### Adding New Agent Nodes

1. Create node function in `src/agent/nodes/` that accepts and returns `AgentState`
2. Add node to workflow in `src/agent/graph.py` via `workflow.add_node()`
3. Define edges (direct or conditional) from/to the node
4. Update `WorkflowStep` constants in `src/agent/state.py` if adding new step
5. Update orchestrator routing in `orchestrator.py` if node requires user input

### LLM Integration

- Always use `get_llm_client()` for singleton pattern
- Use `response_format="json"` for structured extraction
- Use low temperature (0.3) for extraction, higher (0.7) for clarification
- Extract JSON with `llm.extract_json(response)` which handles markdown code blocks

### Database Operations

- Always use repository layer, not direct SQL
- Repositories expect SQLAlchemy session from `db_manager.get_session()`
- Use context managers for sessions: `with db_manager.get_session() as session:`
- Fuzzy search is implemented in `MaterialQueries.search_by_name()` using SQL `LIKE`

### State Updates

- Never mutate state directly - always return new state dict
- Use `state.get(key, default)` for safe access
- Set `needs_clarification=True` and `clarification_question` to pause workflow
- Set `current_step` to track workflow progress

## Testing Strategy

- Unit tests for repositories (mocking database)
- Integration tests for nodes (mocking LLM)
- End-to-end tests for full workflow (using test database)
- Mock LLM responses using test fixtures to avoid API costs
