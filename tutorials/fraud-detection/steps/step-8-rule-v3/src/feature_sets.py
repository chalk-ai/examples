from datetime import datetime

import chalk.functions as F
from chalk import Windowed, windowed
from chalk.features import DataFrame, FeatureTime, _, features


@features
class Transaction:
    id: int
    account_id: "Account.id"
    amount: float
    merchant: str
    category: str
    created_at: FeatureTime

    # True if the transaction was later confirmed as fraud.
    # :tags: classification-label
    is_fraud: bool

    account: "Account"

    # How this purchase compares with the account's average over the 30 days before it.
    # An account with no earlier purchases has an average of 0, so the purchase counts as 1.0.
    amount_vs_30d_avg: float = F.if_then_else(
        _.account.avg_amount["30d"] > 0,
        _.amount / _.account.avg_amount["30d"],
        1.0,
    )

    # A risk score from a third-party vendor, between 0 and 1.
    vendor_risk_score: float

    # Rule v3: a large purchase for this account, a burst of purchases,
    # or an account whose title does not match the customer's name.
    is_suspicious: bool = (
        ((_.amount > 500) & (_.amount_vs_30d_avg > 5))
        | (_.account.txn_count["1h"] >= 5)
        | (_.account.name_match < 0.7)
    )


@features
class User:
    id: int
    # :tags: pii
    name: str
    # :tags: pii
    email: str
    signup_at: datetime

    account: "Account"


@features
class Account:
    id: int
    user_id: User.id
    # The name on the bank account, as the bank reports it.
    # :tags: pii
    title: str
    opened_at: datetime

    user: User
    transactions: DataFrame[Transaction]

    # 1.0 when the account title and the user's name use the same letters.
    name_match: float = F.jaccard_similarity(F.lower(_.title), F.lower(_.user.name))

    # Purchases in each window, up to and including now.
    txn_count: Windowed[int] = windowed(
        "1h", "1d", "7d",
        expression=_.transactions[
            _.created_at > _.chalk_window,
            _.created_at <= _.chalk_now,
        ].count(),
        default=0,
    )

    # Average purchase amount in the window, not counting purchases made right now.
    # 0 when the account has no purchases in the window.
    avg_amount: Windowed[float] = windowed(
        "30d",
        expression=_.transactions[
            _.amount,
            _.created_at > _.chalk_window,
            _.created_at < _.chalk_now,
        ].mean(),
        default=0.0,
    )
