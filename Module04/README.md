# Module 04 — Integrity Constraints and Triggers

## Learning goals and evidence

| Learning goal | Evidence |
|---|---|
| Explain why a database needs integrity rules instead of relying on application code or users to enter valid data. | [Integrity observations](integrity-notes.md#observations) |
| Apply domain and type constraints to reject impossible values and invalid data types. | [CHECK and STRICT rejection examples](integrity-notes.md#observations) |
| Use foreign-key and UNIQUE constraints to enforce valid relationships and prevent duplicate domain records. | [Foreign-key and UNIQUE examples](integrity-notes.md#observations) |
| Explain and demonstrate database-side automation, including UPSERT behaviour, generated values, alarms, and audit records. | [UPSERT, alarm-trigger, and audit evidence](integrity-notes.md#upsert-evidence) |
| Verify that valid records remain queryable and that restricted/read-only access returns the intended data. | [Query and read-only evidence](integrity-notes.md#upsert-evidence) |

## Evidence

The observations and command outputs are recorded in [integrity-notes.md](integrity-notes.md). The examples include CHECK, STRICT, FOREIGN KEY, UNIQUE, UPSERT, trigger-generated alarm/audit records, and read-only query results.
