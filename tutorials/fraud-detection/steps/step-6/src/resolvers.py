from chalk import online

from src import risk_vendor
from src.feature_sets import Transaction


@online
def get_vendor_risk_score(
    email: Transaction.account.user.email,
    category: Transaction.category,
) -> Transaction.vendor_risk_score:
    """Ask the risk vendor to score this purchase."""
    response = risk_vendor.get_risk_score(email, category)
    return response["score"]
