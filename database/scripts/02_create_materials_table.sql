-- =============================================
-- Script: Create Materials Table
-- Description: Master data table for materials/products
-- Author: AI PR Agent Team
-- Date: 2026-01-02
-- =============================================

USE AIHarvest_Dyson_Demo;
GO

-- Drop table if exists (for development/testing)
IF OBJECT_ID('dbo.Materials', 'U') IS NOT NULL
    DROP TABLE dbo.Materials;
GO

-- Create Materials table
CREATE TABLE dbo.Materials (
    MaterialID          INT             IDENTITY(1,1) NOT NULL,
    MaterialCode        NVARCHAR(50)    NOT NULL,
    MaterialName        NVARCHAR(200)   NOT NULL,
    Description         NVARCHAR(500)   NULL,
    UnitPrice           DECIMAL(18,2)   NOT NULL,
    UnitOfMeasure       NVARCHAR(20)    NOT NULL,
    PreferredSupplierID INT             NULL,
    Status              NVARCHAR(20)    NOT NULL DEFAULT 'Active',
    CreatedAt           DATETIME2       NOT NULL DEFAULT GETDATE(),
    UpdatedAt           DATETIME2       NOT NULL DEFAULT GETDATE(),

    CONSTRAINT PK_Materials PRIMARY KEY CLUSTERED (MaterialID),
    CONSTRAINT UQ_Materials_Code UNIQUE (MaterialCode),
    CONSTRAINT CK_Materials_UnitPrice CHECK (UnitPrice >= 0),
    CONSTRAINT CK_Materials_Status CHECK (Status IN ('Active', 'Discontinued', 'OutOfStock')),
    CONSTRAINT FK_Materials_PreferredSupplier FOREIGN KEY (PreferredSupplierID)
        REFERENCES dbo.Suppliers(SupplierID)
        ON DELETE SET NULL
);
GO

-- Create non-clustered index for material name search (critical for fuzzy matching)
CREATE NONCLUSTERED INDEX IX_Materials_Name
ON dbo.Materials (MaterialName)
INCLUDE (MaterialCode, UnitPrice, UnitOfMeasure, PreferredSupplierID, Status);
GO

-- Create non-clustered index for material code lookup
CREATE NONCLUSTERED INDEX IX_Materials_Code
ON dbo.Materials (MaterialCode)
INCLUDE (MaterialName, UnitPrice);
GO

-- Create non-clustered index for status filtering
CREATE NONCLUSTERED INDEX IX_Materials_Status
ON dbo.Materials (Status)
INCLUDE (MaterialName, UnitPrice);
GO

-- Create trigger to update UpdatedAt timestamp
CREATE TRIGGER trg_Materials_UpdateTimestamp
ON dbo.Materials
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    UPDATE dbo.Materials
    SET UpdatedAt = GETDATE()
    FROM dbo.Materials M
    INNER JOIN inserted I ON M.MaterialID = I.MaterialID;
END;
GO

-- Add description for documentation
EXEC sys.sp_addextendedproperty
    @name = N'MS_Description',
    @value = N'Master data table for materials and products that can be requisitioned',
    @level0type = N'SCHEMA', @level0name = N'dbo',
    @level1type = N'TABLE',  @level1name = N'Materials';
GO

PRINT 'Materials table created successfully.';
GO
