-- =============================================
-- Script: Master Setup Script
-- Description: Runs all DDL scripts in sequence
-- Author: AI PR Agent Team
-- Date: 2026-01-02
-- Usage: Execute this script to set up the entire database
-- =============================================

PRINT '========================================';
PRINT 'Starting Database Setup';
PRINT '========================================';
PRINT '';

-- Step 1: Create Database
PRINT 'Step 1: Creating database...';
:r 00_create_database.sql
PRINT '';

-- Step 2: Create Suppliers Table
PRINT 'Step 2: Creating Suppliers table...';
:r 01_create_suppliers_table.sql
PRINT '';

-- Step 3: Create Materials Table
PRINT 'Step 3: Creating Materials table...';
:r 02_create_materials_table.sql
PRINT '';

-- Step 4: Create PurchaseRequisitions Table
PRINT 'Step 4: Creating PurchaseRequisitions table...';
:r 03_create_purchase_requisitions_table.sql
PRINT '';

-- Step 5: Load Seed Data (optional)
PRINT 'Step 5: Loading seed data...';
PRINT 'Execute seed data scripts manually if needed:';
PRINT '  - database/seed_data/seed_suppliers.sql';
PRINT '  - database/seed_data/seed_materials.sql';
PRINT '';

PRINT '========================================';
PRINT 'Database Setup Complete!';
PRINT '========================================';
PRINT '';
PRINT 'Next steps:';
PRINT '1. Verify tables: SELECT * FROM INFORMATION_SCHEMA.TABLES';
PRINT '2. Load seed data from database/seed_data/';
PRINT '3. Test connection from Python: python -m src.database.connection';
GO
