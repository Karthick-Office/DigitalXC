"""Employee model."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Employee:
    """Represents an employee participating in Secret Santa."""

    name: str
    email: str

    def __post_init__(self) -> None:
        normalized_name = self.name.strip()
        normalized_email = self.email.strip().lower()

        if not normalized_name:
            raise ValueError("Employee name cannot be empty.")
        if not normalized_email:
            raise ValueError("Employee email cannot be empty.")
        if "@" not in normalized_email:
            raise ValueError(f"Invalid employee email: {self.email!r}")

        object.__setattr__(self, "name", normalized_name)
        object.__setattr__(self, "email", normalized_email)
