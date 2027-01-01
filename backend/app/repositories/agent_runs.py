import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Generator
from uuid import uuid4

from app.core.config import get_settings


class AgentRunRepository:
    """Persist completed and failed agent runs for project-level recovery."""

    def __init__(self, database_path: Path | None = None) -> None:
        self._database_path = database_path or get_settings().agent_runs_db_path
        self._initialize()

    def start_run(self, project_id: str | None, agent_id: str) -> str:
        run_id = f"run_{uuid4().hex}"
        with self._connection() as connection:
            connection.execute(
                """
                INSERT INTO agent_runs (run_id, project_id, agent_id, status, started_at)
                VALUES (?, ?, ?, 'running', ?)
                """,
                (run_id, project_id, agent_id, self._now()),
            )
        return run_id

    def complete_run(
        self, run_id: str, result: dict[str, Any], schema_version: int = 1
    ) -> None:
        with self._connection() as connection:
            cursor = connection.execute(
                """
                UPDATE agent_runs
                SET status = 'completed', completed_at = ?, result_json = ?,
                    output_schema_version = ?, error_type = NULL
                WHERE run_id = ?
                """,
                (
                    self._now(),
                    json.dumps(result, ensure_ascii=True, separators=(",", ":")),
                    schema_version,
                    run_id,
                ),
            )
            if cursor.rowcount != 1:
                raise LookupError(f"Agent run {run_id} was not found.")

    def fail_run(self, run_id: str, error_type: str) -> None:
        with self._connection() as connection:
            cursor = connection.execute(
                """
                UPDATE agent_runs
                SET status = 'failed', completed_at = ?, error_type = ?
                WHERE run_id = ?
                """,
                (self._now(), error_type, run_id),
            )
            if cursor.rowcount != 1:
                raise LookupError(f"Agent run {run_id} was not found.")

    def list_project_runs(
        self, project_id: str, limit: int = 50
    ) -> list[dict[str, Any]]:
        with self._connection() as connection:
            rows = connection.execute(
                """
                SELECT run_id, project_id, agent_id, status, started_at,
                       completed_at, output_schema_version, result_json, error_type
                FROM agent_runs
                WHERE project_id = ?
                ORDER BY started_at DESC, run_id DESC
                LIMIT ?
                """,
                (project_id, limit),
            ).fetchall()
        return [
            {
                "run_id": row["run_id"],
                "project_id": row["project_id"],
                "agent_id": row["agent_id"],
                "status": row["status"],
                "started_at": row["started_at"],
                "completed_at": row["completed_at"],
                "output_schema_version": row["output_schema_version"],
                "result": json.loads(row["result_json"])
                if row["result_json"]
                else None,
                "error_type": row["error_type"],
            }
            for row in rows
        ]

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS agent_runs (
                    run_id TEXT PRIMARY KEY,
                    project_id TEXT,
                    agent_id TEXT NOT NULL,
                    status TEXT NOT NULL CHECK (status IN ('running', 'completed', 'failed')),
                    started_at TEXT NOT NULL,
                    completed_at TEXT,
                    output_schema_version INTEGER NOT NULL DEFAULT 1,
                    result_json TEXT,
                    error_type TEXT
                )
                """
            )
            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS ix_agent_runs_project_started
                ON agent_runs (project_id, started_at DESC)
                """
            )

    def _connect(self) -> sqlite3.Connection:
        self._database_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self._database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        return connection

    @contextmanager
    def _connection(self) -> Generator[sqlite3.Connection, None, None]:
        connection = self._connect()
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat()
