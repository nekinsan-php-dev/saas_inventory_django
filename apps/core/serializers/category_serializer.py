from rest_framework import serializers
from apps.core.models import Category

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'
        read_only_fields = ['tenant', 'created_by', 'created_at', 'updated_at']
