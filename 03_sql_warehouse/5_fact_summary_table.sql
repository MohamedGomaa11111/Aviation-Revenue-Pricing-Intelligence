USE Aviation_Pricing_DW;
GO

-- تحويل الـ View إلى جدول فعلي جاهز وسريع لـ Power BI
SELECT *
INTO dbo.Fact_Tickets_Summary
FROM dbo.vw_Fact_Tickets_Summary;
GO