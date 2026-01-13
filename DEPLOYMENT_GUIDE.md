# Comprehensive Deployment Guide
## AI-Powered Purchase Requisition (PR) Agent

This guide covers deploying the PR Agent application to a **clean local server** that connects to a **remote SQL Server** instance.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Server Preparation](#server-preparation)
3. [Python Environment Setup](#python-environment-setup)
4. [ODBC Driver Installation](#odbc-driver-installation)
5. [Application Deployment](#application-deployment)
6. [Database Setup (Remote SQL Server)](#database-setup-remote-sql-server)
7. [Configuration](#configuration)
8. [Network & Firewall Configuration](#network--firewall-configuration)
9. [Testing & Verification](#testing--verification)
10. [Running the Application](#running-the-application)
11. [Production Considerations](#production-considerations)
12. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Application Server Requirements
- **Operating System:** Windows Server 2019+ or Windows 10/11 (for local deployment)
- **Python:** 3.10 or higher
- **RAM:** Minimum 4GB (8GB recommended)
- **Disk Space:** At least 2GB free space
- **Network:** Ability to connect to remote SQL Server (port 1433 typically)

### Remote SQL Server Requirements
- **SQL Server:** 2019 or higher (or Azure SQL Database)
- **SQL Server Authentication:** Enabled (or Windows Authentication configured)
- **Network Access:** SQL Server must accept connections from application server
- **Port:** TCP 1433 (default) must be open

### External Services
- **LLM API Key:** Either:
  - OpenAI API key (for GPT-4o)
  - Anthropic API key (for Claude 3.5 Sonnet)

---

## Server Preparation

### Step 1: Verify System Requirements

```powershell
# Check Python version (must be 3.10+)
python --version

# Check available disk space
Get-PSDrive C | Select-Object Used,Free

# Check network connectivity to SQL Server
Test-NetConnection -ComputerName <SQL_SERVER_IP> -Port 1433
```

### Step 2: Create Application Directory

```powershell
# Create directory for application
New-Item -ItemType Directory -Path "C:\Applications\Dyson_AgenticDemo" -Force

# Or use your preferred location
cd C:\Applications\Dyson_AgenticDemo
```

---

## Python Environment Setup

### Step 1: Install Python (if not installed)

**Download Python:**
- Visit: https://www.python.org/downloads/
- Download Python 3.10 or higher (3.11+ recommended)
- **Important:** Check "Add Python to PATH" during installation

**Verify Installation:**
```powershell
python --version
pip --version
```

### Step 2: Create Virtual Environment

```powershell
# Navigate to application directory
cd C:\Applications\Dyson_AgenticDemo

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# If you get an execution policy error, run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**Note:** The virtual environment will be activated when you see `(venv)` in your prompt.

### Step 3: Upgrade pip

```powershell
python -m pip install --upgrade pip
```

---

## ODBC Driver Installation

The application requires ODBC Driver 17 (or 18) for SQL Server to connect to the remote database.

### Step 1: Check Existing ODBC Drivers

```powershell
# Check installed ODBC drivers
Get-OdbcDriver | Where-Object {$_.Name -like "*SQL Server*"}
```

### Step 2: Install ODBC Driver 17 for SQL Server

**Option A: Download and Install Manually**
1. Visit: https://docs.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
2. Download "ODBC Driver 17 for SQL Server" for Windows
3. Run the installer (msodbcsql.msi)
4. Follow installation wizard

**Option B: Using Chocolatey (if installed)**
```powershell
choco install sqlserver-odbc -y
```

**Option C: Using winget**
```powershell
winget install Microsoft.ODBCDriver.17
```

### Step 3: Verify Installation

```powershell
# Verify driver is installed
Get-OdbcDriver | Where-Object {$_.Name -like "*ODBC Driver 17*"}
```

You should see: `ODBC Driver 17 for SQL Server`

---

## Application Deployment

### Step 1: Copy Application Files

**If using Git:**
```powershell
# Clone repository
git clone <repository-url> C:\Applications\Dyson_AgenticDemo
cd C:\Applications\Dyson_AgenticDemo
```

**If copying files manually:**
- Copy entire project directory to `C:\Applications\Dyson_AgenticDemo`
- Ensure all files and subdirectories are included

### Step 2: Install Python Dependencies

```powershell
# Ensure virtual environment is activated
.\venv\Scripts\Activate.ps1

# Install all dependencies
pip install -r requirements.txt

# This may take several minutes. Expected packages include:
# - langgraph, langchain
# - openai, anthropic
# - pyodbc, sqlalchemy
# - chainlit
# - loguru
# - etc.
```

**Verify Installation:**
```powershell
pip list
```

### Step 3: Create Logs Directory

```powershell
# Create logs directory if it doesn't exist
New-Item -ItemType Directory -Path "logs" -Force
```

---

## Database Setup (Remote SQL Server)

These steps should be performed on the **remote SQL Server** or by someone with access to it.

### Step 1: Connect to Remote SQL Server

**Using SQL Server Management Studio (SSMS):**
1. Open SSMS
2. Connect to the remote SQL Server instance
3. Ensure you have permissions to create databases and tables

**Using sqlcmd:**
```powershell
sqlcmd -S <SQL_SERVER_NAME_OR_IP> -U <username> -P <password>
```

### Step 2: Create Database

Execute the database creation script:

```sql
-- Run this on the remote SQL Server
-- File: database/scripts/00_create_database.sql

-- Or execute via sqlcmd:
sqlcmd -S <SQL_SERVER_NAME_OR_IP> -U <username> -P <password> -i database\scripts\00_create_database.sql
```

**Note:** The script creates database `AIHarvest_Dyson_Demo`. If you need a different name, modify the script or update your `.env` file accordingly.

### Step 3: Create Tables

Execute table creation scripts in order:

```powershell
# Navigate to project directory on application server
cd C:\Applications\Dyson_AgenticDemo

# Execute scripts (adjust SQL Server connection details)
sqlcmd -S <SQL_SERVER_NAME_OR_IP> -U <username> -P <password> -i database\scripts\01_create_suppliers_table.sql
sqlcmd -S <SQL_SERVER_NAME_OR_IP> -U <username> -P <password> -i database\scripts\02_create_materials_table.sql
sqlcmd -S <SQL_SERVER_NAME_OR_IP> -U <username> -P <password> -i database\scripts\03_create_purchase_requisitions_table.sql
```

**Or execute all at once using the master script:**
```powershell
sqlcmd -S <SQL_SERVER_NAME_OR_IP> -U <username> -P <password> -i database\scripts\99_setup_all.sql
```

### Step 4: Load Seed Data (Optional but Recommended)

```powershell
# Load test data
sqlcmd -S <SQL_SERVER_NAME_OR_IP> -U <username> -P <password> -d AIHarvest_Dyson_Demo -i database\seed_data\seed_suppliers.sql
sqlcmd -S <SQL_SERVER_NAME_IP> -U <username> -P <password> -d AIHarvest_Dyson_Demo -i database\seed_data\seed_materials.sql
```

### Step 5: Verify Database Setup

```sql
-- Run on remote SQL Server
USE AIHarvest_Dyson_Demo;
GO

-- Check tables exist
SELECT TABLE_NAME 
FROM INFORMATION_SCHEMA.TABLES 
WHERE TABLE_TYPE = 'BASE TABLE';
GO

-- Should show: Suppliers, Materials, PurchaseRequisitions

-- Check data
SELECT COUNT(*) AS SupplierCount FROM Suppliers;
SELECT COUNT(*) AS MaterialCount FROM Materials;
GO
```

---

## Configuration

### Step 1: Create Environment File

```powershell
# Navigate to application directory
cd C:\Applications\Dyson_AgenticDemo

# Create .env file (copy from template if exists, or create new)
# If .env.template exists:
Copy-Item .env.template .env

# If not, create new .env file
New-Item -ItemType File -Path ".env" -Force
```

### Step 2: Configure Environment Variables

Edit the `.env` file with your settings:

```env
# ============================================
# Database Configuration (Remote SQL Server)
# ============================================
# Replace <SQL_SERVER_NAME_OR_IP> with your remote SQL Server address
DB_SERVER=<SQL_SERVER_NAME_OR_IP>
DB_NAME=AIHarvest_Dyson_Demo
DB_USERNAME=<your_sql_username>
DB_PASSWORD=<your_sql_password>
DB_DRIVER=ODBC Driver 17 for SQL Server

# Alternative: Use connection string instead
# DB_CONNECTION_STRING=mssql+pyodbc://username:password@<SQL_SERVER_NAME_OR_IP>/AIHarvest_Dyson_Demo?driver=ODBC+Driver+17+for+SQL+Server

# ============================================
# LLM Provider Configuration
# ============================================
# Choose ONE provider: openai OR anthropic
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o

# For OpenAI
OPENAI_API_KEY=sk-your-openai-api-key-here

# For Anthropic (alternative)
# LLM_PROVIDER=anthropic
# LLM_MODEL=claude-3-5-sonnet-20241022
# ANTHROPIC_API_KEY=sk-ant-your-anthropic-api-key-here

# ============================================
# Email Configuration (Optional)
# ============================================
# SMTP_SERVER=smtp.gmail.com
# SMTP_PORT=587
# SMTP_USERNAME=your-email@gmail.com
# SMTP_PASSWORD=your-app-password
# SMTP_USE_TLS=true
# APPROVAL_EMAIL=approver@company.com
# EMAIL_FROM_NAME=PR Agent System

# ============================================
# Application Settings
# ============================================
# Enable debug logging (set to true for troubleshooting)
ENABLE_DEBUG=false
```

**Important Configuration Notes:**

1. **DB_SERVER:** Use the remote SQL Server's:
   - IP address (e.g., `192.168.1.100`)
   - Hostname (e.g., `sqlserver.company.local`)
   - FQDN (e.g., `sqlserver.company.com`)
   - Instance name if using named instance (e.g., `SERVERNAME\INSTANCENAME`)

2. **DB_NAME:** Must match the database name created on remote server (`AIHarvest_Dyson_Demo`)

3. **DB_USERNAME/DB_PASSWORD:** SQL Server authentication credentials with access to the database

4. **LLM Provider:** Choose either OpenAI or Anthropic, not both

### Step 3: Secure the .env File

```powershell
# On Windows, ensure .env file has restricted permissions
icacls .env /inheritance:r
icacls .env /grant:r "$env:USERNAME:(R)"
```

---

## Network & Firewall Configuration

### Step 1: Test Network Connectivity

From the **application server**, test connection to remote SQL Server:

```powershell
# Test basic connectivity
Test-NetConnection -ComputerName <SQL_SERVER_NAME_OR_IP> -Port 1433

# Test with telnet (if available)
telnet <SQL_SERVER_NAME_OR_IP> 1433
```

**Expected Result:** Connection should succeed. If it fails, check firewall rules.

### Step 2: Configure Windows Firewall (Application Server)

If Windows Firewall is blocking outbound connections:

```powershell
# Allow outbound connection to SQL Server (if needed)
New-NetFirewallRule -DisplayName "SQL Server Outbound" -Direction Outbound -RemotePort 1433 -Protocol TCP -Action Allow
```

### Step 3: Configure SQL Server Firewall (Remote Server)

On the **remote SQL Server**, ensure:

1. **SQL Server is configured to accept TCP/IP connections:**
   - Open SQL Server Configuration Manager
   - Navigate to: SQL Server Network Configuration > Protocols for [Instance]
   - Ensure TCP/IP is **Enabled**
   - Restart SQL Server service if changed

2. **Windows Firewall allows inbound connections:**
   ```powershell
   # On remote SQL Server
   New-NetFirewallRule -DisplayName "SQL Server" -Direction Inbound -LocalPort 1433 -Protocol TCP -Action Allow
   ```

3. **SQL Server Authentication:**
   - Ensure SQL Server Authentication is enabled (Mixed Mode)
   - Or configure Windows Authentication if using domain accounts

### Step 4: Verify SQL Server Browser (if using named instance)

If using a named instance (e.g., `SERVERNAME\INSTANCENAME`), ensure SQL Server Browser service is running on the remote server.

---

## Testing & Verification

### Step 1: Test Database Connection

```powershell
# Navigate to application directory
cd C:\Applications\Dyson_AgenticDemo

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Test database connection
python -m src.database.connection
```

**Expected Output:**
```
✓ Database connection successful!
  Server: <SQL_SERVER_NAME_OR_IP>
  Database: AIHarvest_Dyson_Demo
```

**If connection fails:**
- Verify SQL Server is accessible from application server
- Check firewall rules
- Verify credentials in `.env` file
- Ensure database exists on remote server
- Check SQL Server error logs

### Step 2: Test Database Queries

```powershell
# Test database queries
python -m src.database.queries
```

**Expected Output:**
```
=== Testing Material Search ===
  STL-001: Stainless Steel Sheet - Grade A - $250.00
  ...
=== Testing Supplier Search ===
  ABC Hardware Co. (Active)
  ...
✓ Query tests completed!
```

### Step 3: Verify Environment Configuration

```powershell
# Test application startup checks
python run_app.py
```

This will verify:
- `.env` file exists
- Required environment variables are set
- Database connection works
- LLM API key is configured

**Expected Output:**
```
============================================================
PR Agent - Starting Application
============================================================

[OK] Environment configuration OK
[OK] Database connection OK

============================================================
Launching Chainlit UI...
============================================================
```

---

## Running the Application

### Step 1: Start the Application

```powershell
# Navigate to application directory
cd C:\Applications\Dyson_AgenticDemo

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Start the application
python run_app.py
```

**Or use Chainlit directly:**
```powershell
chainlit run ui/app.py -w
```

### Step 2: Access the Application

The application will start and automatically open in your default browser at:
- **URL:** http://localhost:8000
- **Port:** 8000 (default Chainlit port)

If the browser doesn't open automatically, navigate to the URL manually.

### Step 3: Verify Application Functionality

1. **Test Chat Interface:**
   - Send a message: "I need 10 boxes of stainless steel screws"
   - Verify the agent responds and can search materials

2. **Test Database Integration:**
   - Ask for materials that exist in seed data
   - Verify fuzzy matching works

3. **Test LLM Integration:**
   - Verify natural language processing works
   - Check that the agent can understand requests

---

## Production Considerations

### Step 1: Run as Windows Service (Optional)

For production, consider running the application as a Windows Service:

**Option A: Using NSSM (Non-Sucking Service Manager)**
1. Download NSSM: https://nssm.cc/download
2. Install service:
   ```powershell
   nssm install PR_Agent "C:\Applications\Dyson_AgenticDemo\venv\Scripts\python.exe" "C:\Applications\Dyson_AgenticDemo\run_app.py"
   nssm set PR_Agent AppDirectory "C:\Applications\Dyson_AgenticDemo"
   nssm start PR_Agent
   ```

**Option B: Using Task Scheduler**
1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (e.g., "At startup")
4. Action: Start a program
   - Program: `C:\Applications\Dyson_AgenticDemo\venv\Scripts\python.exe`
   - Arguments: `run_app.py`
   - Start in: `C:\Applications\Dyson_AgenticDemo`

### Step 2: Configure Reverse Proxy (Optional)

If exposing the application externally, use a reverse proxy:

**Using IIS:**
1. Install IIS and URL Rewrite module
2. Configure reverse proxy to forward requests to `http://localhost:8000`

**Using Nginx (if installed):**
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Step 3: SSL/TLS Configuration

For production, configure HTTPS:
- Use IIS with SSL certificate
- Or use Nginx with Let's Encrypt certificate
- Or configure Chainlit with SSL (see Chainlit documentation)

### Step 4: Monitoring & Logging

- **Logs Location:** `C:\Applications\Dyson_AgenticDemo\logs\`
- **Log Rotation:** Configured for 7 days retention
- **Monitor:** Check logs regularly for errors

### Step 5: Backup Strategy

1. **Database Backups:** Configure regular backups on remote SQL Server
2. **Application Backups:** Backup `.env` file and configuration
3. **Code Backups:** Use version control (Git)

### Step 6: Security Hardening

1. **Firewall Rules:** Restrict access to application port (8000)
2. **Authentication:** Consider adding authentication to Chainlit
3. **API Keys:** Rotate API keys regularly
4. **Database Credentials:** Use strong passwords, consider Windows Authentication
5. **Network:** Use VPN or private network for database connections

---

## Troubleshooting

### Issue: "Database connection failed"

**Symptoms:**
- Error: `[ERROR] Database connection failed!`
- `pyodbc.OperationalError` or connection timeout

**Solutions:**

1. **Verify SQL Server is accessible:**
   ```powershell
   Test-NetConnection -ComputerName <SQL_SERVER_IP> -Port 1433
   ```

2. **Check firewall rules:**
   - Application server: Allow outbound on port 1433
   - SQL Server: Allow inbound on port 1433

3. **Verify credentials:**
   - Check `.env` file for correct username/password
   - Test with sqlcmd:
     ```powershell
     sqlcmd -S <SQL_SERVER_IP> -U <username> -P <password>
     ```

4. **Check SQL Server configuration:**
   - Ensure TCP/IP is enabled
   - Verify SQL Server Authentication is enabled
   - Check SQL Server error logs

5. **Test ODBC connection:**
   ```powershell
   # Create test connection
   $conn = New-Object System.Data.Odbc.OdbcConnection
   $conn.ConnectionString = "Driver={ODBC Driver 17 for SQL Server};Server=<SQL_SERVER_IP>;Database=AIHarvest_Dyson_Demo;Uid=<username>;Pwd=<password>;"
   $conn.Open()
   $conn.Close()
   ```

### Issue: "ODBC Driver not found"

**Symptoms:**
- Error: `[Microsoft][ODBC Driver Manager] Data source name not found`

**Solutions:**

1. **Verify driver is installed:**
   ```powershell
   Get-OdbcDriver | Where-Object {$_.Name -like "*SQL Server*"}
   ```

2. **Install ODBC Driver 17:**
   - Download from Microsoft
   - Or use: `winget install Microsoft.ODBCDriver.17`

3. **Check driver name in .env:**
   - Ensure `DB_DRIVER` matches exactly: `ODBC Driver 17 for SQL Server`
   - For Driver 18, use: `ODBC Driver 18 for SQL Server`

### Issue: "Module not found" errors

**Symptoms:**
- `ModuleNotFoundError: No module named 'xxx'`

**Solutions:**

1. **Ensure virtual environment is activated:**
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

2. **Reinstall dependencies:**
   ```powershell
   pip install -r requirements.txt --upgrade
   ```

3. **Verify Python path:**
   ```powershell
   python -c "import sys; print(sys.path)"
   ```

### Issue: "LLM API key invalid"

**Symptoms:**
- API errors when agent tries to process requests

**Solutions:**

1. **Verify API key in .env:**
   - Check key is correct and not expired
   - Ensure no extra spaces or quotes

2. **Test API key:**
   ```powershell
   # For OpenAI
   python -c "import openai; openai.api_key='your-key'; print('OK')"
   ```

3. **Check API credits:**
   - Verify account has sufficient credits
   - Check rate limits

### Issue: "Port 8000 already in use"

**Symptoms:**
- Error: `Address already in use`

**Solutions:**

1. **Find process using port:**
   ```powershell
   netstat -ano | findstr :8000
   ```

2. **Kill process (if safe):**
   ```powershell
   taskkill /PID <process_id> /F
   ```

3. **Use different port:**
   ```powershell
   chainlit run ui/app.py -w --port 8001
   ```

### Issue: Application won't start

**Solutions:**

1. **Check all prerequisites:**
   - Python 3.10+ installed
   - Virtual environment activated
   - Dependencies installed
   - `.env` file configured

2. **Run with verbose logging:**
   ```powershell
   $env:ENABLE_DEBUG="true"
   python run_app.py
   ```

3. **Check logs:**
   ```powershell
   Get-Content logs\chainlit_app.log -Tail 50
   ```

### Issue: Cannot connect to remote SQL Server

**Solutions:**

1. **Verify SQL Server is running:**
   - Check on remote server
   - Verify SQL Server service is started

2. **Check network connectivity:**
   ```powershell
   ping <SQL_SERVER_IP>
   Test-NetConnection -ComputerName <SQL_SERVER_IP> -Port 1433
   ```

3. **Verify SQL Server allows remote connections:**
   - SQL Server Configuration Manager
   - Enable TCP/IP protocol
   - Restart SQL Server service

4. **Check SQL Server authentication:**
   - Ensure SQL Server Authentication (Mixed Mode) is enabled
   - Or configure Windows Authentication properly

---

## Quick Reference

### Important Paths
- **Application Directory:** `C:\Applications\Dyson_AgenticDemo`
- **Virtual Environment:** `C:\Applications\Dyson_AgenticDemo\venv`
- **Configuration File:** `C:\Applications\Dyson_AgenticDemo\.env`
- **Logs Directory:** `C:\Applications\Dyson_AgenticDemo\logs`

### Important Commands
```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Start application
python run_app.py

# Test database connection
python -m src.database.connection

# Install dependencies
pip install -r requirements.txt
```

### Important Ports
- **Application:** 8000 (default Chainlit port)
- **SQL Server:** 1433 (default SQL Server port)

### Environment Variables (Required)
- `DB_SERVER` - Remote SQL Server address
- `DB_NAME` - Database name
- `DB_USERNAME` - SQL Server username
- `DB_PASSWORD` - SQL Server password
- `LLM_PROVIDER` - "openai" or "anthropic"
- `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` - LLM API key

---

## Support & Additional Resources

- **Project README:** See `README.md` for development information
- **Setup Guide:** See `SETUP_GUIDE.md` for quick setup
- **Database Schema:** See `database/SCHEMA_DESIGN.md` for database structure
- **Chainlit Documentation:** https://docs.chainlit.io/

---

**Last Updated:** 2026-01-05
**Version:** 1.0


