# Secret Santa Assignment System

Production-ready Python application to generate Secret Santa assignments from CSV input while enforcing strict business constraints.

## Features

- One-to-one Secret Santa assignment generation
- No self-assignment
- No duplicate recipients
- Avoids previous-year assignments
- CSV input/output handling with validation
- Randomized assignment with deterministic `--seed` option
- Logging and robust exception handling
- Unit tests with `pytest`

## Project Structure

```text
secret_santa/
├── main.py
├── __init__.py
├── exceptions.py
├── models/
│   ├── __init__.py
│   └── employee.py
├── services/
│   ├── __init__.py
│   └── secret_santa_assigner.py
├── utils/
│   ├── __init__.py
│   ├── csv_reader.py
│   ├── csv_writer.py
│   └── validator.py
├── tests/
│   ├── __init__.py
│   └── test_assigner.py
├── data/
│   ├── employees.csv
│   └── previous_assignments.csv
├── output/
│   └── secret_santa_assignments.csv
├── requirements.txt
└── README.md
```

## Input / Output CSV Formats

### `employees.csv`

Required columns:

- `Employee_Name`
- `Employee_EmailID`

### `previous_assignments.csv`

Required columns:

- `Employee_Name`
- `Employee_EmailID`
- `Secret_Child_Name`
- `Secret_Child_EmailID`

### Generated `secret_santa_assignments.csv`

Columns:

- `Employee_Name`
- `Employee_EmailID`
- `Secret_Child_Name`
- `Secret_Child_EmailID`

## Algorithm (Randomized Backtracking Matching)

The `SecretSantaAssigner` models the problem as a constrained one-to-one matching:

- Each employee is a giver
- Each employee is also a potential recipient
- Edges are allowed only when:
  - giver != recipient
  - recipient is not the giver's previous-year recipient

It then uses a randomized backtracking search with a **minimum remaining values (MRV)** heuristic:

1. Build allowed recipient list for each giver
2. Pick the next unassigned giver with the fewest valid remaining options
3. Try recipients in randomized order (`seed` controls determinism)
4. Backtrack when a choice leads to a dead end

This approach is efficient for typical employee list sizes and reliably finds a valid solution when one exists.

## Constraint Enforcement

`AssignmentValidator` enforces:

- Minimum participant count (`>= 2`)
- No duplicate employee emails
- Every employee appears exactly once as giver and recipient
- No self-assignment
- No repeated previous-year pairing

## Setup

Python 3.10+ recommended.

```bash
pip install -r secret_santa/requirements.txt
```

## Run

From the repository root:

```bash
python -m secret_santa.main --seed 42
```

Optional arguments:

- `--employees <path>`
- `--previous <path>`
- `--output <path>`
- `--seed <int>`
- `--log-level DEBUG|INFO|WARNING|ERROR|CRITICAL`

Example:

```bash
python -m secret_santa.main \
  --employees secret_santa/data/employees.csv \
  --previous secret_santa/data/previous_assignments.csv \
  --output secret_santa/output/secret_santa_assignments.csv \
  --seed 42
```

## Testing

```bash
pytest secret_santa/tests -q
```

## Error Handling

The application raises explicit errors for:

- Invalid or missing CSV headers
- Missing row values
- Duplicate employee emails
- Insufficient participant count
- Duplicate previous-assignment entries
- Impossible assignment scenarios

## Notes

- Emails are normalized to lowercase during processing for reliable matching.
- Output rows are sorted by employee name/email for stable CSV output.
