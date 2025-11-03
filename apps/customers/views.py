from rest_framework import generics, permissions, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from django.db import transaction
from .models import Customer
from .serializers import CustomerSerializer
from apps.utils.response_mixin import ResponseMixin


class CustomerListCreateView(ResponseMixin, generics.ListCreateAPIView):
    """
    List and Create customers for the current tenant.
    Includes validation, error handling, and standardized responses.
    """
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        tenant = getattr(self.request.user, 'tenant', None)
        if tenant:
            return Customer.objects.filter(tenant=tenant, is_active=True)
        return Customer.objects.none()

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        try:
            user = request.user
            tenant = getattr(user, 'tenant', None)
            if not tenant:
                return self.error_response(
                    message="Tenant not found for the current user.",
                    code=status.HTTP_400_BAD_REQUEST
                )

            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(tenant=tenant, created_by=user)

            return self.success_response(
                message="Customer created successfully.",
                data=serializer.data,
                code=status.HTTP_201_CREATED
            )
        except ValidationError as e:
            return self.error_response(
                message="Invalid data.",
                errors=e.detail,
                code=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return self.error_response(
                message=f"Unexpected error: {str(e)}",
                code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    def list(self, request, *args, **kwargs):
        try:
            response = super().list(request, *args, **kwargs)
            return self.success_response(
                message="Customer list fetched successfully.",
                data=response.data
            )
        except Exception as e:
            return self.error_response(
                message=f"Error fetching customers: {str(e)}",
                code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class CustomerDetailView(ResponseMixin, generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, Update, or Soft Delete customer.
    Includes validation, error handling, and standardized responses.
    """
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = 'pk'

    def get_queryset(self):
        tenant = getattr(self.request.user, 'tenant', None)
        if tenant:
            return Customer.objects.filter(tenant=tenant, is_active=True)
        return Customer.objects.none()

    def retrieve(self, request, *args, **kwargs):
        try:
            response = super().retrieve(request, *args, **kwargs)
            return self.success_response(
                message="Customer details fetched successfully.",
                data=response.data
            )
        except Customer.DoesNotExist:
            return self.error_response(
                message="Customer not found.",
                code=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return self.error_response(
                message=f"Error retrieving customer: {str(e)}",
                code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        try:
            response = super().update(request, *args, **kwargs)
            return self.success_response(
                message="Customer updated successfully.",
                data=response.data
            )
        except ValidationError as e:
            return self.error_response(
                message="Invalid data.",
                errors=e.detail,
                code=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return self.error_response(
                message=f"Error updating customer: {str(e)}",
                code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            instance.is_active = False  # Soft delete
            instance.save()
            return self.success_response(
                message="Customer deactivated successfully."
            )
        except Customer.DoesNotExist:
            return self.error_response(
                message="Customer not found.",
                code=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return self.error_response(
                message=f"Error deleting customer: {str(e)}",
                code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
