"""Score one transaction from Python, the way an application would.

    uv run python score.py
"""

from chalk.client import ChalkClient

from src.feature_sets import Transaction


def main() -> None:
    client = ChalkClient(branch="fraud-tutorial")
    result = client.query(
        input={Transaction.id: 83940},
        output=[Transaction.amount, Transaction.vendor_risk_score, Transaction.is_suspicious],
    )
    print(result.get_feature_value(Transaction.is_suspicious))


if __name__ == "__main__":
    main()
