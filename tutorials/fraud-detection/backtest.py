"""Score every labeled transaction with the rule deployed on the branch, as of the
moment each purchase happened, and report how much fraud the rule catches.

    uv run python backtest.py
"""

import csv
from datetime import datetime
from pathlib import Path

from chalk.client import ChalkClient

from src.feature_sets import Transaction


def main() -> None:
    with open(Path(__file__).parent / "data" / "transactions.csv", newline="") as f:
        rows = list(csv.DictReader(f))

    client = ChalkClient(branch="fraud-tutorial")
    dataset = client.offline_query(
        input={Transaction.id: [int(r["id"]) for r in rows]},
        input_times=[datetime.fromisoformat(r["created_at"]) for r in rows],
        output=[Transaction.is_fraud, Transaction.is_suspicious],
        recompute_features=True,
    )
    results = dataset.to_polars()

    fraud = results[str(Transaction.is_fraud)].fill_null(False)
    flagged = results[str(Transaction.is_suspicious)].fill_null(False)
    caught = (fraud & flagged).sum()
    print(f"Flagged {flagged.sum()} of {len(results)} transactions")
    print(f"Caught {caught} of {fraud.sum()} fraud transactions ({caught / fraud.sum():.0%})")
    print(f"{caught / flagged.sum():.0%} of flagged transactions were fraud")


if __name__ == "__main__":
    main()
