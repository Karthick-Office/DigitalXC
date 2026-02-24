from __future__ import annotations

import csv

import pytest

from secret_santa.exceptions import CSVFormatError, DataValidationError, ImpossibleAssignmentError
from secret_santa.models.employee import Employee
from secret_santa.services.secret_santa_assigner import SecretSantaAssigner
from secret_santa.utils.csv_reader import CSVReader
from secret_santa.utils.csv_writer import CSVWriter
from secret_santa.utils.validator import AssignmentValidator


def _sample_employees() -> list[Employee]:
    return [
        Employee("Alice", "alice@example.com"),
        Employee("Bob", "bob@example.com"),
        Employee("Carol", "carol@example.com"),
        Employee("David", "david@example.com"),
    ]


def test_valid_assignment_respects_constraints() -> None:
    employees = _sample_employees()
    previous = {
        "alice@example.com": "bob@example.com",
        "bob@example.com": "carol@example.com",
        "carol@example.com": "david@example.com",
        "david@example.com": "alice@example.com",
    }

    assigner = SecretSantaAssigner(seed=12345)
    assignments = assigner.assign(employees, previous)

    validator = AssignmentValidator()
    validator.validate_assignments(assignments, employees, previous)
    assert len(assignments) == len(employees)
    for giver, child in assignments.items():
        assert giver != child
        assert previous[giver.email] != child.email


def test_assignment_is_deterministic_with_seed() -> None:
    employees = _sample_employees()
    previous = {
        "alice@example.com": "bob@example.com",
        "bob@example.com": "alice@example.com",
        "carol@example.com": "david@example.com",
        "david@example.com": "carol@example.com",
    }

    result_a = SecretSantaAssigner(seed=7).assign(employees, previous)
    result_b = SecretSantaAssigner(seed=7).assign(employees, previous)

    mapping_a = {giver.email: child.email for giver, child in result_a.items()}
    mapping_b = {giver.email: child.email for giver, child in result_b.items()}
    assert mapping_a == mapping_b


def test_csv_reader_reads_employees_and_previous_assignments(tmp_path) -> None:
    employees_csv = tmp_path / "employees.csv"
    employees_csv.write_text(
        "Employee_Name,Employee_EmailID\n"
        "Alice,ALICE@example.com\n"
        "Bob,bob@example.com\n",
        encoding="utf-8",
    )

    previous_csv = tmp_path / "previous_assignments.csv"
    previous_csv.write_text(
        "Employee_Name,Employee_EmailID,Secret_Child_Name,Secret_Child_EmailID\n"
        "Alice,alice@example.com,Bob,bob@example.com\n"
        "Bob,bob@example.com,Alice,alice@example.com\n",
        encoding="utf-8",
    )

    reader = CSVReader()
    employees = reader.read_employees(employees_csv)
    previous = reader.read_previous_assignments(previous_csv)

    assert [employee.email for employee in employees] == ["alice@example.com", "bob@example.com"]
    assert previous == {
        "alice@example.com": "bob@example.com",
        "bob@example.com": "alice@example.com",
    }


def test_csv_writer_writes_expected_output(tmp_path) -> None:
    alice = Employee("Alice", "alice@example.com")
    bob = Employee("Bob", "bob@example.com")
    assignments = {alice: bob, bob: alice}
    output_file = tmp_path / "secret_santa_assignments.csv"

    CSVWriter().write_assignments(output_file, assignments)

    with output_file.open("r", encoding="utf-8", newline="") as file_obj:
        rows = list(csv.DictReader(file_obj))

    assert rows == [
        {
            "Employee_Name": "Alice",
            "Employee_EmailID": "alice@example.com",
            "Secret_Child_Name": "Bob",
            "Secret_Child_EmailID": "bob@example.com",
        },
        {
            "Employee_Name": "Bob",
            "Employee_EmailID": "bob@example.com",
            "Secret_Child_Name": "Alice",
            "Secret_Child_EmailID": "alice@example.com",
        },
    ]


def test_csv_reader_raises_for_missing_columns(tmp_path) -> None:
    bad_csv = tmp_path / "employees.csv"
    bad_csv.write_text("Employee_Name\nAlice\n", encoding="utf-8")

    with pytest.raises(CSVFormatError):
        CSVReader().read_employees(bad_csv)


def test_validator_rejects_duplicate_emails() -> None:
    employees = [
        Employee("Alice", "alice@example.com"),
        Employee("Alicia", "ALICE@example.com"),
    ]

    with pytest.raises(DataValidationError):
        AssignmentValidator().validate_employees(employees)


def test_impossible_assignment_raises() -> None:
    employees = [
        Employee("Alice", "alice@example.com"),
        Employee("Bob", "bob@example.com"),
    ]
    previous = {
        "alice@example.com": "bob@example.com",
        "bob@example.com": "alice@example.com",
    }

    with pytest.raises(ImpossibleAssignmentError):
        SecretSantaAssigner(seed=1).assign(employees, previous)
