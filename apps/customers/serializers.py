from rest_framework import serializers
from .models import Customer

class CustomerSerializer(serializers.ModelSerializer):
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.name', read_only=True)

    class Meta:
        model = Customer
        fields = [
            'id', 'tenant', 'tenant_name', 'created_by', 'created_by_name',
            'name', 'email', 'phone', 'address', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['tenant', 'created_by', 'created_at', 'updated_at']
