"""CLI entry point for the Secret Santa assignment system."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path
from typing import Sequence

from secret_santa.exceptions import SecretSantaError
from secret_santa.services.secret_santa_assigner import SecretSantaAssigner
from secret_santa.utils.csv_reader import CSVReader
from secret_santa.utils.csv_writer import CSVWriter


class ApplicationRunner:
    """Coordinates I/O, validation, assignment generation, and output writing."""

    def __init__(
        self,
        csv_reader: CSVReader | None = None,
        csv_writer: CSVWriter | None = None,
    ) -> None:
        self._csv_reader = csv_reader or CSVReader()
        self._csv_writer = csv_writer or CSVWriter()
        self._logger = logging.getLogger(self.__class__.__name__)

    def run(self, argv: Sequence[str] | None = None) -> int:
        parser = self._build_parser()
        args = parser.parse_args(argv)
        self._configure_logging(args.log_level)

        try:
            employees = self._csv_reader.read_employees(args.employees)
            previous_assignments = self._csv_reader.read_previous_assignments(args.previous)
            assigner = SecretSantaAssigner(seed=args.seed)
            assignments = assigner.assign(employees, previous_assignments)
            self._csv_writer.write_assignments(args.output, assignments)
            self._logger.info("Assignments written to %s", args.output)
            return 0
        except SecretSantaError as exc:
            self._logger.error("%s", exc)
            return 1
        except Exception:
            self._logger.exception("Unexpected application error.")
            return 2

    @staticmethod
    def _build_parser() -> argparse.ArgumentParser:
        base_dir = Path(__file__).resolve().parent
        parser = argparse.ArgumentParser(
            description="Generate Secret Santa assignments with constraint validation."
        )
        parser.add_argument(
            "--employees",
            type=Path,
            default=base_dir / "data" / "employees.csv",
            help="Path to employees.csv",
        )
        parser.add_argument(
            "--previous",
            type=Path,
            default=base_dir / "data" / "previous_assignments.csv",
            help="Path to previous_assignments.csv",
        )
        parser.add_argument(
            "--output",
            type=Path,
            default=base_dir / "output" / "secret_santa_assignments.csv",
            help="Output CSV path",
        )
        parser.add_argument(
            "--seed",
            type=int,
            default=None,
            help="Optional random seed for deterministic assignments",
        )
        parser.add_argument(
            "--log-level",
            default="INFO",
            choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
            help="Logging verbosity",
        )
        return parser

    @staticmethod
    def _configure_logging(log_level: str) -> None:
        logging.basicConfig(
            level=getattr(logging, log_level.upper(), logging.INFO),
            format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
        )


if __name__ == "__main__":
    raise SystemExit(ApplicationRunner().run())
