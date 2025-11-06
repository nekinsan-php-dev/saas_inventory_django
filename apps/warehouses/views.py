from rest_framework import generics, permissions, status
from rest_framework.response import Response
from django.db import transaction
from apps.utils.response_mixin import ResponseMixin  # Optional custom response handler
from .models import Warehouse
from .serializers import WarehouseSerializer


class WarehouseListCreateView(ResponseMixin, generics.ListCreateAPIView):
    """
    GET → List all warehouses
    POST → Create a new warehouse
    """
    serializer_class = WarehouseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        tenant = getattr(self.request.user, 'tenant', None)
        if tenant:
            return Warehouse.objects.filter(tenant=tenant, is_active=True)
        return Warehouse.objects.filter(is_active=True)

    @transaction.atomic
    def perform_create(self, serializer):
        user = self.request.user
        tenant = getattr(user, 'tenant', None)
        serializer.save(created_by=user, tenant=tenant)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return self.success_response(
            message="Warehouse created successfully.",
            data=serializer.data,
            code=status.HTTP_201_CREATED
        )


class WarehouseDetailView(ResponseMixin, generics.RetrieveUpdateDestroyAPIView):
    """
    GET → Retrieve a single warehouse
    PUT/PATCH → Update warehouse
    DELETE → Soft delete warehouse (set is_active=False)
    """
    serializer_class = WarehouseSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'pk'

    def get_queryset(self):
        tenant = getattr(self.request.user, 'tenant', None)
        if tenant:
            return Warehouse.objects.filter(tenant=tenant, is_active=True)
        return Warehouse.objects.filter(is_active=True)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_active = False
        instance.save()
        return self.success_response(message="Warehouse deactivated successfully.")
