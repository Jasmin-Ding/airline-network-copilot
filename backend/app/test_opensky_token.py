from dotenv import load_dotenv
from opensky_client import _get_access_token

load_dotenv()

try:
    token = _get_access_token()
    print("Token success!")
    print(token[:30] + "...")
except Exception as e:
    print("Token failed:")
    print(repr(e))