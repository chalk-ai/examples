-- Read the users that upload_data.py uploaded.
-- source: chalksql
-- resolves: User
select id, name, email, signup_at
from chalk.datasets."fraud-tutorial-users"
