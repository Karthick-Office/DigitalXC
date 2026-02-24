"""CSV output handling for Secret Santa assignments."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Mapping

from secret_santa.models.employee import Employee


class CSVWriter:
    """Writes Secret Santa assignments to CSV."""

    OUTPUT_HEADERS = (
        "Employee_Name",
        "Employee_EmailID",
        "Secret_Child_Name",
        "Secret_Child_EmailID",
    )

    def write_assignments(
        self,
        file_path: str | Path,
        assignments: Mapping[Employee, Employee],
    ) -> None:
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        rows = sorted(assignments.items(), key=lambda item: (item[0].name.lower(), item[0].email))
        with path.open("w", encoding="utf-8", newline="") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=list(self.OUTPUT_HEADERS))
            writer.writeheader()
            for giver, child in rows:
                writer.writerow(
                    {
                        "Employee_Name": giver.name,
                        "Employee_EmailID": giver.email,
                        "Secret_Child_Name": child.name,
                        "Secret_Child_EmailID": child.email,
                    }
                )
