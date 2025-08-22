from django.db import models
from django.contrib.auth.models import User
import uuid
# Create your models here.
class ContractModel(models.Model):
    id=models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user_id=models.ForeignKey(User, on_delete= models.CASCADE, related_name='first_user')
    full_name=models.CharField(max_length=30)
    first_email=models.EmailField()
    second_email=models.EmailField()
    hs_request_id =models.CharField(max_length=100, blank=True)
    hs_first_signature_id =models.CharField(max_length=100, blank=True)
    status=models.CharField(max_length=30, default='created')
    created_at=models.DateTimeField(auto_now_add=True)