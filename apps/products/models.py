from django.db import models
from django.utils import timezone
from apps.core.models import Tenant, Brand, Category, Unit
from apps.users.models import User


# -------------------- PRODUCT --------------------
class Product(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='products')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_products')

    name = models.CharField(max_length=255)
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name='brand_products')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='category_products')
    unit = models.ForeignKey(Unit, on_delete=models.CASCADE, related_name='unit_products')


    description = models.TextField(null=True, blank=True)
    tax_rate = models.IntegerField(default=0)
    is_variant = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'products_product'
        ordering = ['-created_at']

    def __str__(self):
        return self.name


# -------------------- PRODUCT VARIANT --------------------
class ProductVariant(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='product_variants')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_variants')

    sku = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=255)
    purchase_price = models.DecimalField(max_digits=15, decimal_places=4, default=0)
    selling_price = models.DecimalField(max_digits=15, decimal_places=4, default=0)
    attributes = models.JSONField(null=True, blank=True)
    reorder_level = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'product_variants'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.sku})"


# -------------------- PRODUCT IMAGE --------------------
class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='product_images/', blank=True, null=True)
    caption = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'products_product_image'
        ordering = ['-created_at']

    def __str__(self):
        return f"Image for {self.product.name}"


# -------------------- PRICE HISTORY --------------------
class PriceHistory(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='price_histories')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='price_histories')
    product_variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE, null=True, blank=True, related_name='price_histories')

    new_purchase_price = models.DecimalField(max_digits=15, decimal_places=4, default=0)
    new_selling_price = models.DecimalField(max_digits=15, decimal_places=4, default=0)

    changed_at = models.DateTimeField(auto_now_add=True)
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='price_changes')

    class Meta:
        db_table = 'price_histories'
        ordering = ['-changed_at']

    def __str__(self):
        if self.product_variant:
            return f"Price history for {self.product.name} - {self.product_variant.name}"
        return f"Price history for {self.product.name}"
