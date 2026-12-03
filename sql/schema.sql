-- RetailPulse SQL Server schema (also upgrades the empty table created earlier).
-- This database stores raw source rows, including cancellation/return values.
IF DB_ID(N'RetailPulseDB') IS NULL
    CREATE DATABASE RetailPulseDB;
GO

USE RetailPulseDB;
GO

IF OBJECT_ID(N'dbo.Sales', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.Sales (
        SaleID         INT IDENTITY(1,1) PRIMARY KEY,
        InvoiceNo      NVARCHAR(30) NOT NULL,
        StockCode      NVARCHAR(30) NOT NULL,
        Description    NVARCHAR(255) NULL,
        Quantity       INT NOT NULL CHECK (Quantity <> 0),
        InvoiceDate    DATETIME2(0) NOT NULL,
        UnitPrice      DECIMAL(18,6) NOT NULL,
        CustomerID     NVARCHAR(30) NULL,
        Country        NVARCHAR(80) NOT NULL,
        [Source]       NVARCHAR(12) NOT NULL DEFAULT N'manual',
        SourceRowIndex INT NULL,
        CreatedAt      DATETIME2(0) NOT NULL DEFAULT SYSUTCDATETIME()
    );
END
ELSE
BEGIN
    -- Non-destructive upgrade of the original university project table:
    -- The original file has two NEGATIVE UnitPrice values, and some prices
    -- need more than two decimal places. Keep those raw values.
    DECLARE @priceCheck SYSNAME;
    SELECT TOP (1) @priceCheck = name
      FROM sys.check_constraints
     WHERE parent_object_id = OBJECT_ID(N'dbo.Sales')
       AND CHARINDEX(N'UnitPrice', definition) > 0;
    IF @priceCheck IS NOT NULL
        EXEC (N'ALTER TABLE dbo.Sales DROP CONSTRAINT ' + QUOTENAME(@priceCheck));

    ALTER TABLE dbo.Sales
        ALTER COLUMN UnitPrice DECIMAL(18,6) NOT NULL;

    IF COL_LENGTH(N'dbo.Sales', N'SourceRowIndex') IS NULL
        ALTER TABLE dbo.Sales ADD SourceRowIndex INT NULL;
END;
GO

-- Imported Excel row numbers make interrupted bulk imports safely resumable.
-- NULL is used for transactions entered manually through Streamlit.
IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'dbo.Sales')
      AND name = N'UX_Sales_SourceRowIndex'
)
    CREATE UNIQUE NONCLUSTERED INDEX UX_Sales_SourceRowIndex
    ON dbo.Sales (SourceRowIndex)
    WHERE SourceRowIndex IS NOT NULL;
GO

SELECT DB_NAME() AS DatabaseName;
SELECT COUNT(*) AS CurrentRows FROM dbo.Sales;
