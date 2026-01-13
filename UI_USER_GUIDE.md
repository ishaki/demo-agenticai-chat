# PR Agent - User Interface Guide

## Quick Start

### 1. Prerequisites

Before running the UI, ensure you have:

✅ Completed Phase 1 (Database setup with seed data)
✅ Completed Phase 2 (Agent backend)
✅ Installed Python dependencies: `pip install -r requirements.txt`
✅ Configured `.env` file with database and LLM credentials

### 2. Launch the Application

**Option A: Using the run script (Recommended)**
```bash
python run_app.py
```

**Option B: Direct Chainlit command**
```bash
chainlit run ui/app.py -w
```

The application will automatically:
- Check your environment configuration
- Test database connectivity
- Launch the chat interface in your browser (usually http://localhost:8000)

---

## Using the PR Agent

### Starting a Conversation

When you first connect, you'll see:
- Welcome message
- Quick example buttons
- Help information

**Example starter prompts:**
- "I need 10 boxes of steel screws"
- "Order 5 safety goggles"
- "Get 20 meters of electrical cable"

### Creating a Purchase Requisition

The agent will guide you through a conversation flow:

**1. Tell the agent what you need**
```
You: I need 10 boxes of screws
```

**2. Agent searches and may ask for clarification**
```
Agent: I found multiple materials matching 'screws':
1. Stainless Steel Screw - M8x20mm
2. Wood Screw - 3x25mm
3. Machine Screw - M6x15mm

Which one did you mean? (Enter the number)
```

**3. Make your selection**
```
You: 1
```

**4. Agent checks for duplicates**
If there are recent PRs for the same material, you'll get a warning:
```
Agent: ⚠️ DUPLICATE ALERT ⚠️

Found 1 pending PR(s) for Stainless Steel Screw - M8x20mm:
• PR-00005: Qty 5, $125.00
  Requested by john.doe@company.com on 2026-01-02 10:30

Do you still want to create a new PR for this material? (Yes/No)
```

**5. Review and confirm**
```
Agent: Please review this Purchase Requisition:

Material: Stainless Steel Screw - M8x20mm
Code: SCR-002
Quantity: 10 Box
Unit Price: $25.00
Supplier: Quality Fasteners Corp.
Total Estimated Cost: $250.00

Would you like me to create this PR? (Yes/No)
```

**6. Approve and receive PR Number**
```
You: Yes

Agent: ✅ Purchase Requisition Created Successfully!

PR Number: PR-00042
Total Cost: $250.00

The PR has been submitted and is pending approval.
```

---

## Special Commands

### `/help` - Show Help
Display detailed usage instructions

### `/reset` - Start Over
Reset the conversation and start creating a new PR

### `/history` - View Recent PRs
Display your recent PRs from the last 7 days
```
You: /history

Agent: ## Your Recent Purchase Requisitions

| PR Number | Material | Quantity | Total Cost | Status | Date |
|-----------|----------|----------|------------|--------|------|
| PR-00042 | Stainless Steel Screw... | 10 Box | $250.00 | ⏳ Pending | 2026-01-02 |
| PR-00038 | Safety Goggles | 20 Piece | $160.00 | ✅ Approved | 2026-01-01 |
```

### `/stats` - View Summary Statistics
Show your PR statistics for the last 30 days
```
You: /stats

Agent: ## Your PR Summary (Last 30 Days)

📊 Total PRs: 15

- ⏳ Pending: 3
- ✅ Approved: 10
- ❌ Rejected: 2

💰 Total Estimated Spend: $4,250.00
```

---

## Interactive Features

### Action Buttons

The UI provides clickable buttons at key decision points:

**Confirmation Buttons:**
- ✅ **Yes** - Approve and continue
- ❌ **No** - Decline or cancel

**Example Prompts:**
- 🔩 **Order Steel Screws** - Quick start example
- 🥽 **Order Safety Equipment** - Quick start example
- ⚡ **Order Electrical Supplies** - Quick start example
- ❓ **Show Help** - Display help information

### Visual Feedback

**Loading Indicators:**
- "Processing" step shown while agent is working
- Input/output displayed for transparency

**Status Messages:**
- ✅ Success (green checkmark)
- ❌ Error (red X)
- ⚠️ Warning (yellow warning sign)
- ⏳ Pending status
- 📊 Statistics and data

---

## Conversation Flow Examples

### Example 1: Simple Order (Single Match)

```
You: I need 5 safety goggles

Agent: I found "Safety Goggles" in our catalog.

Please review this Purchase Requisition:
Material: Safety Goggles
Code: SAF-001
Quantity: 5 Piece
Unit Price: $8.00
Supplier: Premium Tools & Equipment
Total Estimated Cost: $40.00

Would you like me to create this PR? (Yes/No)

You: Yes

Agent: ✅ Purchase Requisition Created Successfully!
PR Number: PR-00043
Total Cost: $40.00
```

### Example 2: Order with Multiple Matches

```
You: I need steel pipe

Agent: I found multiple materials matching 'steel pipe':
1. Steel Pipe - 2 inch
2. Copper Pipe - 15mm

Which one did you mean? (Enter the number)

You: 1

Agent: How many units of Steel Pipe - 2 inch would you like to order?

You: 10

Agent: Please review this Purchase Requisition:
Material: Steel Pipe - 2 inch
Quantity: 10 Piece
Total Estimated Cost: $850.00
...
```

### Example 3: Order with Specific Supplier

```
You: Get 20 bolts from ABC Hardware

Agent: I found "Hex Bolt - M10x50mm" in our catalog.

You requested supplier: ABC Hardware
Using preferred supplier: Quality Fasteners Corp. instead.

Please review this Purchase Requisition:
...
```

---

## Troubleshooting

### Issue: "Session error. Please refresh the page"

**Solution:** Refresh your browser. This usually happens if the session expires.

### Issue: Agent not responding

**Solution:**
1. Check the terminal/console for errors
2. Verify your LLM API key is valid and has credit
3. Check internet connectivity

### Issue: "Database connection failed"

**Solution:**
1. Verify SQL Server is running
2. Check `.env` database configuration
3. Test connection: `python -m src.database.connection`

### Issue: "No materials found"

**Solution:**
1. Try a more general search term (e.g., "steel" instead of "specific steel grade")
2. Check if seed data was loaded: Run `database/seed_data/seed_materials.sql`
3. Verify material status is 'Active' in database

### Issue: Agent gives unexpected responses

**Solution:**
1. Type `/reset` to start fresh
2. Be more specific in your request
3. Check LLM provider settings in `.env`

---

## Tips for Best Results

### Be Clear but Flexible
- ✅ "I need 10 boxes of screws"
- ✅ "Order safety equipment"
- ✅ "Get copper pipe"
- ❌ "Get me some stuff" (too vague)

### Let the Agent Guide You
- The agent will ask clarifying questions if needed
- Review confirmations carefully before approving
- Use the action buttons for faster interaction

### Use Commands for Quick Tasks
- `/history` to check recent orders
- `/stats` to see your spending
- `/reset` to start a new PR
- `/help` when you need assistance

### Provide Specifics When Available
- Include quantity if you know it
- Mention supplier if you have a preference
- Use material codes if you know them

---

## Configuration

### Customizing the UI

Edit `.chainlit/config.toml` to customize:

**UI Settings:**
```toml
[UI]
name = "PR Agent"  # Change app name
description = "Your custom description"
```

**Theme Colors:**
```toml
[UI.theme.light.primary]
main = "#F80061"  # Primary color
```

**Features:**
```toml
[features]
prompt_playground = false  # Enable/disable playground
spontaneous_file_upload = true  # Enable file uploads
```

### Session Timeout

Default: 3600 seconds (1 hour)

Change in `.chainlit/config.toml`:
```toml
[project]
session_timeout = 7200  # 2 hours
```

---

## Security & Privacy

**Data Handling:**
- All conversations are session-based (not permanently stored)
- PR data is saved to your SQL Server database
- LLM API calls include your prompts (subject to provider's privacy policy)

**User Identification:**
- Default user: `user@company.com`
- Can be customized in `ui/app.py` for authentication integration

**Logging:**
- Application logs stored in `logs/chainlit_app.log`
- Rotated daily, retained for 7 days

---

## Advanced Usage

### Running on Custom Port

```bash
chainlit run ui/app.py -w --port 8080
```

### Running in Production Mode

```bash
chainlit run ui/app.py --host 0.0.0.0 --port 80
```

**Note:** For production, consider:
- Setting up authentication
- Using HTTPS
- Configuring reverse proxy (nginx, Apache)
- Implementing rate limiting

### Integrating Authentication

Modify `ui/app.py` to add authentication:
```python
@cl.password_auth_callback
def auth_callback(username: str, password: str):
    # Implement your authentication logic
    if username == "admin" and password == "password":
        return cl.User(identifier="admin@company.com")
    return None
```

---

## Support

**Need Help?**
- Check this guide first
- Review the main README.md
- Check project documentation in the repository
- Look at example conversations above

**Found a Bug?**
- Check the logs: `logs/chainlit_app.log`
- Verify environment configuration
- Test database and LLM connectivity

---

**Last Updated:** 2026-01-02
**Version:** 1.0
**Phase:** 3 - UI Complete
