"""Read-only SQLite connection management resolved relative to project root."""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path
from typing import Any, Iterable

logger = logging.getLogger(__name__)

DB_FILES: dict[str, str] = {
    "ads": "ads.sqlite",
    "case_scopes": "case_scopes.sqlite",
    "ad_limits": "ad_limits.sqlite",
    "delivery_report": "delivery_report.sqlite",
    "outcome_reports": "outcome_reports.sqlite",
    "secondary_reports": "secondary_reports.sqlite",
    "ab_tests": "ab_tests.sqlite",
    "video_segment_metrics": "video_segment_metrics.sqlite",
}


def get_project_root() -> Path:
    """Return the repository root directory (parent of `code/`)."""
    return Path(__file__).resolve().parents[2]


class DatabaseError(RuntimeError):
    """Raised when a required database file is missing or invalid."""


class DatabaseManager:
    """Manages cached read-only SQLite connections for all challenge databases."""

    def __init__(self, dataset_dir: Path | str | None = None) -> None:
        self.project_root = get_project_root()
        self.dataset_dir = Path(dataset_dir) if dataset_dir is not None else self.project_root / "dataset"
        self._connections: dict[str, sqlite3.Connection] = {}

    def get_db_path(self, db_name: str) -> Path:
        """Resolve the absolute path to one of the 8 known SQLite databases."""
        if db_name not in DB_FILES:
            raise KeyError(f"Unknown database name: {db_name!r}. Valid: {sorted(DB_FILES)}")
        return self.dataset_dir / DB_FILES[db_name]

    def get_connection(self, db_name: str) -> sqlite3.Connection:
        """Return a cached read-only SQLite connection for `db_name`."""
        if db_name in self._connections:
            return self._connections[db_name]

        db_path = self.get_db_path(db_name)
        if not db_path.exists():
            raise DatabaseError(f"SQLite database file not found: {db_path}")

        uri = f"{db_path.resolve().as_uri()}?mode=ro"
        try:
            conn = sqlite3.connect(uri, uri=True, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            # Quick integrity/readability check
            conn.execute("SELECT 1").fetchone()
        except sqlite3.Error as exc:
            raise DatabaseError(f"Failed to open read-only SQLite DB {db_path}: {exc}") from exc

        self._connections[db_name] = conn
        logger.debug("Opened read-only connection to %s", db_path)
        return conn

    def query(self, db_name: str, sql: str, params: Iterable[Any] = ()) -> list[dict[str, Any]]:
        """Execute a parameterized SELECT query and return rows as plain dicts."""
        conn = self.get_connection(db_name)
        try:
            cur = conn.execute(sql, tuple(params))
            return [dict(row) for row in cur.fetchall()]
        except sqlite3.Error as exc:
            raise DatabaseError(f"Query failed on {db_name}: {exc}") from exc

    def close_all(self) -> None:
        """Close all cached SQLite connections."""
        for name, conn in list(self._connections.items()):
            try:
                conn.close()
            except sqlite3.Error as exc:
                logger.warning("Error closing %s connection: %s", name, exc)
        self._connections.clear()

    def __enter__(self) -> DatabaseManager:
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close_all()
