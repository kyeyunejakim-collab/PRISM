"""Episode-level cost accounting for Decision-Value experiments.

This module is intentionally independent of A*, M17, M33, and the future
selector. It provides the common timing/accounting boundary required by the
frozen research specification without changing any existing search behaviour.
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, field
from time import perf_counter_ns
from typing import Any, Callable, Iterator, TypeVar

T = TypeVar("T")

REQUIRED_PHASES = (
    "observation",
    "decision",
    "intervention",
    "verification",
    "fallback",
    "remaining_search",
)


@dataclass
class EpisodeRecord:
    """Machine-readable record of one complete computational episode."""

    instance_id: str
    action: str | None = None
    phase_ns: dict[str, int] = field(default_factory=dict)
    wall_time_ns: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def accounted_time_ns(self) -> int:
        return sum(self.phase_ns.values())

    @property
    def unaccounted_time_ns(self) -> int:
        return max(0, self.wall_time_ns - self.accounted_time_ns)

    def set_phase(self, name: str, elapsed_ns: int) -> None:
        if name not in REQUIRED_PHASES:
            raise ValueError(f"Unknown episode phase: {name}")
        if elapsed_ns < 0:
            raise ValueError("Phase time cannot be negative")
        if name in self.phase_ns:
            raise RuntimeError(f"Episode phase already recorded: {name}")
        self.phase_ns[name] = int(elapsed_ns)

    def complete(self) -> bool:
        return all(name in self.phase_ns for name in REQUIRED_PHASES)

    def to_dict(self) -> dict[str, Any]:
        return {
            "instance_id": self.instance_id,
            "action": self.action,
            "phase_ns": dict(self.phase_ns),
            "phase_s": {
                name: value / 1_000_000_000
                for name, value in self.phase_ns.items()
            },
            "wall_time_ns": self.wall_time_ns,
            "wall_time_s": self.wall_time_ns / 1_000_000_000,
            "accounted_time_ns": self.accounted_time_ns,
            "accounted_time_s": self.accounted_time_ns / 1_000_000_000,
            "unaccounted_time_ns": self.unaccounted_time_ns,
            "unaccounted_time_s": self.unaccounted_time_ns / 1_000_000_000,
            "complete": self.complete(),
            "metadata": dict(self.metadata),
        }


class EpisodeRecorder:
    """Records one end-to-end episode without owning policy decisions."""

    def __init__(
        self,
        instance_id: str,
        *,
        action: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        self.record = EpisodeRecord(
            instance_id=instance_id,
            action=action,
            metadata=dict(metadata or {}),
        )
        self._started_ns = perf_counter_ns()
        self._active_phase: str | None = None

    @contextmanager
    def phase(self, name: str) -> Iterator[None]:
        """Time one non-overlapping accounting phase."""
        if name not in REQUIRED_PHASES:
            raise ValueError(f"Unknown episode phase: {name}")
        if self._active_phase is not None:
            raise RuntimeError(
                f"Cannot start {name!r} while {self._active_phase!r} is active"
            )
        if name in self.record.phase_ns:
            raise RuntimeError(f"Episode phase already recorded: {name}")

        self._active_phase = name
        started_ns = perf_counter_ns()
        try:
            yield
        finally:
            elapsed_ns = perf_counter_ns() - started_ns
            self.record.set_phase(name, elapsed_ns)
            self._active_phase = None

    def timed(
        self,
        name: str,
        fn: Callable[..., T],
        *args: Any,
        **kwargs: Any,
    ) -> T:
        """Execute and time a callable as one accounting phase."""
        with self.phase(name):
            return fn(*args, **kwargs)

    def finish(self) -> EpisodeRecord:
        if self._active_phase is not None:
            raise RuntimeError(
                f"Cannot finish while {self._active_phase!r} is active"
            )
        self.record.wall_time_ns = perf_counter_ns() - self._started_ns
        return self.record
