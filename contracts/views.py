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
            cfg = Configuration(api_key=API_KEY)
            with ApiClient(cfg) as api_client:
                acc_api = apis.AccountApi(api_client)
                account_resp = acc_api.account_get()       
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
            cfg = Configuration(api_key=API_KEY)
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
                resp = sig_api.signature_request_create_embedded(data)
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
    cfg = Configuration(api_key=API_KEY)
    with ApiClient(cfg) as api_client:
        emb_api = apis.EmbeddedApi(api_client)
        resp = emb_api.embedded_sign_url(agr.hs_first_signature_id)
        sign_url = resp.embedded.sign_url   # URL امضا داخل iframe
    cfg = Configuration(api_key=settings.DROPBOX_SIGN_API_KEY)
    with ApiClient(cfg) as api_client:
        acc_api = apis.AccountApi(api_client)
        account = acc_api.account_get()
        print(account)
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
    cfg = Configuration(api_key=API_KEY)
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


