"""Settings read from the environment, with a local .env file as a fallback."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv
from psycopg.conninfo import make_conninfo


@dataclass(frozen=True)
class Settings:
    db_host: str
    db_port: str
    db_name: str
    db_user: str
    db_password: str

    @property
    def conninfo(self) -> str:
        return make_conninfo(
            host=self.db_host,
            port=self.db_port,
            dbname=self.db_name,
            user=self.db_user,
            password=self.db_password,
            options="-c search_path=public,tiger",
        )


def get_settings() -> Settings:
    load_dotenv()
    return Settings(
        db_host=os.environ.get("POSTGRES_HOST", "localhost"),
        db_port=os.environ.get("POSTGRES_PORT", "5432"),
        db_name=os.environ["POSTGRES_DB"],
        db_user=os.environ["POSTGRES_USER"],
        db_password=os.environ["POSTGRES_PASSWORD"],
    )
