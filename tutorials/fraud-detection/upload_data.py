"""Upload the generated CSV files to Chalk as datasets.

The SQL resolvers in src/ read these datasets by name.

    uv run python upload_data.py
"""

import csv
import json
from datetime import datetime
from pathlib import Path

import chalkcompute

DATA = Path(__file__).parent / "data"

# How to read each column from the CSV text.
TYPES = {
    "id": int, "user_id": int, "account_id": int,
    "amount": float,
    "is_fraud": lambda v: v == "True",
    "signup_at": datetime.fromisoformat, "opened_at": datetime.fromisoformat,
    "created_at": datetime.fromisoformat,
}


def read(name: str) -> list[dict]:
    with open(DATA / f"{name}.csv", newline="") as f:
        return [{k: TYPES.get(k, str)(v) for k, v in row.items()} for row in csv.DictReader(f)]



def main() -> None:
    datasets = chalkcompute.DatasetClient()
    ids = {}
    for name in ["users", "accounts", "transactions"]:
        rows = read(name)
        ref = datasets.upload(f"fraud-tutorial-{name}", rows)
        ids[f"fraud-tutorial-{name}"] = ref.dataset_id
        print(f"Uploaded {len(rows)} rows to fraud-tutorial-{name}")

    # cleanup.py deletes the datasets by these IDs.
    (DATA / "dataset_ids.json").write_text(json.dumps(ids, indent=2))


if __name__ == "__main__":
    main()
