"""Validation utilities for Secret Santa constraints."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from secret_santa.exceptions import DataValidationError
from secret_santa.models.employee import Employee


def normalize_email(value: str) -> str:
    """Normalize email values for consistent comparisons."""

    return value.strip().lower()


class AssignmentValidator:
    """Validates employee input and generated assignments."""

    def validate_employees(self, employees: Sequence[Employee]) -> None:
        if len(employees) < 2:
            raise DataValidationError("At least two employees are required for Secret Santa.")

        seen_emails: set[str] = set()
        duplicate_emails: set[str] = set()
        for employee in employees:
            email = normalize_email(employee.email)
            if email in seen_emails:
                duplicate_emails.add(email)
            seen_emails.add(email)

        if duplicate_emails:
            duplicates = ", ".join(sorted(duplicate_emails))
            raise DataValidationError(f"Duplicate employee email(s) found: {duplicates}")

    def normalize_previous_assignments(
        self,
        previous_assignments: Mapping[str, str],
        employees: Sequence[Employee],
    ) -> dict[str, str]:
        """Normalize and filter previous assignments for current employees."""

        current_emails = {normalize_email(employee.email) for employee in employees}
        normalized: dict[str, str] = {}

        for giver_email_raw, child_email_raw in previous_assignments.items():
            giver_email = normalize_email(giver_email_raw)
            child_email = normalize_email(child_email_raw)

            if not giver_email or not child_email:
                raise DataValidationError("Previous assignment contains empty email values.")
            if giver_email == child_email:
                raise DataValidationError(
                    f"Invalid previous assignment: employee {giver_email!r} assigned to self."
                )
            if giver_email in normalized and normalized[giver_email] != child_email:
                raise DataValidationError(
                    f"Conflicting previous assignments found for employee {giver_email!r}."
                )

            if giver_email in current_emails:
                normalized[giver_email] = child_email

        return normalized

    def validate_assignments(
        self,
        assignments: Mapping[Employee, Employee],
        employees: Sequence[Employee],
        previous_assignments: Mapping[str, str] | None = None,
    ) -> None:
        previous_assignments = previous_assignments or {}
        employee_by_email = {normalize_email(employee.email): employee for employee in employees}
        expected_emails = set(employee_by_email.keys())

        if len(assignments) != len(employees):
            raise DataValidationError(
                "Every employee must be assigned exactly one secret child."
            )

        giver_emails = {normalize_email(giver.email) for giver in assignments.keys()}
        recipient_emails = [normalize_email(child.email) for child in assignments.values()]
        recipient_email_set = set(recipient_emails)

        if giver_emails != expected_emails:
            raise DataValidationError("Assignments must include every employee exactly once as giver.")
        if len(recipient_emails) != len(recipient_email_set):
            raise DataValidationError("Each secret child must be assigned only once.")
        if recipient_email_set != expected_emails:
            raise DataValidationError("Assignments must include every employee exactly once as recipient.")

        for giver, child in assignments.items():
            giver_email = normalize_email(giver.email)
            child_email = normalize_email(child.email)
            if giver_email == child_email:
                raise DataValidationError(f"Employee {giver_email!r} cannot be assigned to self.")

            previous_child = previous_assignments.get(giver_email)
            if previous_child is not None and normalize_email(previous_child) == child_email:
                raise DataValidationError(
                    f"Assignment repeats previous year pairing for employee {giver_email!r}."
                )
