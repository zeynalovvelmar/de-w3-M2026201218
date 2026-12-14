"""Həftə 3 — Tapşırıq 4: dim_person cədvəlinə SCD Type 2 tətbiqi və fact_visits sinxronizasiyası."""

import csv
import os
from pathlib import Path
from sqlalchemy import create_engine, text

DB_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://elmar:elmar123@localhost:5433/fitness_dwh",
)
CHANGES_PATH = Path("fitnes_changes_2026201218.csv")


def load_deduped_changes(path: Path) -> tuple[list[dict], int, int]:
    """Dəyişiklikləri xronoloji sıralayır; eyni gün/eyni üzv üçün son halı saxlayır."""
    with path.open("r", encoding="utf-8", newline="") as f:
        raw_rows = list(csv.DictReader(f))

    by_key: dict[tuple[int, str], dict] = {}
    same_day_overwrites = 0
    for r in raw_rows:
        key = (int(r["person_id"]), r["changed_at"])
        if key in by_key:
            same_day_overwrites += 1
        by_key[key] = {
            "person_id": int(r["person_id"]),
            "new_branch": r["new_branch"],
            "new_plan": r["new_plan"],
            "changed_at": r["changed_at"],
        }

    ordered = sorted(by_key.values(), key=lambda x: (x["changed_at"], x["person_id"]))
    return ordered, len(raw_rows), same_day_overwrites


def main() -> None:
    changes, raw_count, same_day_overwrites = load_deduped_changes(CHANGES_PATH)
    engine = create_engine(DB_URL)

    applied = 0
    noop_skipped = 0

    with engine.begin() as conn:
        for ch in changes:
            cur = conn.execute(
                text("""
                    SELECT person_sk, name, branch, plan
                    FROM dim_person
                    WHERE person_id = :person_id AND is_current = TRUE
                """),
                {"person_id": ch["person_id"]},
            ).mappings().one()

            # Faktiki atribut dəyişməyibsə artıq versiya yaratma
            if cur["branch"] == ch["new_branch"] and cur["plan"] == ch["new_plan"]:
                noop_skipped += 1
                continue

            conn.execute(
                text("""
                    UPDATE dim_person
                    SET valid_to = (CAST(:changed_at AS DATE) - INTERVAL '1 day')::DATE,
                        is_current = FALSE
                    WHERE person_sk = :person_sk
                """),
                {"changed_at": ch["changed_at"], "person_sk": cur["person_sk"]},
            )

            conn.execute(
                text("""
                    INSERT INTO dim_person (
                        person_id, name, branch, plan, valid_from, valid_to, is_current
                    )
                    VALUES (
                        :person_id, :name, :branch, :plan,
                        CAST(:valid_from AS DATE), DATE '9999-12-31', TRUE
                    )
                """),
                {
                    "person_id": ch["person_id"],
                    "name": cur["name"],
                    "branch": ch["new_branch"],
                    "plan": ch["new_plan"],
                    "valid_from": ch["changed_at"],
                },
            )
            applied += 1

        # fact_visits.person_sk açarını ziyarət tarixində qüvvədə olan versiyaya bağla
        remapped = conn.execute(
            text("""
                UPDATE fact_visits AS f
                SET person_sk = p_hist.person_sk
                FROM dim_date AS d,
                     dim_person AS p_old,
                     dim_person AS p_hist
                WHERE f.date_key = d.date_key
                  AND f.person_sk = p_old.person_sk
                  AND p_hist.person_id = p_old.person_id
                  AND d.full_date BETWEEN p_hist.valid_from AND p_hist.valid_to
                  AND f.person_sk <> p_hist.person_sk
            """)
        ).rowcount

        total_versions = conn.execute(text("SELECT COUNT(*) FROM dim_person")).scalar_one()

    print("=== SCD TYPE 2 TƏTBİQ OLUNDU ===")
    print(f"Xam dəyişiklik sətri:         {raw_count}")
    print(f"Eyni gün təkrarlanan (birl.): {same_day_overwrites}")
    print(f"Dəyişməyən (no-op) ötürüldü:  {noop_skipped}")
    print(f"Yeni SCD2 versiya yaradıldı:  {applied}")
    print(f"dim_person yekun sətir sayı:  {total_versions}")
    print(f"fact_visits yenilənən sətir:  {remapped}")


if __name__ == "__main__":
    main()
