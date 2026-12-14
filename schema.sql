-- Həftə 3 — Fitnes Klubu Ulduz Sxemi (PostgreSQL DDL)
-- Tələbə: Elmar Zeynalov (M2026201218)

DROP TABLE IF EXISTS fact_visits CASCADE;
DROP TABLE IF EXISTS dim_person CASCADE;
DROP TABLE IF EXISTS dim_item CASCADE;
DROP TABLE IF EXISTS dim_branch CASCADE;
DROP TABLE IF EXISTS dim_date CASCADE;

CREATE TABLE dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    year SMALLINT NOT NULL,
    quarter SMALLINT NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month SMALLINT NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name VARCHAR(16) NOT NULL,
    day SMALLINT NOT NULL CHECK (day BETWEEN 1 AND 31),
    day_of_week SMALLINT NOT NULL CHECK (day_of_week BETWEEN 1 AND 7),
    is_weekend BOOLEAN NOT NULL
);

CREATE TABLE dim_branch (
    branch_sk SERIAL PRIMARY KEY,
    branch_name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE dim_item (
    item_sk SERIAL PRIMARY KEY,
    item_id INTEGER NOT NULL UNIQUE,
    title VARCHAR(100) NOT NULL,
    category CHAR(1) NOT NULL CHECK (category IN ('A', 'B', 'C', 'D')),
    unit_price NUMERIC(10, 2) NOT NULL CHECK (unit_price > 0)
);

CREATE TABLE dim_person (
    person_sk SERIAL PRIMARY KEY,
    person_id INTEGER NOT NULL,
    name VARCHAR(100) NOT NULL,
    branch VARCHAR(50) NOT NULL,
    plan VARCHAR(20) NOT NULL CHECK (plan IN ('standart', 'premium')),
    valid_from DATE NOT NULL,
    valid_to DATE NOT NULL,
    is_current BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT chk_dim_person_dates CHECK (valid_to >= valid_from),
    CONSTRAINT uq_dim_person_version UNIQUE (person_id, valid_from)
);

CREATE TABLE fact_visits (
    visit_sk SERIAL PRIMARY KEY,
    event_id INTEGER NOT NULL UNIQUE,
    date_key INTEGER NOT NULL REFERENCES dim_date (date_key),
    person_sk INTEGER NOT NULL REFERENCES dim_person (person_sk),
    item_sk INTEGER NOT NULL REFERENCES dim_item (item_sk),
    branch_sk INTEGER NOT NULL REFERENCES dim_branch (branch_sk),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(10, 2) NOT NULL CHECK (unit_price > 0),
    revenue NUMERIC(12, 2) NOT NULL CHECK (revenue > 0)
);
