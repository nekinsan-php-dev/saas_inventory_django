from rest_framework import serializers
from .models import User
from apps.core.models import Tenant


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    parent_id = serializers.IntegerField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = ['id', 'name', 'email', 'password', 'phone', 'parent_id']

    def create(self, validated_data):
        parent_id = validated_data.pop('parent_id', None)
        parent_user = None

        if parent_id:
            try:
                parent_user = User.objects.get(id=parent_id)
                tenant = parent_user.tenant  # child belongs to same tenant
            except User.DoesNotExist:
                raise serializers.ValidationError({"parent_id": "Invalid parent user."})
        else:
            # ✅ Create a new tenant automatically for top-level user
            user_name = validated_data['name'].strip().replace(" ", "").lower()
            email_prefix = validated_data['email'].split('@')[0]
            tenant_name = f"{user_name or email_prefix}_tenant"

            tenant = Tenant.objects.create(name=tenant_name)

            # Mark owner explicitly
            validated_data['is_owner'] = True
            validated_data['is_staff'] = False  # SaaS owner, not Django staff

        # ✅ Create the user (either owner or child)
        user = User.objects.create_user(
            email=validated_data['email'],
            name=validated_data['name'],
            password=validated_data['password'],
            phone=validated_data.get('phone', ''),
            tenant=tenant,
            parent=parent_user,
            is_owner=validated_data.get('is_owner', False),
            is_staff=validated_data.get('is_staff', False),
        )

        return user


class UserSerializer(serializers.ModelSerializer):
    tenant = serializers.StringRelatedField()

    class Meta:
        model = User
        fields = ['id', 'name', 'email', 'phone', 'tenant', 'is_active', 'is_staff']
