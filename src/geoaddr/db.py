from geoaddr.config import get_settings
import psycopg
from importlib.resources import files

def migrate() -> None:
    """Run database migrations."""

    scripts = sorted(
        (
            f
            for f in files("geoaddr").joinpath("sql").iterdir()
            if f.name.endswith(".sql")
        ),
        key=lambda f: f.name,
    )

    settings = get_settings()

    with psycopg.connect(settings.conninfo) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS schema_migrations ("
            " name text PRIMARY KEY,"
            " applied_at timestamptz NOT NULL DEFAULT now())"
        )
        applied = {row[0] for row in conn.execute("SELECT name FROM schema_migrations")}
        for script in scripts:
            if script.name in applied:
                continue
            with conn.transaction():
                conn.execute(script.read_text())
                conn.execute(
                    "INSERT INTO schema_migrations (name) VALUES (%s)", (script.name,)
                )
            print(f"applied {script.name}")

