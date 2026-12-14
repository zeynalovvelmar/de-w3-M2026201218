-- Tapşırıq 5(b): Hər ayın top-3 məşqi (DENSE_RANK ilə)
WITH monthly_item_rev AS (
    SELECT
        d.month,
        i.item_id,
        i.title,
        i.category,
        SUM(f.revenue) AS total_revenue,
        COUNT(f.visit_sk) AS visit_count
    FROM fact_visits AS f
    INNER JOIN dim_date AS d
        ON f.date_key = d.date_key
    INNER JOIN dim_item AS i
        ON f.item_sk = i.item_sk
    GROUP BY d.month, i.item_id, i.title, i.category
),

ranked_items AS (
    SELECT
        month,
        item_id,
        title,
        category,
        visit_count,
        total_revenue,
        DENSE_RANK() OVER (
            PARTITION BY month
            ORDER BY total_revenue DESC
        ) AS revenue_rank
    FROM monthly_item_rev
)

SELECT
    month,
    revenue_rank,
    item_id,
    title,
    category,
    visit_count,
    total_revenue
FROM ranked_items
WHERE revenue_rank <= 3
ORDER BY month, revenue_rank, item_id;
