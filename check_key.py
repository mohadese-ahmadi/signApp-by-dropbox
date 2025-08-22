from dropbox_sign import Configuration, ApiClient, apis
import os
import sys

API_KEY = os.getenv("DROPBOX_SIGN_API_KEY")
if not API_KEY:
    print('There is no API KEY')
    sys.exit(1)
cfg = Configuration(api_key=API_KEY)

with ApiClient(cfg) as api_client:
    acc_api = apis.AccountApi(api_client)
    try:
        resp = acc_api.account_get()
        print(" API Key معتبره")
        print("ایمیل اکانت:", resp.account.email_address)
    except Exception as e:
        print(" خطا:", e)