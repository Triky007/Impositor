"""
Configuración de SQLite para Impositor.
"""
import sqlite3
import os
import json
from typing import Optional
from utils.logger import log_info, log_error

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "impositor.db")


def get_connection() -> sqlite3.Connection:
    """Obtiene una conexión a SQLite con row_factory para dict-like access."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_database():
    """Crea las tablas si no existen."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
    CREATE TABLE IF NOT EXISTS schemes (
        id              TEXT PRIMARY KEY,
        name            TEXT NOT NULL UNIQUE,
        xmf             TEXT,
        rows            INTEGER NOT NULL,
        cols            INTEGER NOT NULL,
        pages_per_sheet INTEGER NOT NULL,
        layout          TEXT,
        page_layout     TEXT NOT NULL,
        page_rotations  TEXT,
        layout_rotated  INTEGER DEFAULT 0,
        work_style      TEXT DEFAULT 'SheetWork',
        auto            INTEGER DEFAULT 1,
        description     TEXT DEFAULT '',
        config          TEXT NOT NULL,
        created_at      TEXT NOT NULL,
        updated_at      TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS machines (
        id                      TEXT PRIMARY KEY,
        name                    TEXT NOT NULL,
        type                    TEXT DEFAULT 'Offset',
        print_units             INTEGER DEFAULT 4,
        max_sheet_width         REAL,
        max_sheet_height        REAL,
        min_sheet_width         REAL,
        min_sheet_height        REAL,
        sheets_per_hour         INTEGER DEFAULT 10000,
        setup_time              INTEGER DEFAULT 15,
        hourly_cost             REAL DEFAULT 80.0,
        maculatura              INTEGER DEFAULT 100,
        maculatura_avanzada     INTEGER DEFAULT 0,
        maculatura_base_minima  INTEGER DEFAULT 5,
        maculatura_coef_planchas INTEGER DEFAULT 40,
        maculatura_coef_millar  INTEGER DEFAULT 5,
        cfa_percentage          REAL DEFAULT 0,
        created_at              TEXT NOT NULL,
        updated_at              TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS papers (
        id              TEXT PRIMARY KEY,
        name            TEXT NOT NULL,
        width           REAL NOT NULL,
        height          REAL NOT NULL,
        grammage        INTEGER,
        price_per_1000  REAL DEFAULT 0,
        created_at      TEXT NOT NULL,
        updated_at      TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS imposition_jobs (
        id              TEXT PRIMARY KEY,
        name            TEXT,
        created_at      TEXT NOT NULL,
        num_pages       INTEGER NOT NULL,
        copies          INTEGER DEFAULT 1,
        page_width      REAL NOT NULL,
        page_height     REAL NOT NULL,
        sheet_width     REAL NOT NULL,
        sheet_height    REAL NOT NULL,
        front_colors    INTEGER DEFAULT 4,
        back_colors     INTEGER DEFAULT 4,
        binding_type    TEXT DEFAULT 'gathering',
        machine_id      TEXT,
        paper_id        TEXT,
        result_json     TEXT,
        source_pdf_path TEXT,
        FOREIGN KEY (machine_id) REFERENCES machines(id),
        FOREIGN KEY (paper_id) REFERENCES papers(id)
    );

    CREATE TABLE IF NOT EXISTS generated_pdfs (
        id              TEXT PRIMARY KEY,
        job_id          TEXT NOT NULL,
        filename        TEXT NOT NULL,
        file_path       TEXT NOT NULL,
        side            TEXT,
        work_style      TEXT,
        created_at      TEXT NOT NULL,
        FOREIGN KEY (job_id) REFERENCES imposition_jobs(id)
    );
    """)

    conn.commit()
    conn.close()
    log_info("✅ Base de datos SQLite inicializada correctamente")


def row_to_dict(row: sqlite3.Row) -> dict:
    """Convierte una Row de SQLite a dict, parseando campos JSON."""
    if row is None:
        return None
    d = dict(row)
    # Parse JSON fields
    for key in ("page_layout", "page_rotations", "config"):
        if key in d and d[key] is not None:
            try:
                d[key] = json.loads(d[key])
            except (json.JSONDecodeError, TypeError):
                pass
    # Convert SQLite integers to booleans
    for key in ("layout_rotated", "auto", "maculatura_avanzada"):
        if key in d and d[key] is not None:
            d[key] = bool(d[key])
    return d
