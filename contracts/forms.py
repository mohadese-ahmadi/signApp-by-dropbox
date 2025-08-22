from django import forms
from .models import ContractModel
class ContractForm(forms.Form):
    my_full_name = forms.CharField(label="نام و نام خانوادگی شما")
    my_email = forms.EmailField(label="ایمیل شما")
    other_email = forms.EmailField(label="ایمیل طرف مقابل")