USE Aviation_Pricing_DW;
GO

ALTER TABLE dbo.Fact_Tickets_Raw
DROP COLUMN LastApt;
GO

SELECT DISTINCT
    ISNULL(RpCarrier, 'UNK') AS Airline_Code
INTO dbo.Dim_Airlines
FROM dbo.Fact_Tickets_Raw;
GO

ALTER TABLE dbo.Dim_Airlines
ALTER COLUMN Airline_Code VARCHAR(10) NOT NULL;
GO
ALTER TABLE dbo.Dim_Airlines
ADD CONSTRAINT PK_Dim_Airlines PRIMARY KEY (Airline_Code);
GO

SELECT DISTINCT Airport_Code
INTO dbo.Dim_Airports
FROM (
    SELECT Apt_1 AS Airport_Code FROM dbo.Fact_Tickets_Raw WHERE Apt_1 IS NOT NULL
    UNION
    SELECT Apt_2 AS Airport_Code FROM dbo.Fact_Tickets_Raw WHERE Apt_2 IS NOT NULL
) A;
GO

ALTER TABLE dbo.Dim_Airports
ALTER COLUMN Airport_Code VARCHAR(10) NOT NULL;
GO
ALTER TABLE dbo.Dim_Airports
ADD CONSTRAINT PK_Dim_Airports PRIMARY KEY (Airport_Code);
GO

SELECT DISTINCT
    Route_Key,
    Apt_1 AS Origin_Apt,
    Apt_2 AS Dest_Apt
INTO dbo.Dim_Routes
FROM dbo.Fact_Tickets_Raw
WHERE Route_Key IS NOT NULL;
GO

SELECT 'Dim_Airlines' AS Table_Name, COUNT(*) AS Row_Cnt FROM dbo.Dim_Airlines
UNION ALL
SELECT 'Dim_Airports', COUNT(*) FROM dbo.Dim_Airports
UNION ALL
SELECT 'Dim_Routes', COUNT(*) FROM dbo.Dim_Routes;
GO