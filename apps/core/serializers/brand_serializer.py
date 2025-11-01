from rest_framework import serializers
from apps.core.models import Brand

class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = '__all__'
        read_only_fields = ['tenant', 'created_by', 'created_at', 'updated_at']
