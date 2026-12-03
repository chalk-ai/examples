-- Read the accounts that upload_data.py uploaded.
-- source: chalksql
-- resolves: Account
select id, user_id, title, opened_at
from chalk.datasets."fraud-tutorial-accounts"
