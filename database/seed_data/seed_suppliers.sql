-- =============================================
-- Script: Seed Suppliers Data
-- Description: Insert test supplier data
-- Author: AI PR Agent Team
-- Date: 2026-01-02
-- =============================================

USE AIHarvest_Dyson_Demo;
GO

-- Clear existing data (for testing)
-- DELETE FROM dbo.Suppliers;
-- DBCC CHECKIDENT ('dbo.Suppliers', RESEED, 0);
-- GO

PRINT 'Inserting supplier test data...';

INSERT INTO dbo.Suppliers (Name, ContactEmail, ContactPhone, Status)
VALUES
    -- Active suppliers
    ('ABC Hardware Co.', 'sales@abchardware.com', '+1-555-0101', 'Active'),
    ('Global Steel Supplies Ltd.', 'contact@globalsteel.com', '+1-555-0102', 'Active'),
    ('Premium Tools & Equipment', 'info@premiumtools.com', '+1-555-0103', 'Active'),
    ('Industrial Metals Inc.', 'orders@industrialmetals.com', '+1-555-0104', 'Active'),
    ('FastBuild Materials', 'support@fastbuild.com', '+1-555-0105', 'Active'),
    ('Quality Fasteners Corp.', 'sales@qualityfasteners.com', '+1-555-0106', 'Active'),
    ('TechParts Solutions', 'hello@techparts.com', '+1-555-0107', 'Active'),
    ('Bulk Supplies Warehouse', 'info@bulksupplies.com', '+1-555-0108', 'Active'),
    ('Precision Components Ltd.', 'sales@precisioncomp.com', '+1-555-0109', 'Active'),
    ('EcoMaterials Group', 'contact@ecomaterials.com', '+1-555-0110', 'Active'),

    -- Similar names for ambiguity testing
    ('ABC Hardware', 'info@abchw.com', '+1-555-0111', 'Active'),
    ('ABC Tools & Hardware', 'sales@abctools.com', '+1-555-0112', 'Active'),

    -- Inactive suppliers
    ('Old Reliable Supplies', 'support@oldreliable.com', '+1-555-0201', 'Inactive'),
    ('Discontinued Parts Co.', 'info@discparts.com', '+1-555-0202', 'Inactive'),

    -- Suspended suppliers
    ('Delayed Deliveries Inc.', 'contact@delayeddeliveries.com', '+1-555-0301', 'Suspended'),
    ('Quality Issues Ltd.', 'support@qualityissues.com', '+1-555-0302', 'Suspended');

GO

PRINT CAST(@@ROWCOUNT AS VARCHAR(10)) + ' suppliers inserted.';
GO

-- Verify insertion
SELECT
    SupplierID,
    Name,
    Status,
    CreatedAt
FROM dbo.Suppliers
ORDER BY SupplierID;
GO
