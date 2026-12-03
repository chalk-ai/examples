"""Delete the datasets that upload_data.py created.

    uv run python cleanup.py
"""

import json
from pathlib import Path

import chalkcompute


def main() -> None:
    ids = json.loads((Path(__file__).parent / "data" / "dataset_ids.json").read_text())
    datasets = chalkcompute.DatasetClient()
    for name, dataset_id in ids.items():
        datasets.delete(dataset_id)
        print(f"Deleted {name}")


if __name__ == "__main__":
    main()
