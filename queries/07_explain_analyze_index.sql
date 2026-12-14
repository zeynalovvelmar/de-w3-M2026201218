-- Tapşırıq 5(f): Ən yavaş sorğu (03_top3_items_per_month.sql) və selektiv aylıq
-- sorğu üçün indeksdən əvvəl və sonra EXPLAIN (ANALYZE, BUFFERS) müqayisəsi

DROP INDEX IF EXISTS idx_fact_visits_date_item_cov;
ANALYZE fact_visits;

-- A1) Tam cədvəl (100% sətir) — İndeksdən ƏVVƏL:
EXPLAIN (ANALYZE, BUFFERS)
WITH monthly_item_rev AS (
    SELECT
        d.month,
        i.item_id,
        i.title,
        SUM(f.revenue) AS total_revenue,
        COUNT(f.visit_sk) AS visit_count
    FROM fact_visits AS f
    INNER JOIN dim_date AS d ON f.date_key = d.date_key
    INNER JOIN dim_item AS i ON f.item_sk = i.item_sk
    GROUP BY d.month, i.item_id, i.title
),

ranked AS (
    SELECT
        month,
        item_id,
        title,
        visit_count,
        total_revenue,
        DENSE_RANK() OVER (PARTITION BY month ORDER BY total_revenue DESC) AS rn
    FROM monthly_item_rev
)

SELECT
    month,
    rn,
    item_id,
    title,
    visit_count,
    total_revenue
FROM ranked
WHERE rn <= 3
ORDER BY month, rn, item_id;

-- B1) Selektiv filtr (yalnız Noyabr 2026) — İndeksdən ƏVVƏL:
EXPLAIN (ANALYZE, BUFFERS)
SELECT
    i.item_id,
    i.title,
    COUNT(f.visit_sk) AS visit_count,
    SUM(f.revenue) AS total_revenue
FROM fact_visits AS f
INNER JOIN dim_item AS i ON f.item_sk = i.item_sk
WHERE f.date_key BETWEEN 20261101 AND 20261128
GROUP BY i.item_id, i.title
ORDER BY total_revenue DESC
LIMIT 3;

-- Covering (INCLUDE) indeks yaradılması:
CREATE INDEX idx_fact_visits_date_item_cov
ON fact_visits (date_key, item_sk)
INCLUDE (revenue, visit_sk);
VACUUM ANALYZE fact_visits;

-- A2) Tam cədvəl (100% sətir) — İndeksdən SONRA:
EXPLAIN (ANALYZE, BUFFERS)
WITH monthly_item_rev AS (
    SELECT
        d.month,
        i.item_id,
        i.title,
        SUM(f.revenue) AS total_revenue,
        COUNT(f.visit_sk) AS visit_count
    FROM fact_visits AS f
    INNER JOIN dim_date AS d ON f.date_key = d.date_key
    INNER JOIN dim_item AS i ON f.item_sk = i.item_sk
    GROUP BY d.month, i.item_id, i.title
),

ranked AS (
    SELECT
        month,
        item_id,
        title,
        visit_count,
        total_revenue,
        DENSE_RANK() OVER (PARTITION BY month ORDER BY total_revenue DESC) AS rn
    FROM monthly_item_rev
)

SELECT
    month,
    rn,
    item_id,
    title,
    visit_count,
    total_revenue
FROM ranked
WHERE rn <= 3
ORDER BY month, rn, item_id;

-- B2) Selektiv filtr (yalnız Noyabr 2026) — İndeksdən SONRA:
EXPLAIN (ANALYZE, BUFFERS)
SELECT
    i.item_id,
    i.title,
    COUNT(f.visit_sk) AS visit_count,
    SUM(f.revenue) AS total_revenue
FROM fact_visits AS f
INNER JOIN dim_item AS i ON f.item_sk = i.item_sk
WHERE f.date_key BETWEEN 20261101 AND 20261128
GROUP BY i.item_id, i.title
ORDER BY total_revenue DESC
LIMIT 3;
