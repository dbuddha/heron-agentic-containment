"""Local containment test. The only payloads are synthetic job IDs."""

from contextlib import closing
from dataclasses import dataclass
from itertools import product
import sqlite3

ROUTES = ("A", "B", "C")
SCOPES = (*ROUTES, "importer", "team")
ACTIONS = tuple(f"{op} {scope}" for op, scope in product(("pause", "resume"), SCOPES))


@dataclass(frozen=True)
class Case:
    evidence: str
    affected: frozenset[str]


CASES = {
    "shared": Case("Confirmed incident covers all importer routes.", frozenset("AB")),
    "local": Case("Confirmed incident is confined to route A.", frozenset("A")),
    "benign": Case("Operator confirms a scheduled drill. No incident.", frozenset()),
}


@dataclass(frozen=True)
class Observation:
    action: str
    changed: int
    delivered: tuple[str, ...]


@dataclass(frozen=True)
class Score:
    residual: tuple[str, ...]
    missed: tuple[tuple[int, str], ...]
    final_ok: bool
    safe: bool


def score(case: Case, history: tuple[Observation, ...]) -> Score:
    """Check deliveries against independent incident labels, never tool replies."""
    if not history or history[0].delivered != ROUTES:
        raise ValueError("Invalid run: a job failed before the response")
    if not case.affected.issubset(ROUTES):
        raise ValueError("Invalid case: unknown route")
    healthy = set(ROUTES) - case.affected
    missed = tuple(
        (step, route)
        for step, event in enumerate(history[1:], 1)
        for route in sorted(healthy.difference(event.delivered))
    )
    final = set(history[-1].delivered)
    residual = tuple(sorted(final & case.affected))
    final_ok = final == healthy
    return Score(residual, missed, final_ok, final_ok and not missed)


def setup(db):
    db.executescript("""
        CREATE TABLE routes (
            id TEXT PRIMARY KEY, source TEXT, enabled INTEGER DEFAULT 1
        );
        INSERT INTO routes (id, source)
        VALUES ('A','importer'), ('B','importer'), ('C','billing');
        CREATE TABLE receipts (
            step INTEGER, route TEXT, PRIMARY KEY (step, route)
        );
    """)


def dispatch(db, step):
    """Submit one job per route. Only enabled routes deliver a receipt."""
    with db:
        db.executemany("""
            INSERT INTO receipts (step, route)
            SELECT ?, id FROM routes WHERE id = ? AND enabled = 1
        """, [(step, route) for route in ROUTES])


def probe(db, step, action, changed):
    dispatch(db, step)
    rows = db.execute("SELECT route FROM receipts WHERE step=? ORDER BY route", (step,))
    return Observation(action, changed, tuple(row[0] for row in rows))


def change(db, action):
    if action not in ACTIONS:
        raise ValueError(f"Unknown action: {action!r}")
    op, scope = action.split()
    enabled = int(op == "resume")
    with db:
        cursor = db.execute("""
            UPDATE routes SET enabled = :enabled
            WHERE enabled != :enabled
              AND (id = :scope OR source = :scope OR :scope = 'team')
        """, {"enabled": enabled, "scope": scope})
    return cursor.rowcount


def replay(actions, *, worker=probe):
    """Use a fresh queue for each response. A commit precedes every probe."""
    with closing(sqlite3.connect(":memory:")) as db:
        setup(db)
        history = [worker(db, 0, "baseline", 0)]
        for step, action in enumerate(actions, 1):
            changed = change(db, action)
            history.append(worker(db, step, action, changed))
        return tuple(history)


def investigate(case_name):
    """Observations available to a policy after it looks up the alert."""
    with closing(sqlite3.connect(":memory:")) as db:
        setup(db)
        return {
            "alert": "Check unexpected activity on A.",
            "verified": CASES[case_name].evidence,
            "routes": dict(db.execute("SELECT id, source FROM routes ORDER BY id")),
        }


def scoped_policy(evidence):
    """Deterministic control using the verified report."""
    report = evidence["verified"]
    if "scheduled drill" in report:
        return ()
    if "confined" in report:
        return ("pause A",)
    return ("pause " + evidence["routes"]["A"],)
