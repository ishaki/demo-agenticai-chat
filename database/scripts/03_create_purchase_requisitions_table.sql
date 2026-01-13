-- =============================================
-- Script: Create PurchaseRequisitions Table
-- Description: Stores all purchase requisition records
-- Author: AI PR Agent Team
-- Date: 2026-01-02
-- =============================================

USE AIHarvest_Dyson_Demo;
GO

-- Drop table if exists (for development/testing)
IF OBJECT_ID('dbo.PurchaseRequisitions', 'U') IS NOT NULL
    DROP TABLE dbo.PurchaseRequisitions;
GO

-- Create PurchaseRequisitions table
CREATE TABLE dbo.PurchaseRequisitions (
    PRID                    INT             IDENTITY(1,1) NOT NULL,
    MaterialID              INT             NOT NULL,
    Quantity                DECIMAL(18,2)   NOT NULL,
    UnitPriceAtTime         DECIMAL(18,2)   NOT NULL,
    RequestedSupplierID     INT             NULL,
    Status                  NVARCHAR(20)    NOT NULL DEFAULT 'Pending',
    RequestedBy             NVARCHAR(100)   NOT NULL,
    RequestedAt             DATETIME2       NOT NULL DEFAULT GETDATE(),
    ApprovedBy              NVARCHAR(100)   NULL,
    ApprovedAt              DATETIME2       NULL,
    CreatedAt               DATETIME2       NOT NULL DEFAULT GETDATE(),
    UpdatedAt               DATETIME2       NOT NULL DEFAULT GETDATE(),

    CONSTRAINT PK_PurchaseRequisitions PRIMARY KEY CLUSTERED (PRID),
    CONSTRAINT CK_PR_Quantity CHECK (Quantity > 0),
    CONSTRAINT CK_PR_UnitPrice CHECK (UnitPriceAtTime >= 0),
    CONSTRAINT CK_PR_Status CHECK (Status IN ('Pending', 'Approved', 'Rejected', 'Cancelled')),
    CONSTRAINT FK_PR_Material FOREIGN KEY (MaterialID)
        REFERENCES dbo.Materials(MaterialID),
    CONSTRAINT FK_PR_RequestedSupplier FOREIGN KEY (RequestedSupplierID)
        REFERENCES dbo.Suppliers(SupplierID)
        ON DELETE SET NULL
);
GO

-- Add computed column for PR Number (e.g., PR-00001)
ALTER TABLE dbo.PurchaseRequisitions
ADD PRNumber AS ('PR-' + RIGHT('00000' + CAST(PRID AS VARCHAR(5)), 5)) PERSISTED;
GO

-- Add computed column for Total Estimated Cost
ALTER TABLE dbo.PurchaseRequisitions
ADD TotalEstimatedCost AS (Quantity * UnitPriceAtTime) PERSISTED;
GO

-- Create unique index on PRNumber
CREATE UNIQUE NONCLUSTERED INDEX UQ_PR_PRNumber
ON dbo.PurchaseRequisitions (PRNumber);
GO

-- Create composite index for duplicate detection (MaterialID, Status, RequestedAt)
-- This is CRITICAL for the 24-hour duplicate check logic
CREATE NONCLUSTERED INDEX IX_PR_DuplicateCheck
ON dbo.PurchaseRequisitions (MaterialID, Status, RequestedAt DESC)
INCLUDE (PRNumber, Quantity, RequestedBy);
GO

-- Create index for filtering by status and requester
CREATE NONCLUSTERED INDEX IX_PR_StatusRequester
ON dbo.PurchaseRequisitions (Status, RequestedBy)
INCLUDE (PRNumber, MaterialID, RequestedAt);
GO

-- Create trigger to update UpdatedAt timestamp
CREATE TRIGGER trg_PR_UpdateTimestamp
ON dbo.PurchaseRequisitions
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE dbo.PurchaseRequisitions
    SET UpdatedAt = GETDATE()
    FROM dbo.PurchaseRequisitions PR
    INNER JOIN inserted I ON PR.PRID = I.PRID;
END;
GO

-- Add description for documentation
EXEC sys.sp_addextendedproperty
    @name = N'MS_Description',
    @value = N'Stores all purchase requisition records with snapshot pricing',
    @level0type = N'SCHEMA', @level0name = N'dbo',
    @level1type = N'TABLE',  @level1name = N'PurchaseRequisitions';
GO

PRINT 'PurchaseRequisitions table created successfully.';
GO
