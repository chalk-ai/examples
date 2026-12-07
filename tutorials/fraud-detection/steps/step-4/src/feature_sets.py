from datetime import datetime

import chalk.functions as F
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
