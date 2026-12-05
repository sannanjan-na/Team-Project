
import csv
import json
import tempfile
import unittest
from pathlib import Path

import duckdb


class TestRepeatLoad(unittest.TestCase):

    def test_same_csv_loaded_twice_no_duplicates(self):

        project_folder = Path(__file__).resolve().parents[1]
        notebook_path = project_folder / "Monthly_loader.py"

        # Extract loader function from notebook JSON
        with open(notebook_path, "r") as f:
            notebook = json.load(f)

        code_cells = [
            cell for cell in notebook["cells"]
            if cell["cell_type"] == "code"
        ]

        namespace = {"__name__": "monthly_loader_test"}
        exec("".join(code_cells[0]["source"]), namespace)

        load_monthly_complaints = namespace["load_monthly_complaints"]

        with tempfile.TemporaryDirectory() as temp:
            csv_path = Path(temp) / "KJSL_complaints_2025_11.csv"
            db_path = Path(temp) / "test.duckdb"

            # Create sample complaint CSV
            with open(csv_path, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["complaint_id", "complaint_type"])
                writer.writerow(["C001", "Water"])
                writer.writerow(["C002", "Sewer"])

            # Load the same CSV twice
            load_monthly_complaints(str(csv_path), str(db_path))
            load_monthly_complaints(str(csv_path), str(db_path))

            con = duckdb.connect(str(db_path), read_only=True)
            count = con.execute(
                "SELECT COUNT(*) FROM complaints"
            ).fetchone()[0]
            con.close()

            # Expected: 2 rows, not 4
            self.assertEqual(count, 2)


if __name__ == "__main__":
    unittest.main()
