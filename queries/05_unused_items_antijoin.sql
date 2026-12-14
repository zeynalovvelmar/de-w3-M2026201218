-- Tapşırıq 5(d): Heç vaxt istifadə olunmamış məşqlər (LEFT JOIN anti-join)
SELECT
    i.item_sk,
    i.item_id,
    i.title,
    i.category,
    i.unit_price
FROM dim_item AS i
LEFT JOIN fact_visits AS f
    ON i.item_sk = f.item_sk
WHERE f.item_sk IS NULL
ORDER BY i.item_id;
