# Qərar Jurnalı (DECISIONS.md) — Həftə 3

**Tələbə:** Elmar Zeynalov (`M2026201218`)

## Qərar 1: Fakt cədvəlinin dənəvərliyi (Grain) — ziyarət əməliyyatı səviyyəsi
- **Seçilən yanaşma:** `fact_visits` cədvəlini ən aşağı atomar səviyyədə — hər sətir = bir ziyarət hadisəsi (`event_id`, `25,000` sətir) kimi modelləşdirmək.
- **Rədd edilən alternativ:** Datanı əvvəlcədən aylıq və ya günlük aqreqasiya olunmuş fakt cədvəlinə (`fact_monthly_branch`) yığmaq.
- **Səbəb (öz datamıza istinadla):** Aqreqasiya olunmuş fakt cədvəli həm top-3 məşq (`5b`), həm də üzvün konkret tarixdə (`2026-06-01`, `2026-08-01` və s.) hansı filialda/planda olduğunu izləyən SCD2 analizini (`5e`, `416` remapped ziyarət) mümkünsüz edərdi. Atomar dənəvərlik bütün analitik sorğulara tam çeviklik verir.

## Qərar 2: Bütün ölçülərdə surroqat açar (`*_sk`) və `dim_date` üçün `YYYYMMDD` açarı
- **Seçilən yanaşma:** `dim_person`, `dim_item`, `dim_branch` üçün `SERIAL` surroqat açarlar (`person_sk`, `item_sk`, `branch_sk`), `dim_date` üçün isə oxunaqlı tam ədəd `date_key` (`YYYYMMDD`, məs. `20261128`) istifadə etmək.
- **Rədd edilən alternativ:** Mənbə sisteminin natural açarlarını (`person_id`, `branch_name` mətni) birbaşa xarici açar kimi istifadə etmək.
- **Səbəb (öz datamıza istinadla):** `dim_person` cədvəlində SCD2 tətbiqindən sonra `person_id` artıq unikal deyil (`800` üzv üçün `849` sətir; `üzv_128` və `üzv_349` hərəsi `3` sətirə malikdir). Surroqat `person_sk` olmadan `fact_visits` tarixi üzv versiyasına `FOREIGN KEY` ilə bağlana bilməzdi; `date_key` tam ədədi isə tarix aralığı filtrində (`BETWEEN 20261101 AND 20261128`) B-Tree indeksinin yığcamlığını artırır.

## Qərar 3: `dim_person` üçün SCD Type 2 seçilməsi (eyni gün və no-op idarəetməsi ilə)
- **Seçilən yanaşma:** `branch` və `plan` dəyişikliklərini `valid_from`, `valid_to`, `is_current` sütunları ilə **SCD Type 2** kimi saxlamaq; eyni günə düşən iki dəyişikliyi (`üzv_448`, `2026-11-01`) son hala birləşdirmək və atributu dəyişməyən `8` `no-op` sətri ötürmək.
- **Rədd edilən alternativlər:** SCD Type 1 (üzərinə yazma) və ya SCD Type 3 (yalnız `previous_branch` sütunu).
- **Səbəb (öz datamıza istinadla):** SCD Type 1 tarixçəni silərək filiallar arası `7,943.48`-lik gəlir sürüşməsini (`Xətai` vs `Nəsimi`/`Yasamal`) gizlədərdi; SCD Type 3 isə `üzv_128` və `üzv_349` kimi 3 versiyası olan üzvlərin tam tarixçəsini saxlaya bilməzdi.
