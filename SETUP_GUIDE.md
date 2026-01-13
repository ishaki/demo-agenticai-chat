# Quick Setup Guide - Phase 1 Complete

## Phase 1 Status: ✅ COMPLETE

All environment setup and database foundation tasks are complete!

## What's Been Created

### 📁 Project Structure
```
Dyson_AgenticDemo/
├── src/
│   ├── agent/nodes/         # (ready for Phase 2)
│   ├── database/
│   │   ├── connection.py    # ✅ DB connection pool manager
│   │   └── queries.py       # ✅ Parameterized SQL queries
│   ├── repositories/        # (ready for Phase 2)
│   └── llm/                 # (ready for Phase 2)
├── database/
│   ├── SCHEMA_DESIGN.md     # ✅ Complete ERD and table specs
│   ├── scripts/
│   │   ├── 00_create_database.sql           # ✅
│   │   ├── 01_create_suppliers_table.sql    # ✅
│   │   ├── 02_create_materials_table.sql    # ✅
│   │   ├── 03_create_purchase_requisitions_table.sql # ✅
│   │   └── 99_setup_all.sql                 # ✅ Master setup script
│   └── seed_data/
│       ├── seed_suppliers.sql    # ✅ 16 test suppliers
│       └── seed_materials.sql    # ✅ 55+ test materials
├── ui/                      # (ready for Phase 3)
├── tests/                   # (ready for Phase 4)
├── .env.template            # ✅ Environment config template
├── .gitignore              # ✅ Python gitignore
├── requirements.txt        # ✅ All dependencies
├── README.md               # ✅ Full documentation
└── PR_Agent_Project_Plan.md # ✅ Complete project plan
```

## Next Steps to Get Started

### Step 1: Set Up Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment

```bash
# Copy template
cp .env.template .env

# Edit .env with your settings:
# - SQL Server connection details
# - OpenAI or Anthropic API key
# - Choose your LLM provider
```

**Minimum required in .env:**
```
DB_SERVER=localhost
DB_NAME=PurchaseRequisitionDB
DB_USERNAME=your_sql_username
DB_PASSWORD=your_sql_password

# Choose ONE:
OPENAI_API_KEY=sk-...
# OR
ANTHROPIC_API_KEY=sk-ant-...
```

### Step 3: Set Up SQL Server Database

#### Option A: Using SQL Server Management Studio (SSMS)
1. Open SSMS and connect to your SQL Server instance
2. Execute scripts in order:
   - `database/scripts/00_create_database.sql`
   - `database/scripts/01_create_suppliers_table.sql`
   - `database/scripts/02_create_materials_table.sql`
   - `database/scripts/03_create_purchase_requisitions_table.sql`
3. Load seed data:
   - `database/seed_data/seed_suppliers.sql`
   - `database/seed_data/seed_materials.sql`

#### Option B: Using sqlcmd (Command Line)
```bash
# Execute all setup scripts
sqlcmd -S localhost -U your_username -P your_password -i database/scripts/00_create_database.sql
sqlcmd -S localhost -U your_username -P your_password -i database/scripts/01_create_suppliers_table.sql
sqlcmd -S localhost -U your_username -P your_password -i database/scripts/02_create_materials_table.sql
sqlcmd -S localhost -U your_username -P your_password -i database/scripts/03_create_purchase_requisitions_table.sql

# Load seed data
sqlcmd -S localhost -U your_username -P your_password -d PurchaseRequisitionDB -i database/seed_data/seed_suppliers.sql
sqlcmd -S localhost -U your_username -P your_password -d PurchaseRequisitionDB -i database/seed_data/seed_materials.sql
```

### Step 4: Test Database Connection

```bash
# Test Python connection to SQL Server
python -m src.database.connection
```

**Expected output:**
```
✓ Database connection successful!
  Server: localhost
  Database: PurchaseRequisitionDB
```

### Step 5: Test Database Queries

```bash
# Test the query module
python -m src.database.queries
```

**Expected output:**
```
=== Testing Material Search ===
  STL-001: Stainless Steel Sheet - Grade A - $250.00
  STL-002: Stainless Steel Screw - M8x20mm - $25.00
  ...

=== Testing Supplier Search ===
  ABC Hardware Co. (Active)
  ABC Hardware (Active)
  ...

✓ Query tests completed!
```

## Troubleshooting

### Issue: "Database connection failed"

**Solution:**
1. Verify SQL Server is running
2. Check credentials in `.env`
3. Ensure firewall allows port 1433
4. Test with: `sqlcmd -S localhost -U username -P password`

### Issue: "ODBC Driver not found"

**Solution:**
Download and install: [ODBC Driver 17 for SQL Server](https://docs.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server)

**Check installed drivers:**
```bash
# Windows
odbcad32

# Linux
odbcinst -q -d
```

### Issue: Module import errors

**Solution:**
```bash
# Ensure venv is activated
pip install -r requirements.txt --upgrade
```

## What's Next?

Once Phase 1 is verified working, you're ready for **Phase 2: Core Agent Logic Development**.

Phase 2 will implement:
- Repository layer for data access
- LangGraph state management
- Agent nodes (extraction, validation, duplicate check, execution)
- LLM integration

See `PR_Agent_Project_Plan.md` for full details.

---

## Phase 1 Deliverables Checklist

- [x] Project directory structure created
- [x] Python virtual environment documentation
- [x] requirements.txt with all dependencies
- [x] .env.template for configuration
- [x] .gitignore for Python projects
- [x] Database schema designed (ERD)
- [x] SQL DDL scripts for all tables
- [x] Seed data scripts (16 suppliers, 55+ materials)
- [x] Database connection module (connection.py)
- [x] Database queries module (queries.py)
- [x] Comprehensive README.md
- [x] Complete project plan

**Phase 1 Status: 100% Complete** ✅

---

**Created:** 2026-01-02
**Last Updated:** 2026-01-02
