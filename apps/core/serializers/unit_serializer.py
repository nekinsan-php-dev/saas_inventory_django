from rest_framework import serializers
from apps.core.models import Unit

class UnitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit
        fields = '__all__'
        read_only_fields = ['tenant', 'created_by', 'created_at', 'updated_at']
