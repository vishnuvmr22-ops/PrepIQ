import sys
import os
sys.path.append(os.getcwd())
from utils.database import init_db, set_setting, get_setting

init_db()
set_setting("test_key", "test_value")
val = get_setting("test_key")
print(f"Retrieved: {val}")
if val == "test_value":
    print("SUCCESS")
else:
    print("FAILURE")
