USE Aviation_Pricing_DW;
GO

-- 1. تشيك لو في Route_Key متكرر في Dim_Routes
SELECT Route_Key, COUNT(*) AS Cnt
FROM dbo.Dim_Routes
GROUP BY Route_Key
HAVING COUNT(*) > 1;

-- 2. تشيك سريع على الـ Nulls والأرقام الغريبة في الـ View
SELECT
    SUM(CASE WHEN Total_Revenue IS NULL OR Total_Revenue <= 0 THEN 1 ELSE 0 END) AS Bad_Revenue_Rows,
    SUM(CASE WHEN Avg_Distance IS NULL OR Avg_Distance <= 0 THEN 1 ELSE 0 END)   AS Missing_Distance_Rows,
    SUM(CASE WHEN Avg_Fare_Per_Pax < 10 THEN 1 ELSE 0 END)                       AS Under_10_Dollar_Rows,
    MIN(Avg_Fare_Per_Pax) AS Min_Avg_Fare,
    MAX(Avg_Fare_Per_Pax) AS Max_Avg_Fare
FROM dbo.vw_Fact_Tickets_Summary;
GO