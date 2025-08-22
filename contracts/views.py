from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth.decorators import login_required
from .forms import ContractForm
from .models import ContractModel
from dropbox_sign import Configuration, ApiClient, apis, models
from django.conf import settings
# Build paths inside the project like this: BASE_DIR / 'subdir'.
import os
from django.contrib import messages
API_KEY = settings.DROPBOX_SIGN_API_KEY
CLIENT_ID = settings.DROPBOX_SIGN_CLIENT_ID


def get_dropbox_sign_config_or_redirect(request):
    """Return a configured Dropbox Sign Configuration or redirect with an error if credentials are missing."""
    if not API_KEY:
        messages.error(
            request,
            "Dropbox Sign API key is not configured. Set DROPBOX_SIGN_API_KEY in Rastava/.env or environment."
        )
        return None
    return Configuration(api_key=API_KEY)

# Create your views here.
# @login_required
# def contractNewView(request):
#     if request.method == "POST":
#         form = ContractForm(request.POST)
#         if form.is_valid():
#             agr = ContractModel.objects.create(
#                 user_id=request.user,
#                 full_name=form.cleaned_data["my_full_name"],
#                 first_email=form.cleaned_data["my_email"],
#                 second_email=form.cleaned_data["other_email"],)
#             cfg = Configuration(username=API_KEY)
#             with ApiClient(cfg) as api_client:
#                 sig_api = apis.SignatureRequestApi(api_client)
#                 data = models.SignatureRequestCreateEmbeddedRequest(
#                     client_id=CLIENT_ID,
#                     title="Sample Agreement",
#                     subject="Please sign this agreement",
#                     message="Thanks!",
#                     signers=[
#                         models.SubSignatureRequestSigner(
#                             name=agr.full_name,
#                             email_address=agr.first_email,
#                             order=0,),
#                         models.SubSignatureRequestSigner(
#                             name="Counterparty",
#                             email_address=agr.second_email,
#                             order=1,),],
#                     files=[open(
#                         os.path.join(
#                             os.path.dirname(__file__),
#                             "static", "contracts", "contract.pdf"
#                         ), "rb"
#                     )],
#                     test_mode=True,
#                     use_text_tags=True,   # فعال‌سازی Text Tags
#                     hide_text_tags=True,  # پنهان‌کردن نمایش تگ‌ها
# )
#                 resp = sig_api.signature_request_create_embedded(data)
#                 hs_req = resp.signature_request
#                 agr.hs_request_id = hs_req.signature_request_id  
#                 # signature_id امضاکننده‌ی اول (تو):
#                 agr.hs_first_signature_id = hs_req.signatures[0].signature_id
#                 agr.save()
#             return redirect("esign-form", pk=agr.id)
#     else:
#         form = ContractForm()
#     return render(request, "contracts/contractnew.html", {"form": form})

@login_required
def contractNewView(request):
    if request.method == "POST":
        form = ContractForm(request.POST)
        if form.is_valid():
            cfg = get_dropbox_sign_config_or_redirect(request)
            if cfg is None:
                return redirect("esign-new")
            with ApiClient(cfg) as api_client:
                acc_api = apis.AccountApi(api_client)
                try:
                    account_resp = acc_api.account_get()
                except Exception:
                    messages.error(
                        request,
                        "Dropbox Sign authentication failed (401). Check API key configuration."
                    )
                    return redirect("esign-new")
                acc = account_resp.account                  
                quotas = getattr(acc, "quotas", None) 

                print("quotas:", quotas)

                if quotas and getattr(quotas, "api_signature_requests_left", None) == 0:
                    messages.error(
                        request,
                        "اعتبار درخواست امضا (API) شما صفر است: api_signature_requests_left=0"
                    )
                    return redirect("esign-new") 
            agr = ContractModel.objects.create(
                user_id=request.user,
                full_name=form.cleaned_data["my_full_name"],
                first_email=form.cleaned_data["my_email"],
                second_email=form.cleaned_data["other_email"],
            )
            cfg = get_dropbox_sign_config_or_redirect(request)
            if cfg is None:
                return redirect("esign-new")
            with ApiClient(cfg) as api_client:
                sig_api = apis.SignatureRequestApi(api_client)
                data = models.SignatureRequestCreateEmbeddedRequest(
                    client_id=CLIENT_ID,
                    title="Sample Agreement",
                    subject="Please sign this agreement",
                    message="Thanks!",
                    signers=[
                        models.SubSignatureRequestSigner(
                            name=agr.full_name,
                            email_address=agr.first_email,
                            order=0,
                        ),
                        models.SubSignatureRequestSigner(
                            name="Counterparty",
                            email_address=agr.second_email,
                            order=1,
                        ),
                    ],
                    files=[open(
                        os.path.join(
                            os.path.dirname(__file__),
                            "static", "contracts", "contract.pdf"
                        ), "rb"
                    )],
                    test_mode=True,     
                    use_text_tags=True,
                    hide_text_tags=True,
                )
                try:
                    resp = sig_api.signature_request_create_embedded(data)
                except Exception:
                    messages.error(
                        request,
                        "Failed to create signature request. Verify CLIENT_ID and API key."
                    )
                    return redirect("esign-new")
                hs_req = resp.signature_request
                agr.hs_request_id = hs_req.signature_request_id
                agr.hs_first_signature_id = hs_req.signatures[0].signature_id
                agr.save()
            return redirect("esign-form", pk=agr.id)
    else:
        form = ContractForm()
    return render(request, "contracts/contractnew.html", {"form": form})

@login_required
def contractFormView(request, pk):
    agr = get_object_or_404(ContractModel, pk=pk, user_id=request.user)
    cfg = get_dropbox_sign_config_or_redirect(request)
    if cfg is None:
        return redirect("esign-new")
    with ApiClient(cfg) as api_client:
        emb_api = apis.EmbeddedApi(api_client)
        resp = emb_api.embedded_sign_url(agr.hs_first_signature_id)
        sign_url = resp.embedded.sign_url   # URL امضا داخل iframe
    cfg = get_dropbox_sign_config_or_redirect(request)
    if cfg is None:
        return redirect("esign-new")
    with ApiClient(cfg) as api_client:
        acc_api = apis.AccountApi(api_client)
        try:
            account = acc_api.account_get()
            print(account)
        except Exception:
            messages.warning(request, "Could not fetch account info from Dropbox Sign.")
    return render(request, "contracts/sign.html", {"agreement": agr, "sign_url": sign_url, "CLIENT_ID": CLIENT_ID})


@login_required
def contractSuccessView(request, pk):
    agr = get_object_or_404(ContractModel, pk=pk, user_id=request.user)
    agr.status = "user_signed"
    agr.save()
    return render(request, "contracts/success.html", {"agreement": agr})

@login_required
def contractCancelView(request, pk):
    return render(request, "contracts/cancel.html")

@login_required
def contractDownloadView(request, pk):
    """"سعی می‌کند PDF نهایی را دانلود کند (اگر هر دو امضا تکمیل شده باشد)."""
    from django.http import HttpResponse
    agr = get_object_or_404(ContractModel, pk=pk, user_id=request.user)
    cfg = get_dropbox_sign_config_or_redirect(request)
    if cfg is None:
        return redirect("esign-new")
    with ApiClient(cfg) as api_client:
        sig_api = apis.SignatureRequestApi(api_client)
        # اگر کامل شده باشد، فایل‌ها را می‌دهد:
        file_bytes = sig_api.signature_request_files(
            signature_request_id =agr.hs_request_id,
            file_type="pdf",
        )
        resp = HttpResponse(file_bytes, content_type="application/pdf")
        resp["Content-Disposition"] = f'attachment; filename="agreement-{agr.id}.pdf"'
        return resp


