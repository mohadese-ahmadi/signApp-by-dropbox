from dropbox_sign import Configuration, ApiClient, apis
import os

API_KEY = os.getenv("DROPBOX_SIGN_API_KEY","c2cdb7d1d368b74bac876018b02f428a06936db58faa71ed6deed45b7c958619" )

cfg = Configuration(api_key=API_KEY)

with ApiClient(cfg) as api_client:
    acc_api = apis.AccountApi(api_client)
    try:
        resp = acc_api.account_get()
        print("✅ API Key معتبره")
        print("ایمیل اکانت:", resp.account.email_address)
    except Exception as e:
        print("❌ خطا:", e)
