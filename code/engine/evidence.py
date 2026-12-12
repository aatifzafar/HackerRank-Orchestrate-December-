"""Traceable evidence reference structures for auditability and output.csv."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class EvidenceRef:
    """Traceable pointer to an exact source record."""

    source_db: str
    table: str
    record_id: str
    reported_on: str | None
    measurement_or_event: str
    detail: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_output_ref(self) -> dict[str, str]:
        """Format compatible with output.csv `evidence_refs_json`."""
        return {
            "source_id": self.record_id,
            "detail": self.detail,
        }


class EvidenceCollector:
    """Deduplicating collector of traceable EvidenceRef records."""

    def __init__(self) -> None:
        self._refs: dict[tuple[str, str, str, str], EvidenceRef] = {}

    def add(
        self,
        *,
        source_db: str,
        table: str,
        record_id: str,
        reported_on: str | None,
        measurement_or_event: str,
        detail: str,
    ) -> EvidenceRef:
        ref = EvidenceRef(
            source_db=source_db,
            table=table,
            record_id=record_id,
            reported_on=reported_on,
            measurement_or_event=measurement_or_event,
            detail=detail,
        )
        key = (source_db, table, record_id, measurement_or_event)
        self._refs[key] = ref
        return ref

    def list_refs(self) -> list[dict[str, Any]]:
        return [r.to_dict() for r in self._refs.values()]

    def list_output_refs(self) -> list[dict[str, str]]:
        return [r.to_output_ref() for r in self._refs.values()]
