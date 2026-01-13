# Database Schema Design

## Entity Relationship Diagram (ERD)

```
┌─────────────────┐
│   Suppliers     │
├─────────────────┤
│ SupplierID (PK) │───┐
│ Name            │   │
│ ContactEmail    │   │
│ ContactPhone    │   │
│ Status          │   │
│ CreatedAt       │   │
└─────────────────┘   │
                      │
                      │ PreferredSupplierID (FK)
                      │
┌─────────────────┐   │
│   Materials     │   │
├─────────────────┤   │
│ MaterialID (PK) │   │
│ MaterialCode    │   │
│ MaterialName    │   │
│ Description     │   │
│ UnitPrice       │   │
│ UnitOfMeasure   │   │
│ PreferredSupplierID├─┘
│ Status          │
│ CreatedAt       │
│ UpdatedAt       │
└─────────────────┘
        │
        │ MaterialID (FK)
        │
┌─────────────────────────┐
│ PurchaseRequisitions    │
├─────────────────────────┤
│ PRID (PK)               │
│ PRNumber (Computed)     │
│ MaterialID (FK)         │
│ Quantity                │
│ UnitPriceAtTime         │
│ TotalEstimatedCost      │
│ RequestedSupplierID (FK)│
│ Status                  │
│ RequestedBy             │
│ RequestedAt             │
│ ApprovedBy              │
│ ApprovedAt              │
│ CreatedAt               │
│ UpdatedAt               │
└─────────────────────────┘
```

## Table Definitions

### 1. Suppliers Table

Stores master data for all approved suppliers.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| SupplierID | INT | PRIMARY KEY, IDENTITY(1,1) | Unique supplier identifier |
| Name | NVARCHAR(200) | NOT NULL, UNIQUE | Supplier company name |
| ContactEmail | NVARCHAR(100) | NULL | Primary contact email |
| ContactPhone | NVARCHAR(50) | NULL | Primary contact phone |
| Status | NVARCHAR(20) | NOT NULL, DEFAULT 'Active' | Active, Inactive, Suspended |
| CreatedAt | DATETIME2 | NOT NULL, DEFAULT GETDATE() | Record creation timestamp |

**Indexes:**
- Clustered: SupplierID
- Non-clustered: Name (for fuzzy search)
- Non-clustered: Status

---

### 2. Materials Table

Stores master data for all materials/products that can be requisitioned.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| MaterialID | INT | PRIMARY KEY, IDENTITY(1,1) | Unique material identifier |
| MaterialCode | NVARCHAR(50) | NOT NULL, UNIQUE | Internal SKU/material code |
| MaterialName | NVARCHAR(200) | NOT NULL | Material name (searchable) |
| Description | NVARCHAR(500) | NULL | Detailed description |
| UnitPrice | DECIMAL(18,2) | NOT NULL, CHECK (UnitPrice >= 0) | Current unit price |
| UnitOfMeasure | NVARCHAR(20) | NOT NULL | e.g., Box, Kg, Meter, Piece |
| PreferredSupplierID | INT | FOREIGN KEY → Suppliers(SupplierID), NULL | Default supplier |
| Status | NVARCHAR(20) | NOT NULL, DEFAULT 'Active' | Active, Discontinued, OutOfStock |
| CreatedAt | DATETIME2 | NOT NULL, DEFAULT GETDATE() | Record creation timestamp |
| UpdatedAt | DATETIME2 | NOT NULL, DEFAULT GETDATE() | Last update timestamp |

**Indexes:**
- Clustered: MaterialID
- Non-clustered: MaterialName (for fuzzy search)
- Non-clustered: MaterialCode
- Non-clustered: Status

---

### 3. PurchaseRequisitions Table

Stores all purchase requisition records.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| PRID | INT | PRIMARY KEY, IDENTITY(1,1) | Unique PR identifier |
| PRNumber | AS ('PR-' + RIGHT('00000' + CAST(PRID AS VARCHAR(5)), 5)) PERSISTED | UNIQUE | Computed: PR-00001, PR-00002, etc. |
| MaterialID | INT | FOREIGN KEY → Materials(MaterialID), NOT NULL | Material being requisitioned |
| Quantity | DECIMAL(18,2) | NOT NULL, CHECK (Quantity > 0) | Quantity requested |
| UnitPriceAtTime | DECIMAL(18,2) | NOT NULL, CHECK (UnitPriceAtTime >= 0) | Snapshot of unit price at creation |
| TotalEstimatedCost | AS (Quantity * UnitPriceAtTime) PERSISTED | - | Computed: Total cost |
| RequestedSupplierID | INT | FOREIGN KEY → Suppliers(SupplierID), NULL | Supplier for this PR (may differ from preferred) |
| Status | NVARCHAR(20) | NOT NULL, DEFAULT 'Pending' | Pending, Approved, Rejected, Cancelled |
| RequestedBy | NVARCHAR(100) | NOT NULL | Username/email of requester |
| RequestedAt | DATETIME2 | NOT NULL, DEFAULT GETDATE() | When PR was created |
| ApprovedBy | NVARCHAR(100) | NULL | Username/email of approver |
| ApprovedAt | DATETIME2 | NULL | When PR was approved |
| CreatedAt | DATETIME2 | NOT NULL, DEFAULT GETDATE() | Record creation timestamp |
| UpdatedAt | DATETIME2 | NOT NULL, DEFAULT GETDATE() | Last update timestamp |

**Indexes:**
- Clustered: PRID
- Unique non-clustered: PRNumber
- Non-clustered: MaterialID, Status, RequestedAt (for duplicate detection)
- Non-clustered: Status, RequestedBy

---

## Business Rules

### Duplicate Prevention Logic

```sql
-- Check for duplicates: Same material, Pending status, within last 24 hours
SELECT TOP 1 PRNumber, Quantity, RequestedAt
FROM PurchaseRequisitions
WHERE MaterialID = @MaterialID
  AND Status = 'Pending'
  AND RequestedAt >= DATEADD(HOUR, -24, GETDATE())
ORDER BY RequestedAt DESC
```

### Snapshot Pricing Logic

When creating a PR, capture the **current** `UnitPrice` from the Materials table:

```sql
INSERT INTO PurchaseRequisitions (
    MaterialID,
    Quantity,
    UnitPriceAtTime,
    RequestedSupplierID,
    RequestedBy
)
SELECT
    @MaterialID,
    @Quantity,
    M.UnitPrice,  -- Snapshot current price
    COALESCE(@RequestedSupplierID, M.PreferredSupplierID),
    @RequestedBy
FROM Materials M
WHERE M.MaterialID = @MaterialID
```

### Fuzzy Search Logic

For material name search with typos or partial matches:

```sql
-- Basic fuzzy search using LIKE
SELECT MaterialID, MaterialName, UnitPrice, PreferredSupplierID
FROM Materials
WHERE Status = 'Active'
  AND MaterialName LIKE '%' + @SearchTerm + '%'

-- Advanced: Full-text search (if enabled)
SELECT MaterialID, MaterialName, UnitPrice, PreferredSupplierID
FROM Materials
WHERE Status = 'Active'
  AND CONTAINS(MaterialName, @SearchTerm)
```

---

## Data Integrity Constraints

1. **Referential Integrity:**
   - Materials.PreferredSupplierID → Suppliers.SupplierID (ON DELETE SET NULL)
   - PurchaseRequisitions.MaterialID → Materials.MaterialID (ON DELETE RESTRICT)
   - PurchaseRequisitions.RequestedSupplierID → Suppliers.SupplierID (ON DELETE SET NULL)

2. **Check Constraints:**
   - UnitPrice >= 0
   - Quantity > 0
   - UnitPriceAtTime >= 0

3. **Status Enumerations:**
   - Suppliers.Status: 'Active', 'Inactive', 'Suspended'
   - Materials.Status: 'Active', 'Discontinued', 'OutOfStock'
   - PurchaseRequisitions.Status: 'Pending', 'Approved', 'Rejected', 'Cancelled'

---

## Performance Considerations

1. **Indexes for Agent Queries:**
   - MaterialName (non-clustered) → Fast fuzzy search
   - PRs (MaterialID, Status, RequestedAt) → Fast duplicate detection
   - PRNumber (unique non-clustered) → Fast PR lookup

2. **Computed Columns:**
   - PRNumber: PERSISTED for fast retrieval
   - TotalEstimatedCost: PERSISTED for reporting

3. **Partitioning (Future):**
   - Partition PurchaseRequisitions by RequestedAt for archiving old records

---

**Last Updated:** 2026-01-02
