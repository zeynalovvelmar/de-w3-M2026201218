-- Tapşırıq 5(c): Filial üzrə aylıq gəlir artım faizi (LAG ilə)
WITH monthly_branch AS (
    SELECT
        b.branch_name,
        d.month,
        SUM(f.revenue) AS total_revenue
    FROM fact_visits AS f
    INNER JOIN dim_branch AS b
        ON f.branch_sk = b.branch_sk
    INNER JOIN dim_date AS d
        ON f.date_key = d.date_key
    GROUP BY b.branch_name, d.month
),

with_prev AS (
    SELECT
        branch_name,
        month,
        total_revenue,
        LAG(total_revenue) OVER (
            PARTITION BY branch_name
            ORDER BY month
        ) AS prev_month_revenue
    FROM monthly_branch
)

SELECT
    branch_name,
    month,
    total_revenue,
    prev_month_revenue,
    ROUND(
        (total_revenue - prev_month_revenue)
        / NULLIF(prev_month_revenue, 0)
        * 100.0,
        2
    ) AS growth_pct
FROM with_prev
ORDER BY branch_name, month;
