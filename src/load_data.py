"""Həftə 3 — Tapşırıq 3: Python + SQLAlchemy ilə parametrli yükləmə və dim_date."""

import csv
import os
from pathlib import Path
from sqlalchemy import create_engine, text

DB_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://elmar:elmar123@localhost:5433/fitness_dwh",
)
SCHEMA_PATH = Path("schema.sql")
PREFIX = "fitnes"
SID = "2026201218"


def read_csv_rows(name: str) -> list[dict]:
    path = Path(f"{PREFIX}_{name}_{SID}.csv")
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    engine = create_engine(DB_URL)
    people = read_csv_rows("people")
    items = read_csv_rows("items")
    events = read_csv_rows("events")

    min_date = min(r["event_date"] for r in events)
    max_date = max(r["event_date"] for r in events)
    branches = sorted({r["branch"] for r in people} | {r["branch"] for r in events})

    with engine.begin() as conn:
        # 1. DDL icrası
        conn.execute(text(SCHEMA_PATH.read_text(encoding="utf-8")))

        # 2. dim_date — bir INSERT ... SELECT + generate_series sorğusu (parametrli)
        conn.execute(
            text("""
                INSERT INTO dim_date (
                    date_key, full_date, year, quarter, month,
                    month_name, day, day_of_week, is_weekend
                )
                SELECT
                    CAST(TO_CHAR(d, 'YYYYMMDD') AS INTEGER),
                    d::DATE,
                    EXTRACT(YEAR FROM d)::SMALLINT,
                    EXTRACT(QUARTER FROM d)::SMALLINT,
                    EXTRACT(MONTH FROM d)::SMALLINT,
                    TRIM(TO_CHAR(d, 'Month')),
                    EXTRACT(DAY FROM d)::SMALLINT,
                    EXTRACT(ISODOW FROM d)::SMALLINT,
                    EXTRACT(ISODOW FROM d) IN (6, 7)
                FROM generate_series(
                    CAST(:min_date AS DATE),
                    CAST(:max_date AS DATE),
                    INTERVAL '1 day'
                ) AS d
            """),
            {"min_date": min_date, "max_date": max_date},
        )

        # 3. dim_branch
        conn.execute(
            text("INSERT INTO dim_branch (branch_name) VALUES (:branch_name)"),
            [{"branch_name": b} for b in branches],
        )

        # 4. dim_item
        conn.execute(
            text("""
                INSERT INTO dim_item (item_id, title, category, unit_price)
                VALUES (:item_id, :title, :category, :price)
            """),
            [
                {
                    "item_id": int(r["item_id"]),
                    "title": r["title"],
                    "category": r["category"],
                    "price": float(r["price"]),
                }
                for r in items
            ],
        )

        # 5. dim_person (ilkin versiyalar: 2026-01-01 .. 9999-12-31)
        conn.execute(
            text("""
                INSERT INTO dim_person (
                    person_id, name, branch, plan, valid_from, valid_to, is_current
                )
                VALUES (
                    :person_id, :name, :branch, :plan,
                    CAST(:valid_from AS DATE), CAST(:valid_to AS DATE), TRUE
                )
            """),
            [
                {
                    "person_id": int(r["person_id"]),
                    "name": r["name"],
                    "branch": r["branch"],
                    "plan": r["plan"],
                    "valid_from": min_date,
                    "valid_to": "9999-12-31",
                }
                for r in people
            ],
        )

        # Lookup xəritələri (natural açar -> surroqat açar)
        branch_map = dict(conn.execute(text("SELECT branch_name, branch_sk FROM dim_branch")).all())
        item_map = {
            row[0]: (row[1], float(row[2]))
            for row in conn.execute(text("SELECT item_id, item_sk, unit_price FROM dim_item")).all()
        }
        person_map = dict(
            conn.execute(
                text("SELECT person_id, person_sk FROM dim_person WHERE is_current = TRUE")
            ).all()
        )

        # 6. fact_visits (parametrli toplu yükləmə)
        fact_rows = []
        for r in events:
            item_sk, unit_price = item_map[int(r["item_id"])]
            qty = int(r["quantity"])
            fact_rows.append({
                "event_id": int(r["event_id"]),
                "date_key": int(r["event_date"].replace("-", "")),
                "person_sk": person_map[int(r["person_id"])],
                "item_sk": item_sk,
                "branch_sk": branch_map[r["branch"]],
                "quantity": qty,
                "unit_price": unit_price,
                "revenue": round(qty * unit_price, 2),
            })

        conn.execute(
            text("""
                INSERT INTO fact_visits (
                    event_id, date_key, person_sk, item_sk, branch_sk,
                    quantity, unit_price, revenue
                )
                VALUES (
                    :event_id, :date_key, :person_sk, :item_sk, :branch_sk,
                    :quantity, :unit_price, :revenue
                )
            """),
            fact_rows,
        )

        print("=== YÜKLƏMƏ TAMAMLANDI (SƏTİR SAYLARI) ===")
        for tbl in ["dim_date", "dim_branch", "dim_item", "dim_person", "fact_visits"]:
            cnt = conn.execute(text(f"SELECT COUNT(*) FROM {tbl}")).scalar_one()
            print(f"  {tbl:<14}: {cnt:,}")


if __name__ == "__main__":
    main()
