"""Həftə 3 — Tapşırıq 6: Lokal test bazasında SQL Injection nümayişi və parametrli düzəliş."""

import os
from sqlalchemy import create_engine, text

DB_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://elmar:elmar123@localhost:5433/fitness_dwh",
)


def search_branch_unsafe(conn, branch_input: str) -> list[tuple]:
    """ZƏİF (təhlükəli) üsul: istifadəçi girişini SQL sətrinə birbaşa birləşdirir."""
    raw_sql = (
        "SELECT b.branch_name, COUNT(f.visit_sk) AS visits, SUM(f.revenue) AS revenue "
        "FROM fact_visits AS f "
        "JOIN dim_branch AS b ON f.branch_sk = b.branch_sk "
        f"WHERE b.branch_name = '{branch_input}' "
        "GROUP BY b.branch_name ORDER BY b.branch_name"
    )
    return conn.execute(text(raw_sql)).fetchall()


def search_branch_safe(conn, branch_input: str) -> list[tuple]:
    """TƏHLÜKƏSİZ üsul: SQLAlchemy parametrli (bound parameter) sorğu."""
    stmt = text("""
        SELECT b.branch_name, COUNT(f.visit_sk) AS visits, SUM(f.revenue) AS revenue
        FROM fact_visits AS f
        JOIN dim_branch AS b ON f.branch_sk = b.branch_sk
        WHERE b.branch_name = :branch_name
        GROUP BY b.branch_name
        ORDER BY b.branch_name
    """)
    return conn.execute(stmt, {"branch_name": branch_input}).fetchall()


def main() -> None:
    engine = create_engine(DB_URL)
    normal_input = "Nəsimi"
    injection_payload = "' OR '1'='1"

    with engine.connect() as conn:
        print("=== 1. NORMAL GİRİŞ: 'Nəsimi' ===")
        print("  Zəif funksiya:      ", search_branch_unsafe(conn, normal_input))
        print("  Təhlükəsiz funksiya:", search_branch_safe(conn, normal_input))

        print(f"\n=== 2. SQL INJECTION GİRİŞİ: {injection_payload!r} ===")
        unsafe_res = search_branch_unsafe(conn, injection_payload)
        safe_res = search_branch_safe(conn, injection_payload)
        print(f"  Zəif funksiya ({len(unsafe_res)} filial sızdı!):", unsafe_res)
        print(f"  Təhlükəsiz funksiya ({len(safe_res)} sətir — bloklandı):", safe_res)


if __name__ == "__main__":
    main()
