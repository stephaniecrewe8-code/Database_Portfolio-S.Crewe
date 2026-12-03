# Module 03 — SQL performance, query logic, and safe queries

This folder brings together the Module 03 setup, SQL work, explanations, and runnable task examples. It is an index for a student or instructor: start with the dataset, then run each task script and add your own evidence.

## What this module is about

A database can return the right answer while doing more work than necessary, or a query can run while answering the wrong question. This module practices checking both. It also shows how SQL clause order changes results, how indexes affect query plans, how SQL injection happens, and how SQL relates to relational algebra.

## Start here: build and check the warehouse

Run these commands from the **repository root**. They create a local SQLite database from the deterministic data in `Module03/setup.sql`, then check its row counts and basic properties.

```sh
sqlite3 Module03/warehouse.db < Module03/setup.sql
python Module03/verify_setup.py
```

Expected counts are 2,000 customers, 500 products, 60,000 orders, and 240,000 order lines. The setup script recreates these tables when run, so any edits made directly to this generated database are erased by rebuilding it.

The plan safari also uses the older Module 02 database. If you have not built that database yet, run:

```sh
sqlite3 Module02/legacy.db < Module02/setup.sql
```

The plan safari makes an in-memory copy before experimenting, so it does not add its index to the saved Module 02 database.

## Tasks and how to run them

Run a command from the repository root unless a step says otherwise.

### Task A — Query plan safari

```sh
python Module03/plan_safari.py
```

It compares plans for an equality search on technician, a search on machine name, and a leading-wildcard search before and after adding an index to an in-memory copy. Look for `SCAN` versus `SEARCH`: a scan visits rows to find matches, while a search uses an index to narrow the lookup. The pattern `LIKE '%ei%'` begins with a wildcard, so a normal index on technician cannot seek directly to the matching substring. Plan wording can vary with SQLite versions; keep the output from your own run.

### Task 1 — Check the dashboard query

```sh
python Module03/task1_llm_query_gates.py
```

This script checks whether a 2025 city revenue query runs, compares its answer with a separate Python calculation, and explores a customer with no qualifying orders. Read the actual Task 1 prompt and the original answer you received alongside this script. Preserve your own prompt and answer in your evidence; this reference query is a checking aid, not proof of what an AI originally produced.

### Task 2 — Indexes and query cost

```sh
python Module03/task2_index_benchmark.py
python Module03/task2b_leading_column.py
```

The first script examines query plans and timings while adding candidate indexes one at a time to clean database copies. The second demonstrates the leftmost-prefix rule for a composite index: an index on `(customer_id, status)` can help a lookup on the first column, but generally cannot seek by `status` alone. Timings depend on the machine, SQLite build, and run conditions. Record fresh timings from your own run; do not copy someone else's.

### Task 3 — SQL injection and parameter binding

```sh
python Module03/injection_demo.py
```

The existing demonstration contrasts unsafe string-building with a bound parameter (`?`). The parameter makes user input a value rather than part of the SQL command. Capture the output from your own run and explain which input changes the unsafe query and why the bound version treats it as text.

### Task 4 — Relational algebra

```sh
python Module03/task4_relational_algebra.py
```

This example applies selection, projection, and joins to relations represented as Python sets, then compares them with SQL. It also makes an important distinction visible: classical relational algebra uses sets, while SQL normally preserves duplicate rows (bag or multiset behavior) unless `DISTINCT` is requested. Compare the script's set-based result with its SQL result and explain where duplicates matter.

### Task 5 — Windows and correlated subqueries (optional extension)

```sh
python Module03/task5_window_vs_correlated.py
```

This compares a grouped report with correlated-subquery and window-function versions, checking that the versions return the same rows and showing their plans and timings. A window function calculates over related rows while keeping row detail; grouping collapses rows into groups. Treat the observed timings as local measurements, not universal facts.

### SQL clause-order study / class discussion

```sh
python Module03/clause_order_checks.py
```

Use the output to discuss filtering before versus after grouping (`WHERE` and `HAVING`), why a window result needs an outer query to be filtered, and how putting a condition in a `LEFT JOIN`'s `ON` clause differs from putting it in `WHERE`. Add your own class or pod discussion notes only after that discussion takes place.

## Files in this folder

| File | Purpose |
| --- | --- |
| `setup.sql` | Rebuilds the sample warehouse |
| `verify_setup.py` | Checks expected row counts and data invariants |
| `queries.sql` | City revenue report query and a note about distinct customers |
| `query-results.md` | Existing query output and result evidence |
| `sql-notes.md` | Existing plan observations and concept notes |
| `injection_demo.py` | Bound-parameter safety demonstration |
| `plan_safari.py` | Module 02 before/after index plan comparison |
| `task1_llm_query_gates.py` | Execution, correctness, and edge-case checks |
| `task2_index_benchmark.py` | Candidate index plan and timing comparison |
| `task2b_leading_column.py` | Composite index leading-column check |
| `clause_order_checks.py` | SQL logical clause-order examples |
| `task4_relational_algebra.py` | Set-based relational algebra compared with SQL |
| `task5_window_vs_correlated.py` | Optional grouped, correlated, and window reports |

The added task scripts are adapted from [Michael's Module 03 portfolio](https://github.com/MichaelKonsduAmpadu/michael-sql.portfolio/tree/main/Module03). The examples are credited here and in the files. Your dataset, observations, timings, prompt transcript, and class reflections must come from your own work.

## Evidence checklist

Fill these in with evidence from your own coursework and runs:

- [ ] **Task A:** save your before/after plan output and explain the scan/search difference.
- [ ] **Task 1:** include the actual prompt and original generated answer if you used an AI tool; then show the query check and explain correctness.
- [ ] **Task 2:** include fresh timing output, plans, and your explanation of the indexes you tested.
- [ ] **Task 3:** include your own demonstration output and explain why parameter binding fixes the issue.
- [ ] **Task 4:** explain the relational-algebra operators and what duplicate rows change.
- [ ] **Task 5:** if assigned or completed, compare result equivalence and your measured plans/timings.
- [ ] **Class/pod discussion:** add only the discussion that actually happened and your own contribution.

## Evidence integrity

Code examples and expected dataset sizes are reproducible aids. Do not present another student's output, timing, prompt history, or discussion as your own. Query-plan wording and performance measurements may differ on your computer. Replace or supplement existing result notes only with output you have personally reproduced and can explain.

## Learning goals and evidence

| Learning goal | Evidence |
|---|---|
| Build and verify a reproducible relational dataset and explain its structure and basic invariants. | [Dataset setup](setup.sql) · [Verification script](verify_setup.py) |
| Read query plans and explain how indexes, scans, searches, and composite-index column order affect query execution. | [Query-plan safari](plan_safari.py) · [Index benchmark](task2_index_benchmark.py) · [Leading-column demonstration](task2b_leading_column.py) · [SQL notes](sql-notes.md) |
| Check whether a query answers the intended question, including edge cases, rather than only checking whether it executes. | [Task 1 query checks](task1_llm_query_gates.py) · [Query results](query-results.md) |
| Explain how parameter binding prevents SQL injection by separating user input from SQL commands. | [Injection demonstration](injection_demo.py) |
| Apply selection, projection, and joins using relational algebra, and distinguish set semantics from SQL's duplicate-preserving behaviour. | [Relational algebra exercise](task4_relational_algebra.py) |
| Compare grouped, correlated-subquery, and window-function approaches and interpret measured plans and timings. | [Window vs. correlated exercise](task5_window_vs_correlated.py) |
| Explain the effect of SQL clause placement, including WHERE, HAVING, window filtering, and LEFT JOIN conditions. | [Clause-order checks](clause_order_checks.py) |

