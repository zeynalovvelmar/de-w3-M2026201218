-- Tapşırıq 5(e): Üzv filialı üzrə gəlir — SCD2 (tarixi) vs SCD1 (cari) fərqi
WITH scd2_rev AS (
    SELECT
        p.branch AS branch_name,
        SUM(f.revenue) AS scd2_revenue
    FROM fact_visits AS f
    INNER JOIN dim_person AS p
        ON f.person_sk = p.person_sk
    GROUP BY p.branch
),

scd1_rev AS (
    SELECT
        p_curr.branch AS branch_name,
        SUM(f.revenue) AS scd1_revenue
    FROM fact_visits AS f
    INNER JOIN dim_person AS p_hist
        ON f.person_sk = p_hist.person_sk
    INNER JOIN dim_person AS p_curr
        ON
            p_hist.person_id = p_curr.person_id
            AND p_curr.is_current = TRUE
    GROUP BY p_curr.branch
)

SELECT
    s2.scd2_revenue,
    s1.scd1_revenue,
    COALESCE(s2.branch_name, s1.branch_name) AS branch_name,
    ROUND(s2.scd2_revenue - s1.scd1_revenue, 2) AS diff_scd2_minus_scd1
FROM scd2_rev AS s2
FULL OUTER JOIN scd1_rev AS s1
    ON s2.branch_name = s1.branch_name
ORDER BY branch_name;
