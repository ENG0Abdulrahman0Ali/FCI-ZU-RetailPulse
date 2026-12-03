-- Run this script in SSMS using an account allowed to create a database.
IF DB_ID(N'RetailPulseDB') IS NULL
    CREATE DATABASE RetailPulseDB;
GO

USE RetailPulseDB;
GO

IF OBJECT_ID(N'dbo.Sales', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.Sales (
        SaleID       INT IDENTITY(1,1) PRIMARY KEY,
        InvoiceNo    NVARCHAR(30) NOT NULL,
        StockCode    NVARCHAR(30) NOT NULL,
        Description  NVARCHAR(255) NULL,
        Quantity     INT NOT NULL CHECK (Quantity <> 0),
        InvoiceDate  DATETIME2(0) NOT NULL,
        UnitPrice    DECIMAL(12,2) NOT NULL CHECK (UnitPrice >= 0),
        CustomerID   NVARCHAR(30) NULL,
        Country      NVARCHAR(80) NOT NULL,
        [Source]     NVARCHAR(12) NOT NULL DEFAULT N'manual',
        CreatedAt    DATETIME2(0) NOT NULL DEFAULT SYSUTCDATETIME()
    );
END;
GO

SELECT COUNT(*) AS CurrentRows FROM dbo.Sales;
