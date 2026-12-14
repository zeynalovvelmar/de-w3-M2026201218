-- Tapşırıq 5(a): Filial üzrə aylıq ziyarət (hadisə) sayı və gəlir (CTE ilə)
WITH monthly_branch_sales AS (
    SELECT
        b.branch_name,
        d.year,
        d.month,
        COUNT(f.visit_sk) AS visit_count,
        SUM(f.quantity) AS total_quantity,
        SUM(f.revenue) AS total_revenue
    FROM fact_visits AS f
    INNER JOIN dim_branch AS b
        ON f.branch_sk = b.branch_sk
    INNER JOIN dim_date AS d
        ON f.date_key = d.date_key
    GROUP BY b.branch_name, d.year, d.month
)

SELECT
    branch_name,
    year,
    month,
    visit_count,
    total_quantity,
    total_revenue
FROM monthly_branch_sales
ORDER BY branch_name, year, month;
