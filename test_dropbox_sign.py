from dropbox_sign import Configuration, ApiClient, apis, models
import os

API_KEY = os.getenv("DROPBOX_SIGN_API_KEY", "اینجا_کلید_API_تو_بذار")
CLIENT_ID = os.getenv("DROPBOX_SIGN_CLIENT_ID", "اینجا_CLIENT_ID_تو_بذار")

BASE_DIR = os.path.dirname(__file__)
pdf_path = os.path.join(BASE_DIR, "contracts", "static", "contracts", "contract.pdf")

cfg = Configuration(api_key=API_KEY)

with ApiClient(cfg) as api_client:
    sig_api = apis.SignatureRequestApi(api_client)

    data = models.SignatureRequestCreateEmbeddedRequest(
        client_id=CLIENT_ID,
        title="Test Agreement",
        subject="Please sign this test agreement",
        message="Test mode request",
        signers=[
            models.SubSignatureRequestSigner(
                name="Test User 1",
                email_address="test1@example.com",
                order=0,
            ),
            models.SubSignatureRequestSigner(
                name="Test User 2",
                email_address="test2@example.com",
                order=1,
            ),
        ],
        files=[open(pdf_path, "rb")],   # 🔥 مستقیم اینجا بذار
        test_mode=True,
    )

    try:
        resp = sig_api.signature_request_create_embedded(data)
        print("✅ ساخته شد")
        print("signature_request_id:", resp.signature_request.signature_request_id)
    except Exception as e:
        import traceback
        print("❌ خطا:", e)
        traceback.print_exc()
