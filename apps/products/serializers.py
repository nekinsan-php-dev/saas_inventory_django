from rest_framework import serializers
from apps.products.models import Product, ProductImage, PriceHistory, ProductVariant


class ProductImageSerializer(serializers.ModelSerializer):
    product_id = serializers.IntegerField(source='product.id', read_only=True)

    class Meta:
        model = ProductImage
        fields = ['id', 'product_id', 'image', 'caption', 'created_at', 'updated_at']
        read_only_fields = ['id', 'product_id', 'created_at', 'updated_at']


class ProductVariantSerializer(serializers.ModelSerializer):
    """
    Handles product variants with price tracking.
    """
    class Meta:
        model = ProductVariant
        fields = [
            'id', 'tenant', 'product', 'created_by', 'sku', 'name',
            'purchase_price', 'selling_price', 'attributes',
            'reorder_level', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def create(self, validated_data):
        variant = super().create(validated_data)
        # Save initial price history
        PriceHistory.objects.create(
            product=variant.product,
            variant=variant,
            new_purchase_price=variant.purchase_price,
            new_selling_price=variant.selling_price
        )
        return variant

    def update(self, instance, validated_data):
        old_purchase = instance.purchase_price
        old_selling = instance.selling_price

        variant = super().update(instance, validated_data)

        # Check for price change
        if (
            variant.purchase_price != old_purchase or
            variant.selling_price != old_selling
        ):
            PriceHistory.objects.create(
                product=variant.product,
                variant=variant,
                old_purchase_price=old_purchase,
                old_selling_price=old_selling,
                new_purchase_price=variant.purchase_price,
                new_selling_price=variant.selling_price,
            )
        return variant


class ProductSerializer(serializers.ModelSerializer):
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    variants = ProductVariantSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'tenant', 'tenant_name', 'created_by', 'created_by_name',
            'brand', 'category', 'unit', 'name', 'description',
            'tax_rate', 'is_variant', 'is_active',
            'created_at', 'updated_at', 'images', 'variants'
        ]
        read_only_fields = ['id', 'tenant', 'created_at', 'updated_at']
