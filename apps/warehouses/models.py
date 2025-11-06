from django.db import models

# Create your models here.
from django.db import models
from django.utils import timezone
from apps.core.models import Tenant
from apps.users.models import User

class Warehouse(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='warehouses', null=True, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_warehouses')
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=255)
    address = models.TextField(null=True, blank=True)
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'warehouses_warehouse'
        ordering = ['-created_at']

    def __str__(self):
        return self.name
