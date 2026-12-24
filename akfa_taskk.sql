IF DB_ID('Akfa_task') IS NULL
    CREATE DATABASE Akfa_task;
GO

USE Akfa_task;
GO

IF OBJECT_ID('dbo.Prices') IS NULL
CREATE TABLE dbo.Prices (
    ID INT IDENTITY(1,1) PRIMARY KEY,
    Material VARCHAR(50),
    Price DECIMAL(18,2),
    Currency VARCHAR(10),
    TradeDate DATE,
    FetchTime DATETIME DEFAULT GETDATE(),
    CONSTRAINT UQ_Prices UNIQUE (Material, TradeDate)
);
GO

CREATE OR ALTER VIEW dbo.vw_Prices AS
WITH t AS (
    SELECT Material, TradeDate, Price, Currency, FetchTime,
           LAG(Price) OVER (PARTITION BY Material ORDER BY TradeDate) AS PrevPrice,
           ROW_NUMBER() OVER (PARTITION BY Material ORDER BY TradeDate DESC) AS rn
    FROM dbo.Prices
)
SELECT Material, TradeDate, Price, Currency, PrevPrice,
       CAST((Price - PrevPrice) * 100.0 / NULLIF(PrevPrice, 0) AS DECIMAL(9,2)) AS ChangePct,
       CASE WHEN rn = 1 THEN 1 ELSE 0 END AS IsLatest,
       DATEADD(HOUR, 5, FetchTime) AS FetchTimeTashkent
FROM t;
GO

SELECT * FROM dbo.vw_Prices WHERE IsLatest = 1;