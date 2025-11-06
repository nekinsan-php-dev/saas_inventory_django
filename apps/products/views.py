from rest_framework import generics, permissions, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from django.db import transaction
from apps.products.models import Product, ProductImage, ProductVariant
from apps.products.serializers import (
    ProductSerializer,
    ProductImageSerializer,
    ProductVariantSerializer,
)
from apps.utils.response_mixin import ResponseMixin


class ProductListCreateView(ResponseMixin, generics.ListCreateAPIView):
    """
    List and Create products for the current tenant.
    """
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        tenant = getattr(self.request.user, 'tenant', None)
        if tenant:
            return Product.objects.filter(tenant=tenant, is_active=True)
        return Product.objects.filter(is_active=True)

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        try:
            user = request.user
            tenant = getattr(user, 'tenant', None)

            serializer = self.get_serializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            serializer.save(created_by=user, tenant=tenant)

            return self.success_response(
                message="Product created successfully.",
                data=serializer.data,
                code=status.HTTP_201_CREATED
            )
        except ValidationError as e:
            return self.error_response("Invalid data.", errors=e.detail, code=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return self.error_response(f"Unexpected error: {str(e)}", code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def list(self, request, *args, **kwargs):
        try:
            response = super().list(request, *args, **kwargs)
            return self.success_response("Product list fetched successfully.", data=response.data)
        except Exception as e:
            return self.error_response(f"Error fetching products: {str(e)}", code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ProductDetailView(ResponseMixin, generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = 'pk'

    def get_queryset(self):
        tenant = getattr(self.request.user, 'tenant', None)
        if tenant:
            return Product.objects.filter(tenant=tenant, is_active=True)
        return Product.objects.filter(is_active=True)

    def retrieve(self, request, *args, **kwargs):
        try:
            response = super().retrieve(request, *args, **kwargs)
            return self.success_response("Product details fetched successfully.", data=response.data)
        except Product.DoesNotExist:
            return self.error_response("Product not found.", code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return self.error_response(f"Error retrieving product: {str(e)}", code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        try:
            response = super().update(request, *args, **kwargs)
            return self.success_response("Product updated successfully.", data=response.data)
        except ValidationError as e:
            return self.error_response("Invalid data.", errors=e.detail, code=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return self.error_response(f"Error updating product: {str(e)}", code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            instance.is_active = False
            instance.save()
            return self.success_response("Product deactivated successfully.")
        except Product.DoesNotExist:
            return self.error_response("Product not found.", code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return self.error_response(f"Error deleting product: {str(e)}", code=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ---------------------------- VARIANTS --------------------------------

class ProductVariantListCreateView(ResponseMixin, generics.ListCreateAPIView):
    """
    List and create product variants for a given product.
    Automatically records price history.
    """
    serializer_class = ProductVariantSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        product_id = self.kwargs.get('product_id')
        return ProductVariant.objects.filter(product_id=product_id, is_active=True)

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        try:
            user = request.user
            tenant = getattr(user, 'tenant', None)
            product_id = self.kwargs.get('product_id')

            data = request.data.copy()
            data['product'] = product_id
            data['tenant'] = tenant.id if tenant else None
            data['created_by'] = user.id

            serializer = self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)
            serializer.save()

            return self.success_response(
                message="Product variant created successfully.",
                data=serializer.data,
                code=status.HTTP_201_CREATED
            )
        except ValidationError as e:
            return self.error_response("Invalid data.", errors=e.detail, code=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return self.error_response(f"Error creating variant: {str(e)}", code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ProductVariantDetailView(ResponseMixin, generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update, or delete a product variant.
    Automatically tracks price changes in PriceHistory.
    """
    serializer_class = ProductVariantSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = 'pk'

    def get_queryset(self):
        return ProductVariant.objects.filter(is_active=True)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        try:
            response = super().update(request, *args, **kwargs)
            return self.success_response("Variant updated successfully.", data=response.data)
        except ValidationError as e:
            return self.error_response("Invalid data.", errors=e.detail, code=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return self.error_response(f"Error updating variant: {str(e)}", code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            instance.is_active = False
            instance.save()
            return self.success_response("Variant deactivated successfully.")
        except ProductVariant.DoesNotExist:
            return self.error_response("Variant not found.", code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return self.error_response(f"Error deleting variant: {str(e)}", code=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ---------------------------- IMAGES --------------------------------

class ProductImageListCreateView(ResponseMixin, generics.ListCreateAPIView):
    serializer_class = ProductImageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        product_id = self.kwargs.get('product_id')
        return ProductImage.objects.filter(product_id=product_id)

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        try:
            product_id = self.kwargs.get('product_id')
            product = Product.objects.get(pk=product_id)

            data = request.data.copy()
            data['product'] = product.id

            serializer = self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)
            serializer.save(product=product)

            return self.success_response(
                message="Product image uploaded successfully.",
                data=serializer.data,
                code=status.HTTP_201_CREATED
            )
        except Product.DoesNotExist:
            return self.error_response("Product not found.", code=status.HTTP_404_NOT_FOUND)
        except ValidationError as e:
            return self.error_response("Invalid data.", errors=e.detail, code=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return self.error_response(f"Unexpected error: {str(e)}", code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ProductImageDetailView(ResponseMixin, generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProductImageSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = 'pk'

    def get_queryset(self):
        return ProductImage.objects.all()

    def destroy(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            instance.delete()
            return self.success_response("Product image deleted successfully.")
        except ProductImage.DoesNotExist:
            return self.error_response("Product image not found.", code=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return self.error_response(f"Error deleting image: {str(e)}", code=status.HTTP_500_INTERNAL_SERVER_ERROR)
