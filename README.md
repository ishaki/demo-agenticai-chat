# AI-Powered Purchase Requisition (PR) Agent

An intelligent conversational agent that assists users in creating Purchase Requisitions through natural language interaction, with built-in validation, duplicate prevention, and ambiguity resolution.

## Features

- **Natural Language Processing:** Create PRs using conversational language
- **Smart Validation:** Fuzzy matching against Materials and Suppliers master data
- **Duplicate Prevention:** Automatically detects duplicate PRs within 24 hours
- **Ambiguity Resolution:** Stop-and-ask logic for unclear material or supplier names
- **Snapshot Pricing:** Captures unit price at the moment of PR creation
- **Human-in-the-Loop:** Requires explicit confirmation before creating PRs

## Architecture

- **Agent Framework:** LangGraph (ReAct pattern with state management)
- **Database:** SQL Server (On-prem or Azure SQL)
- **LLM:** GPT-4o or Claude 3.5 Sonnet
- **UI:** Chainlit (chat-based interface)
- **Language:** Python 3.10+

## Prerequisites

- **Python 3.10 to 3.13** (3.14+ not yet supported by dependencies)
- SQL Server 2019+ (or Azure SQL Database)
- ODBC Driver 17 for SQL Server
- OpenAI API key OR Anthropic API key

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Dyson_AgenticDemo
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
# Copy template
cp .env.template .env

# Edit .env with your credentials
# - Set database connection details
# - Add your OpenAI or Anthropic API key
# - Configure LLM provider and model
```

### 5. Set Up Database

#### Option A: Run SQL Scripts Manually

```bash
# Execute scripts in order:
# 1. database/scripts/01_create_suppliers_table.sql
# 2. database/scripts/02_create_materials_table.sql
# 3. database/scripts/03_create_purchase_requisitions_table.sql
# 4. database/scripts/04_create_indexes.sql
# 5. database/scripts/05_create_computed_columns.sql

# Load seed data:
# database/seed_data/seed_suppliers.sql
# database/seed_data/seed_materials.sql
```

#### Option B: Use Setup Script (Coming Soon)

```bash
python scripts/setup_database.py
```

### 6. Test Database Connection

```bash
python -m src.database.connection
```

## Usage

### Running the Chat Interface

```bash
# Using Chainlit (recommended)
chainlit run ui/app.py

# Using Streamlit (alternative)
# streamlit run ui/app_streamlit.py
```

### Example Conversations

**Simple PR Creation:**
```
User: I need 10 boxes of stainless steel screws
Agent: I found "Stainless Steel Screw - M8x20mm" in our catalog. Is this correct?
User: Yes
Agent: Perfect! Here's the summary:
       - Material: Stainless Steel Screw - M8x20mm
       - Quantity: 10 boxes
       - Supplier: ABC Hardware Co.
       - Estimated Cost: $250.00

       Would you like me to create this PR? (Yes/No)
User: Yes
Agent: PR-1001 has been created successfully!
```

**Handling Ambiguity:**
```
User: Order steel for the workshop
Agent: I found multiple matches for "steel":
       1. Stainless Steel Sheet - Grade A
       2. Carbon Steel Rod - 10mm
       3. Steel Pipe - 2 inch

       Which one did you mean?
User: Number 1
Agent: Got it! How many units do you need?
```

## Project Structure

```
Dyson_AgenticDemo/
├── src/
│   ├── agent/
│   │   ├── nodes/           # LangGraph nodes
│   │   ├── state.py         # Agent state schema
│   │   ├── graph.py         # LangGraph workflow
│   │   └── orchestrator.py # Main agent entry point
│   ├── database/
│   │   ├── connection.py    # DB connection pool
│   │   └── queries.py       # SQL queries
│   ├── repositories/
│   │   ├── material_repository.py
│   │   ├── supplier_repository.py
│   │   └── pr_repository.py
│   └── llm/
│       ├── client.py        # LLM client wrapper
│       └── prompts.py       # Prompt templates
├── database/
│   ├── scripts/             # DDL scripts
│   └── seed_data/           # Test data
├── ui/
│   └── app.py              # Chainlit UI
├── tests/                   # Unit and integration tests
├── config/                  # Configuration files
├── .env.template           # Environment template
├── requirements.txt        # Python dependencies
└── README.md
```

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_material_repository.py
```

### Code Style

```bash
# Format code (if using black/ruff)
black src/
ruff check src/
```

## Configuration

### LLM Provider

Set in `.env`:

**For OpenAI (GPT-4o):**
```
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o
OPENAI_API_KEY=sk-...
```

**For Anthropic (Claude 3.5 Sonnet):**
```
LLM_PROVIDER=anthropic
LLM_MODEL=claude-3-5-sonnet-20241022
ANTHROPIC_API_KEY=sk-ant-...
```

### Database Connection

**Using individual parameters:**
```
DB_SERVER=localhost
DB_NAME=PurchaseRequisitionDB
DB_USERNAME=sa
DB_PASSWORD=YourPassword123
DB_DRIVER=ODBC Driver 17 for SQL Server
```

**Using connection string:**
```
DB_CONNECTION_STRING=mssql+pyodbc://user:pass@localhost/PurchaseRequisitionDB?driver=ODBC+Driver+17+for+SQL+Server
```

### Email Configuration (for Approval Notifications)

**SMTP Settings:**
```
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_USE_TLS=true
APPROVAL_EMAIL=approver@company.com
EMAIL_FROM_NAME=PR Agent System
```

**For Gmail:**
- Use an App Password (not your regular password)
- Enable 2-Step Verification first
- Generate App Password: https://myaccount.google.com/apppasswords

**For Outlook/Office 365:**
```
SMTP_SERVER=smtp.office365.com
SMTP_PORT=587
SMTP_USE_TLS=true
```

**For other SMTP servers:**
- Adjust `SMTP_SERVER` and `SMTP_PORT` accordingly
- Set `SMTP_USE_TLS=false` if your server uses SSL instead of TLS

## Troubleshooting

### Database Connection Issues

1. Verify ODBC driver is installed:
   ```bash
   # Windows
   odbcad32

   # Linux
   odbcinst -q -d
   ```

2. Test SQL Server connectivity:
   ```bash
   sqlcmd -S localhost -U sa -P YourPassword
   ```

3. Check firewall settings for port 1433

### LLM API Issues

- Verify API key is correct in `.env`
- Check API rate limits
- Ensure sufficient API credits

### Module Import Errors

```bash
# Ensure you're in the project root and venv is activated
pip install -r requirements.txt --upgrade
```

## Contributing

1. Create a feature branch
2. Write tests for new functionality
3. Ensure all tests pass
4. Submit pull request

## License

[Your License Here]

## Support

For issues and questions, please refer to the project documentation or contact the development team.

---

**Last Updated:** 2026-01-02
