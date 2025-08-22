from django.urls import path
from . import views as v
urlpatterns=[
    path('new/',v.contractNewView, name='esign-new'),
    path('<uuid:pk>/sign/',v.contractFormView, name='esign-form'),
    path('<uuid:pk>/success/',v.contractSuccessView, name='esign-success'),
    path('<uuid:pk>/cancel/',v.contractCancelView, name='esign-cancel'),
    path('<uuid:pk>/cancel/',v.contractDownloadView, name='esign-download'),
]