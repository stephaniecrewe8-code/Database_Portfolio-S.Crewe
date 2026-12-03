# Module 06b — Polyglot Persistence and the Decision

This module implements the professor's four benches: JSON metadata in SQLite with an expression index; key-value session storage compared with SQLite; observations from the instructor's PostgreSQL server; and a one-page engine decision record.

## Run
- uv run python Module06b/json_bench.py
- uv run python Module06b/kv_compare.py

The scripts create local databases/files under Module06b. They report actual plans and timings; results vary by machine and shelve backend. Do not commit generated .db files or the sessions* files.

Read concepts.md for the ACID/BASE/CAP distinctions. Complete engine-notes.md with the PostgreSQL observations from the real instructor demo or your actual server session. Fill decision-record.md using measured Module 06a and 6b evidence, then record your nearest-pod defence and any change to your decision.

Key lesson: flexible JSON is still a schema. CHECK(json_valid(meta)) enforces valid JSON, and an expression index only helps when the query uses the matching expression. ACID concerns transaction guarantees; BASE describes relaxed consistency in distributed systems. CAP is a distributed-systems trade-off, not a rule that every local database must explain itself against.


Run results are in [engine-notes.md](engine-notes.md) and [decision-record.md](decision-record.md). Reusable scripts and reference notes were imported from [Michael's Module 06b work](https://github.com/MichaelKonsduAmpadu/michael-sql.portfolio/tree/main/Module06b). The instructor's PostgreSQL server observations remain pending because no server demonstration or session result was available to record.

## Learning goals and evidence

| Learning goal | Evidence |
|---|---|
| Validate semi-structured JSON data and use expression indexes that match the expressions used by queries. | [JSON metadata bench](engine-notes.md#bench-1--json-metadata) · [JSON benchmark script](json_bench.py) |
| Compare key-value storage with relational storage for read and write workloads, and explain why results depend on the access pattern and implementation. | [Key-value comparison](engine-notes.md#bench-2--key-value-operations) · [Comparison script](kv_compare.py) |
| Explain ACID and BASE properties and apply them to operational data and refreshable analytical copies. | [ACID and BASE notes](concepts.md#acid-and-base) |
| Explain the CAP trade-off in the context of distributed systems and distinguish it from a standalone local database. | [CAP notes](concepts.md#cap-theorem) |
| Choose storage engines by workload and document the trade-offs, limitations, and stale-copy behaviour. | [Engine notes](engine-notes.md) · [Engine decision record](decision-record.md) |
| Identify which conclusions still require evidence from an actual PostgreSQL server demonstration. | [PostgreSQL evidence status](engine-notes.md#bench-3--postgresql-server) · [Decision record](decision-record.md) |

