-- =============================================
-- Script: Create Suppliers Table
-- Description: Master data table for approved suppliers
-- Author: AI PR Agent Team
-- Date: 2026-01-02
-- =============================================

USE AIHarvest_Dyson_Demo;
GO

-- Drop table if exists (for development/testing)
IF OBJECT_ID('dbo.Suppliers', 'U') IS NOT NULL
    DROP TABLE dbo.Suppliers;
GO

-- Create Suppliers table
CREATE TABLE dbo.Suppliers (
    SupplierID      INT             IDENTITY(1,1) NOT NULL,
    Name            NVARCHAR(200)   NOT NULL,
    ContactEmail    NVARCHAR(100)   NULL,
    ContactPhone    NVARCHAR(50)    NULL,
    Status          NVARCHAR(20)    NOT NULL DEFAULT 'Active',
    CreatedAt       DATETIME2       NOT NULL DEFAULT GETDATE(),

    CONSTRAINT PK_Suppliers PRIMARY KEY CLUSTERED (SupplierID),
    CONSTRAINT UQ_Suppliers_Name UNIQUE (Name),
    CONSTRAINT CK_Suppliers_Status CHECK (Status IN ('Active', 'Inactive', 'Suspended'))
);
GO

-- Create non-clustered index for name search (fuzzy matching)
CREATE NONCLUSTERED INDEX IX_Suppliers_Name
ON dbo.Suppliers (Name);
GO

-- Create non-clustered index for status filtering
CREATE NONCLUSTERED INDEX IX_Suppliers_Status
ON dbo.Suppliers (Status)
INCLUDE (Name, ContactEmail);
GO

-- Add description for documentation
EXEC sys.sp_addextendedproperty
    @name = N'MS_Description',
    @value = N'Master data table for approved suppliers',
    @level0type = N'SCHEMA', @level0name = N'dbo',
    @level1type = N'TABLE',  @level1name = N'Suppliers';
GO

PRINT 'Suppliers table created successfully.';
GO
