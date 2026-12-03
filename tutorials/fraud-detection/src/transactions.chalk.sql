-- Read the transactions that upload_data.py uploaded.
-- source: chalksql
-- resolves: Transaction
select id, account_id, amount, merchant, category, created_at, is_fraud
from chalk.datasets."fraud-tutorial-transactions"
