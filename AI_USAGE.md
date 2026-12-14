# Süni İntellektdən İstifadə (AI_USAGE.md) — Həftə 3

**Tələbə:** Elmar Zeynalov (`M2026201218`)

- **İstifadə olunan alətlər:** Antigravity AI köməkçisi və ChatGPT.
- **Harada istifadə olundu:**
  - Ulduz sxemi DDL-i (`schema.sql`), parametrli SQLAlchemy yükləyicisi (`load_data.py`), SCD Type 2 tətbiqi (`apply_scd2.py`), 7 analitik SQL faylı (`queries/`) və SQL injection demo skriptinin (`sql_injection_demo.py`) yazılması.
  - `REPORT.md` və `DECISIONS.md` fayllarının tərtibatı.
  - `star_schema.jpg` ulduz sxemi vizualının ChatGPT ilə hazırlanması (bütün cədvəl, açar və əlaqələrin `schema.sql`-ə uyğunluğu yoxlanılıb).
- **Necə yoxlanıldı və təsdiqləndi:**
  - Bütün DDL, ETL, SCD2 və SQL sorğuları lokal Docker PostgreSQL 16 bazasında öz `2026201218` (`fitnes`) datam üzərində icra edilib və yoxlanılıb.
  - Bütün 7 SQL faylı `sqlfluff lint --dialect postgres` yoxlamasından `0` xəta ilə keçib.
  - Şifahi müdafiədə istənilən pəncərə funksiyasını (`RANK`/`DENSE_RANK`/`LAG`), `JOIN` və ya SCD2 şərtini yerində dəyişib izah edə bilərəm.
