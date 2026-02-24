"""CSV input handling for Secret Santa."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from secret_santa.exceptions import CSVFormatError, DataValidationError
from secret_santa.models.employee import Employee
from secret_santa.utils.validator import normalize_email


class CSVReader:
    """Reads employee and previous assignment data from CSV files."""

    EMPLOYEE_HEADERS = ("Employee_Name", "Employee_EmailID")
    PREVIOUS_ASSIGNMENT_HEADERS = (
        "Employee_Name",
        "Employee_EmailID",
        "Secret_Child_Name",
        "Secret_Child_EmailID",
    )

    def read_employees(self, file_path: str | Path) -> list[Employee]:
        rows = list(self._iter_rows(file_path, self.EMPLOYEE_HEADERS))
        employees: list[Employee] = []

        for line_number, row in rows:
            name = self._require_value(row, "Employee_Name", file_path, line_number)
            email = self._require_value(row, "Employee_EmailID", file_path, line_number)
            try:
                employees.append(Employee(name=name, email=email))
            except ValueError as exc:
                raise DataValidationError(
                    f"Invalid employee row in {Path(file_path).name} at line {line_number}: {exc}"
                ) from exc

        return employees

    def read_previous_assignments(self, file_path: str | Path) -> dict[str, str]:
        rows = list(self._iter_rows(file_path, self.PREVIOUS_ASSIGNMENT_HEADERS))
        previous_assignments: dict[str, str] = {}

        for line_number, row in rows:
            self._require_value(row, "Employee_Name", file_path, line_number)
            giver_email = normalize_email(
                self._require_value(row, "Employee_EmailID", file_path, line_number)
            )
            self._require_value(row, "Secret_Child_Name", file_path, line_number)
            child_email = normalize_email(
                self._require_value(row, "Secret_Child_EmailID", file_path, line_number)
            )

            if giver_email in previous_assignments:
                raise DataValidationError(
                    f"Duplicate previous assignment entry for employee {giver_email!r} "
                    f"in {Path(file_path).name} at line {line_number}."
                )

            previous_assignments[giver_email] = child_email

        return previous_assignments

    def _iter_rows(
        self,
        file_path: str | Path,
        required_headers: tuple[str, ...],
    ) -> list[tuple[int, dict[str, str]]]:
        path = Path(file_path)
        if not path.exists():
            raise CSVFormatError(f"CSV file not found: {path}")

        try:
            with path.open("r", encoding="utf-8-sig", newline="") as csv_file:
                reader = csv.DictReader(csv_file)
                if reader.fieldnames is None:
                    raise CSVFormatError(f"CSV file is empty or missing header row: {path}")

                self._validate_headers(reader.fieldnames, required_headers, path)
                rows: list[tuple[int, dict[str, str]]] = []
                for row in reader:
                    rows.append((reader.line_num, row))
                return rows
        except OSError as exc:
            raise CSVFormatError(f"Unable to read CSV file {path}: {exc}") from exc
        except csv.Error as exc:
            raise CSVFormatError(f"Malformed CSV file {path}: {exc}") from exc

    @staticmethod
    def _validate_headers(
        actual_headers: list[str],
        required_headers: tuple[str, ...],
        path: Path,
    ) -> None:
        missing_headers = [header for header in required_headers if header not in actual_headers]
        if missing_headers:
            missing = ", ".join(missing_headers)
            raise CSVFormatError(f"Missing required column(s) in {path.name}: {missing}")

    @staticmethod
    def _require_value(
        row: dict[str, Any],
        key: str,
        file_path: str | Path,
        line_number: int,
    ) -> str:
        value = row.get(key)
        if value is None or not str(value).strip():
            raise DataValidationError(
                f"Missing value for column {key!r} in {Path(file_path).name} at line {line_number}."
            )
        return str(value)
