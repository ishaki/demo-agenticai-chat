-- =============================================
-- Script: Seed Materials Data
-- Description: Insert test materials with varied names for fuzzy matching
-- Author: AI PR Agent Team
-- Date: 2026-01-02
-- =============================================

USE AIHarvest_Dyson_Demo;
GO

-- Clear existing data (for testing)
-- DELETE FROM dbo.Materials;
-- DBCC CHECKIDENT ('dbo.Materials', RESEED, 0);
-- GO

PRINT 'Inserting materials test data...';

INSERT INTO dbo.Materials (
    MaterialCode,
    MaterialName,
    Description,
    UnitPrice,
    UnitOfMeasure,
    PreferredSupplierID,
    Status
)
VALUES
    -- Steel products (multiple variations for fuzzy matching tests)
    ('STL-001', 'Stainless Steel Sheet - Grade A', 'High-quality stainless steel sheet, 4x8 ft', 250.00, 'Sheet', 2, 'Active'),
    ('STL-002', 'Stainless Steel Screw - M8x20mm', 'Stainless steel screws, box of 100', 25.00, 'Box', 6, 'Active'),
    ('STL-003', 'Carbon Steel Rod - 10mm', 'Carbon steel rod, 6 meter length', 45.00, 'Piece', 2, 'Active'),
    ('STL-004', 'Steel Pipe - 2 inch', 'Galvanized steel pipe, 20 ft length', 85.00, 'Piece', 4, 'Active'),
    ('STL-005', 'Steel Wire - 5mm', 'Steel wire coil, 100 meter roll', 35.00, 'Roll', 2, 'Active'),
    ('STL-006', 'Steel Plate - 10mm Thick', 'Steel plate 1x2 meter, 10mm thickness', 320.00, 'Piece', 4, 'Active'),

    -- Screws and fasteners (similar names for disambiguation)
    ('SCR-001', 'Wood Screw - 3x25mm', 'Phillips wood screws, box of 200', 12.00, 'Box', 6, 'Active'),
    ('SCR-002', 'Machine Screw - M6x15mm', 'Hex head machine screws, box of 100', 18.00, 'Box', 6, 'Active'),
    ('SCR-003', 'Self-Tapping Screw - 4x30mm', 'Self-tapping screws, box of 150', 15.00, 'Box', 6, 'Active'),

    -- Bolts and nuts
    ('BLT-001', 'Hex Bolt - M10x50mm', 'Hex head bolts with nuts, box of 50', 28.00, 'Box', 6, 'Active'),
    ('BLT-002', 'Carriage Bolt - M8x60mm', 'Carriage bolts with washers, box of 50', 22.00, 'Box', 6, 'Active'),
    ('NUT-001', 'Hex Nut - M10', 'Hex nuts, box of 100', 10.00, 'Box', 6, 'Active'),
    ('NUT-002', 'Lock Nut - M8', 'Nylon insert lock nuts, box of 100', 14.00, 'Box', 6, 'Active'),

    -- Electrical components
    ('ELC-001', 'Electrical Cable - 2.5mm²', '100m coil, copper conductor', 125.00, 'Roll', 7, 'Active'),
    ('ELC-002', 'LED Light Bulb - 9W', 'Energy efficient LED bulb, warm white', 8.00, 'Piece', 7, 'Active'),
    ('ELC-003', 'Circuit Breaker - 20A', 'Single pole circuit breaker', 35.00, 'Piece', 7, 'Active'),
    ('ELC-004', 'Electrical Tape - Black', 'PVC insulation tape, 20m roll', 3.50, 'Roll', 7, 'Active'),

    -- Plumbing supplies
    ('PLB-001', 'PVC Pipe - 1 inch', 'PVC pipe 10 ft length', 12.00, 'Piece', 5, 'Active'),
    ('PLB-002', 'Copper Pipe - 15mm', 'Copper pipe 3 meter length', 28.00, 'Piece', 5, 'Active'),
    ('PLB-003', 'Pipe Fitting - Elbow 90°', '1 inch PVC elbow fitting', 2.50, 'Piece', 5, 'Active'),
    ('PLB-004', 'Pipe Valve - Ball Valve 1 inch', 'Brass ball valve', 18.00, 'Piece', 5, 'Active'),

    -- Paint and coatings
    ('PNT-001', 'Latex Paint - White', 'Interior latex paint, 5 gallon', 95.00, 'Gallon', 8, 'Active'),
    ('PNT-002', 'Spray Paint - Black Matte', 'Aerosol spray paint, 400ml', 8.50, 'Can', 8, 'Active'),
    ('PNT-003', 'Primer - Universal', 'Multi-surface primer, 1 gallon', 32.00, 'Gallon', 8, 'Active'),
    ('PNT-004', 'Paint Brush - 3 inch', 'Professional paint brush', 12.00, 'Piece', 3, 'Active'),

    -- Tools
    ('TLS-001', 'Power Drill - Cordless', '18V lithium-ion cordless drill kit', 145.00, 'Piece', 3, 'Active'),
    ('TLS-002', 'Hammer - Claw 16oz', 'Steel claw hammer with rubber grip', 22.00, 'Piece', 3, 'Active'),
    ('TLS-003', 'Screwdriver Set - 6 Piece', 'Phillips and flathead screwdrivers', 18.00, 'Set', 3, 'Active'),
    ('TLS-004', 'Measuring Tape - 25ft', 'Retractable measuring tape', 9.50, 'Piece', 3, 'Active'),
    ('TLS-005', 'Utility Knife', 'Retractable utility knife with 5 blades', 7.00, 'Piece', 3, 'Active'),

    -- Safety equipment
    ('SAF-001', 'Safety Goggles', 'Clear safety goggles, anti-fog', 8.00, 'Piece', 9, 'Active'),
    ('SAF-002', 'Work Gloves - Large', 'Leather palm work gloves', 12.00, 'Pair', 9, 'Active'),
    ('SAF-003', 'Hard Hat - Yellow', 'ANSI approved hard hat', 18.00, 'Piece', 9, 'Active'),
    ('SAF-004', 'Ear Plugs - Foam', 'Disposable foam ear plugs, box of 200 pairs', 15.00, 'Box', 9, 'Active'),
    ('SAF-005', 'Safety Vest - Hi-Vis Orange', 'Reflective safety vest', 14.00, 'Piece', 9, 'Active'),

    -- Lumber and wood products
    ('WOD-001', 'Plywood Sheet - 4x8 ft', '3/4 inch plywood sheet', 45.00, 'Sheet', 5, 'Active'),
    ('WOD-002', '2x4 Lumber - 8 ft', 'Dimensional lumber 2x4x8', 6.50, 'Piece', 5, 'Active'),
    ('WOD-003', '2x6 Lumber - 10 ft', 'Dimensional lumber 2x6x10', 12.00, 'Piece', 5, 'Active'),
    ('WOD-004', 'Wood Glue - 16oz', 'Carpenter wood glue', 7.50, 'Bottle', 8, 'Active'),

    -- Adhesives and sealants
    ('ADH-001', 'Silicone Sealant - Clear', 'All-purpose silicone sealant, 310ml', 6.00, 'Tube', 8, 'Active'),
    ('ADH-002', 'Construction Adhesive', 'Heavy-duty construction adhesive, 310ml', 8.00, 'Tube', 8, 'Active'),
    ('ADH-003', 'Duct Tape - Silver', 'Heavy-duty duct tape, 55 meter roll', 9.50, 'Roll', 8, 'Active'),
    ('ADH-004', 'Masking Tape - 2 inch', 'Painter masking tape, 50 meter roll', 5.50, 'Roll', 8, 'Active'),

    -- Cleaning supplies
    ('CLN-001', 'Shop Towels - Roll', 'Absorbent shop towels, 100 sheet roll', 12.00, 'Roll', 8, 'Active'),
    ('CLN-002', 'Degreaser Spray - 32oz', 'Industrial degreaser', 11.00, 'Bottle', 8, 'Active'),
    ('CLN-003', 'Broom - Industrial', 'Heavy-duty push broom', 24.00, 'Piece', 8, 'Active'),

    -- Office/Workshop supplies
    ('OFC-001', 'Marker - Permanent Black', 'Industrial permanent marker, box of 12', 18.00, 'Box', 10, 'Active'),
    ('OFC-002', 'Clipboard - Letter Size', 'Aluminum clipboard', 6.00, 'Piece', 10, 'Active'),
    ('OFC-003', 'Cable Ties - Assorted', 'Nylon cable ties, pack of 100', 8.00, 'Pack', 10, 'Active'),

    -- Items with special characters and edge cases
    ('SPC-001', 'O-Ring Set - Metric', 'Assorted metric O-rings, 225 piece kit', 32.00, 'Kit', 9, 'Active'),
    ('SPC-002', 'T-Joint Connector - 1/2"', 'Brass T-joint pipe connector', 4.50, 'Piece', 5, 'Active'),
    ('SPC-003', 'L-Bracket - 90° Angle', 'Steel L-bracket 4x4 inch', 3.50, 'Piece', 6, 'Active'),

    -- Discontinued items for testing
    ('DSC-001', 'Old Model Drill Bit Set', 'Discontinued drill bit set', 45.00, 'Set', 3, 'Discontinued'),
    ('DSC-002', 'Legacy Paint Sprayer', 'No longer manufactured', 125.00, 'Piece', 3, 'Discontinued'),

    -- Out of stock items
    ('OOS-001', 'Popular Wrench Set', 'Currently out of stock', 75.00, 'Set', 3, 'OutOfStock'),
    ('OOS-002', 'Trending Tool Kit', 'Backorder expected in 2 weeks', 189.00, 'Kit', 3, 'OutOfStock');

GO

PRINT CAST(@@ROWCOUNT AS VARCHAR(10)) + ' materials inserted.';
GO

-- Verify insertion
SELECT
    MaterialID,
    MaterialCode,
    MaterialName,
    UnitPrice,
    UnitOfMeasure,
    Status
FROM dbo.Materials
ORDER BY MaterialCode;
GO

-- Show materials by category (steel products)
PRINT '';
PRINT 'Steel products for fuzzy matching tests:';
SELECT
    MaterialCode,
    MaterialName,
    UnitPrice
FROM dbo.Materials
WHERE MaterialName LIKE '%steel%'
ORDER BY MaterialName;
GO
