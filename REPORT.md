# Həftə 3 Hesabatı — Ulduz Sxemi və Analitik SQL

**Tələbə:** Elmar Zeynalov · **Tələbə ID:** `M2026201218` (generator ID: `2026201218`) · **Qrup:** M656a  
**Mühit:** PostgreSQL 16 (Docker `postgres:16-alpine`), Python 3.12.7 (`SQLAlchemy 2.1.10`, `psycopg 3.3.10`, `sqlfluff 4.6.0`)

## 1. Domenin Təhlili və Fakt Dənəvərliyi
`python gen_w3.py 2026201218` nəticəsində mənə düşən biznes domeni **`fitnes`** (üzv, məşq, ziyarət), filiallar isə **`Nəsimi`**, **`Yasamal`** və **`Xətai`** oldu. Fitnes klub şəbəkəsində `800` qeydiyyatlı üzv (`standart` və ya `premium` planla) `3` filialda `300` fərqli məşq proqramında (`A`–`D` kateqoriyaları) iştirak edir. 2026-cı ilin `1 yanvar – 28 noyabr` aralığında `25,000` ziyarət əməliyyatı baş verir və dövr ərzində `58` üzvlük (filial/plan) dəyişikliyi qeydə alınır. Biznes məqsədi filiallar üzrə aylıq gəliri, ən gəlirli məşqləri, aylıq artım dinamikasını və üzvlərin filial dəyişikliklərinin tarixi maliyyə təsirini dəqiq ölçməkdir.

- **Fakt cədvəlinin dənəvərliyi (Grain):** `fact_visits` cədvəlində hər bir sətir müəyyən tarixdə, konkret filialda bir üzvün seçilmiş məşq üzrə qeydə alınmış bir ziyarət əməliyyatını (`event_id`) təmsil edir.

## 2. Ulduz Sxemi (`schema.sql`) və Cədvəl Sətir Sayları
Ulduz sxeminin şəkli: ![Fitnes Klubu Ulduz Sxemi](star_schema.jpg)

Kodla ekvivalenti (Mermaid `erDiagram`):

```mermaid
erDiagram
    dim_date ||--o{ fact_visits : "date_key"
    dim_branch ||--o{ fact_visits : "branch_sk"
    dim_item ||--o{ fact_visits : "item_sk"
    dim_person ||--o{ fact_visits : "person_sk"

    dim_date {
        int date_key PK
        date full_date UK
        smallint year
        smallint quarter
        smallint month
        varchar month_name
        smallint day
        smallint day_of_week
        boolean is_weekend
    }
    dim_branch {
        serial branch_sk PK
        varchar branch_name UK
    }
    dim_item {
        serial item_sk PK
        int item_id UK
        varchar title
        char category
        numeric unit_price
    }
    dim_person {
        serial person_sk PK
        int person_id
        varchar name
        varchar branch
        varchar plan
        date valid_from
        date valid_to
        boolean is_current
    }
    fact_visits {
        serial visit_sk PK
        int event_id UK
        int date_key FK
        int person_sk FK
        int item_sk FK
        int branch_sk FK
        int quantity
        numeric unit_price
        numeric revenue
    }
```

| Cədvəl | İlkin yükləmə (`load_data.py`) | SCD2 sonrası (`apply_scd2.py`) |
|---|---:|---:|
| `dim_date` (`2026-01-01` .. `2026-11-28`) | `332` | `332` |
| `dim_branch` (`Nəsimi`, `Xətai`, `Yasamal`) | `3` | `3` |
| `dim_item` | `300` | `300` |
| `dim_person` | `800` | **`849`** (`+49` yeni versiya) |
| `fact_visits` | `25,000` | `25,000` (`416` sətir tarixi `person_sk`-yə bağlandı) |

## 3. SCD Type 2 Tətbiqi (`queries/01_scd2_top_changed_member.sql`)
`58` xam dəyişiklikdən `1`-i eyni günə düşən təkrar (`üzv_448`, `2026-11-01` — son hal saxlanıldı), `8`-i isə faktiki filial/plan dəyişikliyi olmayan (`no-op`) sətir idi; nəticədə **`49` yeni SCD2 versiyası** yaradıldı. Ən çox versiyası (`3` versiya) olan `2` üzv (`üzv_128` və `üzv_349`):

| `person_sk` | `person_id` | `name` | `branch` | `plan` | `valid_from` | `valid_to` | `is_current` |
|---:|---:|---|---|---|---|---|---|
| 128 | 128 | üzv_128 | Nəsimi | premium | 2026-01-01 | 2026-05-31 | `false` |
| 801 | 128 | üzv_128 | Xətai | premium | 2026-06-01 | 2026-08-31 | `false` |
| 819 | 128 | üzv_128 | Nəsimi | standart | 2026-09-01 | 9999-12-31 | `true` |
| 349 | 349 | üzv_349 | Xətai | standart | 2026-01-01 | 2026-05-31 | `false` |
| 804 | 349 | üzv_349 | Xətai | premium | 2026-06-01 | 2026-07-31 | `false` |
| 816 | 349 | üzv_349 | Nəsimi | premium | 2026-08-01 | 9999-12-31 | `true` |

## 4. Analitik Sorğuların Nəticələri (`queries/02` – `07`)
- **5(a) Filial üzrə aylıq ziyarət və gəlir (`02_monthly_branch_revenue_cte.sql`, 33 sətir, `25.32 ms`):**
  İlk sətirlər: `Nəsimi 2026-01`: `733` ziyarət, `37,857.40`; `2026-02`: `767` ziyarət, `38,920.65`; `2026-03`: `771` ziyarət, `40,362.61`; `2026-05`: `774` ziyarət, `41,381.48`.
- **5(b) Hər ayın top-3 məşqi (`03_top3_items_per_month.sql`, 33 sətir, `34.64 ms` — ən yavaş sorğu):**
  **`DENSE_RANK()` seçimi:** Eyni gəlirə malik iki məşq 2-ci yeri bölüşərsə, `RANK()` 3-cü pilləni buraxır (`1, 2, 2, 4`), `DENSE_RANK()` isə 3-cü fərqli gəlir səviyyəsini qoruyur (`1, 2, 2, 3`). İlk sətirlər: Ay 1 — `#1 məşq_280 (1,379.88)`, `#2 məşq_286 (1,260.48)`, `#3 məşq_215 (1,250.52)`; Ay 2 — `#1 məşq_77 (1,357.92)`.
- **5(c) Filial üzrə aylıq artım faizi (`04_monthly_branch_growth_lag.sql`, 33 sətir, `17.52 ms`):**
  İlk sətirlər (`Nəsimi`): Ay 1 `NULL`, Ay 2 `+2.81%`, Ay 3 `+3.70%`, Ay 4 `-3.62%`, Ay 5 `+6.37%`, Ay 7 `-13.34%`, Ay 8 `+9.81%`.
- **5(d) Heç vaxt istifadə olunmamış məşqlər (`05_unused_items_antijoin.sql`, `7.69 ms`):**
  **`0` sətir** — `300` məşqin hamısı ən azı bir dəfə seçilib (`25,000` təsadüfi seçimdə bir elementin heç düşməmə ehtimalı $(299/300)^{25000} \approx 10^{-37}$).
- **5(e) Üzv filialı üzrə gəlir — SCD 2 vs SCD 1 (`06_scd2_vs_scd1_branch_revenue.sql`, `26.58 ms`):**

| Filial | SCD 2 gəliri (tarixi) | SCD 1 gəliri (cari) | Fərq (`SCD2 - SCD1`) |
|---|---:|---:|---:|
| **Nəsimi** | 418,102.49 | 423,288.40 | **`-5,185.91`** |
| **Xətai** | 434,923.92 | 426,980.44 | **`+7,943.48`** |
| **Yasamal** | 456,464.61 | 459,222.18 | **`-2,757.57`** |
| **Cəmi** | **1,309,491.02** | **1,309,491.02** | **`0.00`** |

- **5(f) `EXPLAIN (ANALYZE, BUFFERS)` indeksdən əvvəl və sonra (`07_explain_analyze_index.sql`):**
  Covering indeks `CREATE INDEX idx_fact_visits_date_item_cov ON fact_visits (date_key, item_sk) INCLUDE (revenue, visit_sk)` yaradıldıqdan və `VACUUM ANALYZE` icra edildikdən sonra:
  - **Tam cədvəl sorğusu (`03_top3_items_per_month`, 100% sətir):** PostgreSQL planlayıcısı qəsdən `Seq Scan on fact_visits` (`238` buffer, `30.14 ms` vs `34.27 ms`) saxladı, çünki bütün `25,000` sətir oxunduqda ardıcıl oxuma B-Tree indeksindən ucuzdur.
  - **Selektiv Noyabr sorğusu (`date_key BETWEEN 20261101 AND 20261128`, `2,243` sətir):** İndeksdən əvvəl `Seq Scan` (`238` buffer, `4.728 ms`) → indeksdən sonra **`Index Only Scan`** (`Heap Fetches: 0`, yalnız **`14` buffer** — **`17×` az I/O**, **`2.171 ms`** — **`2.18×` sürətlənmə**).

## 5. SQL Injection Nümayişi (`src/sql_injection_demo.py`)
Yalnız lokal Docker PostgreSQL bazasında test edildi:
- Normal giriş (`'Nəsimi'`): hər iki funksiya yalnız `('Nəsimi', 8261, 428578.62)` qaytardı.
- Injection girişi (`"' OR '1'='1"`): sətir birləşdirən zəif funksiya **`WHERE` filtrini sındıraraq bütün 3 filialın məlumatlarını sızdırdı**; SQLAlchemy parametrli (`:branch_name`) funksiya isə girişi adi mətn kimi qəbul edib **`[]` (0 sətir)** qaytardı.

## 6. Sınanılmış Maraqlı Məsləhətlər
- **Mermaid `erDiagram`:** Əl ilə çəkilmiş ulduz sxemi ilə yanaşı sxemin mətn versiyası Git-də saxlanıldı.
- **`generate_series` ilə `dim_date`:** Bütün `332` tarix Python dövrü olmadan tək bir parametrli `INSERT ... SELECT` sorğusu ilə dolduruldu.
- **`sqlfluff lint --dialect postgres queries/`:** İlkin yoxlamada aşkarlanan `19` üslub/sətir uzunluğu pozuntusu düzəldildi və bütün `7` SQL faylı `0` xəta ilə keçdi.
- **SCD 1 vs SCD 2 rəhbərlik baxışı (Maraqlı sual):** Tarixi filial performansını və bonuslarını qiymətləndirən əməliyyat/maliyyə rəhbəri üçün **SCD 2** (`Xətai`-nin köçməmişdən əvvəlki `+7,943.48` əməyini qoruyur), hazırkı aktiv müştəri portfelinin ümumi dəyərini planlayan CRM/marketinq rəhbəri üçün isə **SCD 1** düzgündür.
