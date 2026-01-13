-- =============================================
-- Script: Create Database
-- Description: Creates the AIHarvest_Dyson_Demo database
-- Author: AI PR Agent Team
-- Date: 2026-01-02
-- =============================================

-- Check if database exists and create if not
IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = 'AIHarvest_Dyson_Demo')
BEGIN
    CREATE DATABASE AIHarvest_Dyson_Demo;
    PRINT 'AIHarvest_Dyson_Demo created successfully.';
END
ELSE
BEGIN
    PRINT 'AIHarvest_Dyson_Demo already exists.';
END
GO

-- Use the database
USE AIHarvest_Dyson_Demo;
GO

-- Set database options
ALTER DATABASE AIHarvest_Dyson_Demo
SET RECOVERY SIMPLE;
GO

PRINT 'Database setup complete.';
GO
