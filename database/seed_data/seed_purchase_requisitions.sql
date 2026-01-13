-- =============================================
-- Script: Seed Purchase Requisitions Data
-- Description: Insert test PR data for demo purposes
-- Author: AI PR Agent Team
-- Date: 2026-01-02
-- =============================================

USE AIHarvest_Dyson_Demo;
GO

-- Clear existing data (for testing)
-- DELETE FROM dbo.PurchaseRequisitions;
-- DBCC CHECKIDENT ('dbo.PurchaseRequisitions', RESEED, 0);
-- GO

PRINT 'Inserting purchase requisition test data...';

-- Helper: Get current timestamp
DECLARE @Now DATETIME2 = GETDATE();

-- Insert sample PRs with different statuses and timestamps
INSERT INTO dbo.PurchaseRequisitions (
    MaterialID,
    Quantity,
    UnitPriceAtTime,
    RequestedSupplierID,
    Status,
    RequestedBy,
    RequestedAt,
    ApprovedBy,
    ApprovedAt
)
SELECT
    M.MaterialID,
    Quantity,
    M.UnitPrice,  -- Snapshot current price
    COALESCE(RequestedSupplierID, M.PreferredSupplierID),
    SeedData.Status,
    RequestedBy,
    RequestedAt,
    ApprovedBy,
    ApprovedAt
FROM (
    -- Recent Pending PRs (for duplicate detection testing)
    SELECT 1 AS MaterialID, 10.00 AS Quantity, NULL AS RequestedSupplierID, 'Pending' AS Status, 'john.doe@company.com' AS RequestedBy, DATEADD(HOUR, -2, @Now) AS RequestedAt, NULL AS ApprovedBy, NULL AS ApprovedAt
    UNION ALL
    SELECT 3, 5.00, NULL, 'Pending', 'jane.smith@company.com', DATEADD(HOUR, -5, @Now), NULL, NULL
    UNION ALL
    SELECT 6, 2.00, NULL, 'Pending', 'mike.johnson@company.com', DATEADD(HOUR, -12, @Now), NULL, NULL
    UNION ALL
    SELECT 15, 50.00, 7, 'Pending', 'sarah.williams@company.com', DATEADD(HOUR, -18, @Now), NULL, NULL
    UNION ALL
    SELECT 22, 3.00, NULL, 'Pending', 'john.doe@company.com', DATEADD(HOUR, -23, @Now), NULL, NULL

    -- Recent Approved PRs (last 7 days)
    UNION ALL
    SELECT 2, 20.00, 6, 'Approved', 'mike.johnson@company.com', DATEADD(DAY, -1, @Now), 'manager@company.com', DATEADD(DAY, -1, DATEADD(HOUR, 2, @Now))
    UNION ALL
    SELECT 4, 15.00, NULL, 'Approved', 'jane.smith@company.com', DATEADD(DAY, -2, @Now), 'manager@company.com', DATEADD(DAY, -2, DATEADD(HOUR, 1, @Now))
    UNION ALL
    SELECT 10, 100.00, 6, 'Approved', 'sarah.williams@company.com', DATEADD(DAY, -3, @Now), 'director@company.com', DATEADD(DAY, -3, DATEADD(HOUR, 3, @Now))
    UNION ALL
    SELECT 18, 5.00, NULL, 'Approved', 'john.doe@company.com', DATEADD(DAY, -4, @Now), 'manager@company.com', DATEADD(DAY, -4, DATEADD(HOUR, 2, @Now))
    UNION ALL
    SELECT 25, 10.00, 3, 'Approved', 'mike.johnson@company.com', DATEADD(DAY, -5, @Now), 'manager@company.com', DATEADD(DAY, -5, DATEADD(HOUR, 1, @Now))
    UNION ALL
    SELECT 30, 25.00, NULL, 'Approved', 'jane.smith@company.com', DATEADD(DAY, -6, @Now), 'director@company.com', DATEADD(DAY, -6, DATEADD(HOUR, 4, @Now))
    UNION ALL
    SELECT 8, 50.00, 6, 'Approved', 'sarah.williams@company.com', DATEADD(DAY, -7, @Now), 'manager@company.com', DATEADD(DAY, -7, DATEADD(HOUR, 2, @Now))

    -- Recent Rejected PRs
    UNION ALL
    SELECT 35, 100.00, NULL, 'Rejected', 'john.doe@company.com', DATEADD(DAY, -2, @Now), 'manager@company.com', DATEADD(DAY, -2, DATEADD(HOUR, 3, @Now))
    UNION ALL
    SELECT 42, 75.00, 8, 'Rejected', 'mike.johnson@company.com', DATEADD(DAY, -5, @Now), 'director@company.com', DATEADD(DAY, -5, DATEADD(HOUR, 5, @Now))

    -- Cancelled PRs
    UNION ALL
    SELECT 12, 8.00, NULL, 'Cancelled', 'jane.smith@company.com', DATEADD(DAY, -3, @Now), NULL, NULL
    UNION ALL
    SELECT 20, 15.00, 5, 'Cancelled', 'sarah.williams@company.com', DATEADD(DAY, -8, @Now), NULL, NULL

    -- Older Approved PRs (for historical data)
    UNION ALL
    SELECT 1, 5.00, NULL, 'Approved', 'john.doe@company.com', DATEADD(DAY, -15, @Now), 'manager@company.com', DATEADD(DAY, -15, DATEADD(HOUR, 2, @Now))
    UNION ALL
    SELECT 5, 12.00, 4, 'Approved', 'mike.johnson@company.com', DATEADD(DAY, -20, @Now), 'manager@company.com', DATEADD(DAY, -20, DATEADD(HOUR, 1, @Now))
    UNION ALL
    SELECT 11, 30.00, 6, 'Approved', 'jane.smith@company.com', DATEADD(DAY, -25, @Now), 'director@company.com', DATEADD(DAY, -25, DATEADD(HOUR, 4, @Now))
    UNION ALL
    SELECT 16, 40.00, 7, 'Approved', 'sarah.williams@company.com', DATEADD(DAY, -30, @Now), 'manager@company.com', DATEADD(DAY, -30, DATEADD(HOUR, 2, @Now))
    UNION ALL
    SELECT 21, 8.00, NULL, 'Approved', 'john.doe@company.com', DATEADD(DAY, -35, @Now), 'manager@company.com', DATEADD(DAY, -35, DATEADD(HOUR, 3, @Now))
    UNION ALL
    SELECT 27, 18.00, 3, 'Approved', 'mike.johnson@company.com', DATEADD(DAY, -40, @Now), 'director@company.com', DATEADD(DAY, -40, DATEADD(HOUR, 5, @Now))
    UNION ALL
    SELECT 32, 22.00, 9, 'Approved', 'jane.smith@company.com', DATEADD(DAY, -45, @Now), 'manager@company.com', DATEADD(DAY, -45, DATEADD(HOUR, 1, @Now))

    -- High value PRs for testing
    UNION ALL
    SELECT 26, 100.00, 3, 'Pending', 'director@company.com', DATEADD(HOUR, -6, @Now), NULL, NULL
    UNION ALL
    SELECT 37, 50.00, 5, 'Approved', 'manager@company.com', DATEADD(DAY, -10, @Now), 'director@company.com', DATEADD(DAY, -10, DATEADD(HOUR, 6, @Now))

    -- PRs for different materials to test variety
    UNION ALL
    SELECT 14, 100.00, NULL, 'Approved', 'john.doe@company.com', DATEADD(DAY, -12, @Now), 'manager@company.com', DATEADD(DAY, -12, DATEADD(HOUR, 2, @Now))
    UNION ALL
    SELECT 19, 10.00, 5, 'Approved', 'jane.smith@company.com', DATEADD(DAY, -14, @Now), 'manager@company.com', DATEADD(DAY, -14, DATEADD(HOUR, 3, @Now))
    UNION ALL
    SELECT 23, 5.00, NULL, 'Approved', 'mike.johnson@company.com', DATEADD(DAY, -16, @Now), 'director@company.com', DATEADD(DAY, -16, DATEADD(HOUR, 4, @Now))
    UNION ALL
    SELECT 28, 15.00, 8, 'Pending', 'sarah.williams@company.com', DATEADD(HOUR, -10, @Now), NULL, NULL
    UNION ALL
    SELECT 33, 20.00, 10, 'Approved', 'john.doe@company.com', DATEADD(DAY, -18, @Now), 'manager@company.com', DATEADD(DAY, -18, DATEADD(HOUR, 2, @Now))

    -- Edge case: Same material, multiple PRs at different times (for duplicate testing)
    UNION ALL
    SELECT 2, 15.00, 6, 'Approved', 'jane.smith@company.com', DATEADD(DAY, -50, @Now), 'manager@company.com', DATEADD(DAY, -50, DATEADD(HOUR, 2, @Now))
    UNION ALL
    SELECT 2, 12.00, 6, 'Approved', 'mike.johnson@company.com', DATEADD(DAY, -60, @Now), 'manager@company.com', DATEADD(DAY, -60, DATEADD(HOUR, 1, @Now))

) AS SeedData(MaterialID, Quantity, RequestedSupplierID, Status, RequestedBy, RequestedAt, ApprovedBy, ApprovedAt)
INNER JOIN dbo.Materials M ON SeedData.MaterialID = M.MaterialID;

GO

PRINT CAST(@@ROWCOUNT AS VARCHAR(10)) + ' purchase requisitions inserted.';
GO

-- Verify insertion and show summary
PRINT '';
PRINT 'Summary of inserted PRs:';
SELECT
    Status,
    COUNT(*) AS Count,
    SUM(TotalEstimatedCost) AS TotalValue
FROM dbo.PurchaseRequisitions
GROUP BY Status
ORDER BY
    CASE Status
        WHEN 'Pending' THEN 1
        WHEN 'Approved' THEN 2
        WHEN 'Rejected' THEN 3
        WHEN 'Cancelled' THEN 4
    END;
GO

-- Show recent pending PRs (for duplicate detection demo)
PRINT '';
PRINT 'Recent Pending PRs (within last 24 hours):';
SELECT
    PRNumber,
    M.MaterialName,
    PR.Quantity,
    PR.TotalEstimatedCost,
    PR.RequestedBy,
    PR.RequestedAt
FROM dbo.PurchaseRequisitions PR
INNER JOIN dbo.Materials M ON PR.MaterialID = M.MaterialID
WHERE PR.Status = 'Pending'
  AND PR.RequestedAt >= DATEADD(HOUR, -24, GETDATE())
ORDER BY PR.RequestedAt DESC;
GO

-- Show sample of all PRs
PRINT '';
PRINT 'Sample of all PRs (latest 10):';
SELECT TOP 10
    PR.PRNumber,
    M.MaterialName,
    PR.Quantity,
    PR.TotalEstimatedCost,
    S.Name AS SupplierName,
    PR.Status,
    PR.RequestedBy,
    PR.RequestedAt
FROM dbo.PurchaseRequisitions PR
INNER JOIN dbo.Materials M ON PR.MaterialID = M.MaterialID
LEFT JOIN dbo.Suppliers S ON PR.RequestedSupplierID = S.SupplierID
ORDER BY PR.PRID DESC;
GO
