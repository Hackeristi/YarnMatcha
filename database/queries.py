import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "yarn.db"

def get_all_yarns():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM yarn").fetchall()
        return [dict(row) for row in rows]

def get_yarn_composition(yarn_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("""
            SELECT fiber.name, composition.percentage, fiber.vegan
            FROM composition
            JOIN fiber ON composition.id_fiber = fiber.id
            WHERE composition.id_yarn = ?
        """, (yarn_id,)).fetchall()
        return [dict(row) for row in rows]

def get_yarns_with_composition():
    yarns = get_all_yarns()

    for yarn in yarns:
        yarn["composition"] = get_yarn_composition(yarn["id"])

    return yarns

def get_yarn_weights():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM yarn_weight").fetchall()
        return [dict(row) for row in rows]

def get_techniques():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM technique").fetchall()
        return [dict(row) for row in rows]

def get_tool_sizes():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("""
            SELECT technique_weight.id_weight, technique.name AS technique,
                   technique_weight.mm_from, technique_weight.mm_to
            FROM technique_weight
            JOIN technique ON technique_weight.id_technique = technique.id
        """).fetchall()
        return [dict(row) for row in rows]

def get_fibers():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM fiber").fetchall()
        return [dict(row) for row in rows]

def get_seasons():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM season").fetchall()
        return [dict(row) for row in rows]

def get_season_fibers():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("""
            SELECT fiber.name AS fiber, season.name AS season
            FROM season_fiber
            JOIN fiber ON season_fiber.id_fiber = fiber.id
            JOIN season ON season_fiber.id_season = season.id
        """).fetchall()
        return [dict(row) for row in rows]

def get_project_types():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM project_type").fetchall()
        return [dict(row) for row in rows]

def get_skill_levels():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM skill_level").fetchall()
        return [dict(row) for row in rows]
