"""Həftə 3 — Tapşırıq 4 və 5: Analitik SQL sorğularının icrası və vaxt ölçməsi."""

import os
from pathlib import Path
import time
from sqlalchemy import create_engine, text

DB_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://elmar:elmar123@localhost:5433/fitness_dwh",
)
QUERIES_DIR = Path("queries")


def print_table(cols: list[str], rows: list[tuple], limit: int = 10) -> None:
    shown = rows[:limit]
    widths = [len(str(c)) for c in cols]
    for r in shown:
        for i, val in enumerate(r):
            widths[i] = max(widths[i], len(str(val)))
    header = "  ".join(f"{c:<{widths[i]}}" for i, c in enumerate(cols))
    print(header)
    print("-" * len(header))
    for r in shown:
        print("  ".join(f"{str(v):<{widths[i]}}" for i, v in enumerate(r)))
    if len(rows) > limit:
        print(f"... (cəmi {len(rows)} sətirdən ilk {limit}-u göstərilir)")


def main() -> None:
    engine = create_engine(DB_URL)
    sql_files = sorted(
        p for p in QUERIES_DIR.glob("*.sql") if not p.name.startswith("07_")
    )

    with engine.connect() as conn:
        timings = []
        for path in sql_files:
            sql = path.read_text(encoding="utf-8")
            t0 = time.perf_counter()
            res = conn.execute(text(sql))
            cols = list(res.keys())
            rows = res.fetchall()
            elapsed_ms = (time.perf_counter() - t0) * 1000
            timings.append((path.name, elapsed_ms, len(rows)))

            print(f"\n=== {path.name} ({elapsed_ms:.2f} ms, {len(rows)} sətir) ===")
            if rows:
                print_table(cols, rows, limit=10)
            else:
                print("(0 sətir — heç bir uyğun qeyd tapılmadı)")

        print("\n=== SORĞU MÜDDƏTLƏRİ (ƏN YAVAŞDAN ƏN SÜRƏTLİYƏ) ===")
        for name, ms, cnt in sorted(timings, key=lambda x: x[1], reverse=True):
            print(f"  {name:<42} {ms:>7.2f} ms ({cnt} sətir)")


if __name__ == "__main__":
    main()
