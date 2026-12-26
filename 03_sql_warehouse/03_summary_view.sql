USE Aviation_Pricing_DW;
GO

CREATE OR ALTER VIEW dbo.vw_Fact_Tickets_Summary AS
SELECT
    RpYear,
    RpMonth,
    ISNULL(RpCarrier, 'UNK')      AS Airline_Code,
    Route_Key,
    Apt_1                         AS Origin_Apt,
    Apt_2                         AS Dest_Apt,
    ISNULL(PurWinGrp, 'Unknown')  AS Purchase_Window,
    CouponSeg,
    COUNT(*)                      AS Total_Tickets,
    SUM(NumPax)                   AS Total_Passengers,
    ROUND(SUM(TotalAmt), 2)       AS Total_Revenue,
    ROUND(SUM(TaxAmt), 2)         AS Total_Taxes,
    ROUND(SUM(BaseFare), 2)       AS Total_Base_Fare,
    ROUND(AVG(FarePerPax), 2)     AS Avg_Fare_Per_Pax,
    ROUND(AVG(Coupon_SegDist_1), 2) AS Avg_Distance
FROM dbo.Fact_Tickets_Raw
WHERE Route_Key IS NOT NULL
GROUP BY
    RpYear,
    RpMonth,
    ISNULL(RpCarrier, 'UNK'),
    Route_Key,
    Apt_1,
    Apt_2,
    ISNULL(PurWinGrp, 'Unknown'),
    CouponSeg;
GO

-- التأكد من حجم الجدول الملخص الجديد
SELECT COUNT(*) AS Summary_Rows FROM dbo.vw_Fact_Tickets_Summary;
GO