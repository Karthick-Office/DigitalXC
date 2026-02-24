"""Core assignment algorithm for Secret Santa."""

from __future__ import annotations

import logging
import random
from typing import Mapping

from secret_santa.exceptions import ImpossibleAssignmentError
from secret_santa.models.employee import Employee
from secret_santa.utils.validator import AssignmentValidator


class SecretSantaAssigner:
    """Generates valid Secret Santa assignments under the required constraints."""

    def __init__(
        self,
        seed: int | None = None,
        validator: AssignmentValidator | None = None,
        logger: logging.Logger | None = None,
    ) -> None:
        self._rng = random.Random(seed)
        self._validator = validator or AssignmentValidator()
        self._logger = logger or logging.getLogger(self.__class__.__name__)

    def assign(
        self,
        employees: list[Employee],
        previous_assignments: Mapping[str, str] | None = None,
    ) -> dict[Employee, Employee]:
        """Return a mapping of giver employee to assigned secret child."""

        previous_assignments = previous_assignments or {}
        self._validator.validate_employees(employees)
        normalized_previous = self._validator.normalize_previous_assignments(
            previous_assignments, employees
        )

        email_to_employee = {employee.email: employee for employee in employees}
        options_by_giver: dict[str, list[str]] = {}

        for giver in employees:
            disallowed_previous = normalized_previous.get(giver.email)
            options = [
                recipient.email
                for recipient in employees
                if recipient.email != giver.email and recipient.email != disallowed_previous
            ]
            options_by_giver[giver.email] = options
            if not options:
                raise ImpossibleAssignmentError(
                    f"No valid recipients available for employee {giver.email!r}."
                )

        self._logger.debug("Built recipient option graph for %d employees.", len(employees))
        assigned_recipient_emails = self._backtrack_assign(
            employees=employees,
            options_by_giver=options_by_giver,
            used_recipients=set(),
            current_assignments={},
        )

        if assigned_recipient_emails is None:
            raise ImpossibleAssignmentError(
                "Unable to generate a valid Secret Santa assignment with the given constraints."
            )

        final_assignments = {
            email_to_employee[giver_email]: email_to_employee[recipient_email]
            for giver_email, recipient_email in assigned_recipient_emails.items()
        }

        self._validator.validate_assignments(
            assignments=final_assignments,
            employees=employees,
            previous_assignments=normalized_previous,
        )
        self._logger.info("Generated valid Secret Santa assignments for %d employees.", len(employees))
        return final_assignments

    def _backtrack_assign(
        self,
        employees: list[Employee],
        options_by_giver: dict[str, list[str]],
        used_recipients: set[str],
        current_assignments: dict[str, str],
    ) -> dict[str, str] | None:
        if len(current_assignments) == len(employees):
            return dict(current_assignments)

        unassigned = [employee for employee in employees if employee.email not in current_assignments]
        next_giver = self._select_next_giver(unassigned, options_by_giver, used_recipients)

        candidate_recipients = [
            recipient_email
            for recipient_email in options_by_giver[next_giver.email]
            if recipient_email not in used_recipients
        ]
        self._rng.shuffle(candidate_recipients)

        if not candidate_recipients:
            return None

        for recipient_email in candidate_recipients:
            current_assignments[next_giver.email] = recipient_email
            used_recipients.add(recipient_email)

            result = self._backtrack_assign(
                employees=employees,
                options_by_giver=options_by_giver,
                used_recipients=used_recipients,
                current_assignments=current_assignments,
            )
            if result is not None:
                return result

            used_recipients.remove(recipient_email)
            del current_assignments[next_giver.email]

        return None

    @staticmethod
    def _select_next_giver(
        unassigned: list[Employee],
        options_by_giver: dict[str, list[str]],
        used_recipients: set[str],
    ) -> Employee:
        """Use a minimum-remaining-values heuristic to prune the search quickly."""

        return min(
            unassigned,
            key=lambda employee: sum(
                1 for recipient_email in options_by_giver[employee.email] if recipient_email not in used_recipients
            ),
        )
