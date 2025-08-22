from django.shortcuts import render
from django.contrib.auth.models import User
from django.contrib.auth import login, logout
from django.shortcuts import redirect
from django.views.decorators.http import require_http_methods
from django.contrib import messages
from django.http import HttpResponse
# Create your views here.

# @require_http_methods(["POST"])
def registerView(request):
    if request.method=="POST":
        username=request.POST.get("reg_username")
        password1=request.POST.get("reg_password1")
        password2=request.POST.get("reg_password2")
        # return HttpResponse(f"{username} - {password1} - {password2}" )
        if password1 != password2:
            messages.error(request,'پسوردها باید مطابقت داشته باشند')
            return redirect("register")
        if User.objects.filter(username=username).exists():
            messages.error(request, 'کاربر از قبل وجود دارد')
            return redirect('register')
        if username and password1 and password1==password2:
            user=User.objects.create_user(username=username, password=password1)
            login(request, user)
            return redirect('esign-new')
    return render(request, 'account/register.html')
