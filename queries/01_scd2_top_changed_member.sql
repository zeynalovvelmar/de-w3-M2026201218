-- Tapşırıq 4: Ən çox dəyişiklik (versiya) olan üzvün bütün SCD Type 2 versiyaları
WITH version_counts AS (
    SELECT
        person_id,
        COUNT(*) AS version_count
    FROM dim_person
    GROUP BY person_id
),
max_versions AS (
    SELECT MAX(version_count) AS max_cnt
    FROM version_counts
)
SELECT
    p.person_sk,
    p.person_id,
    p.name,
    p.branch,
    p.plan,
    p.valid_from,
    p.valid_to,
    p.is_current
FROM dim_person AS p
INNER JOIN version_counts AS vc
    ON p.person_id = vc.person_id
INNER JOIN max_versions AS mv
    ON vc.version_count = mv.max_cnt
ORDER BY p.person_id, p.valid_from;
