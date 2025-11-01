from django.db import models
from django.utils import timezone
from datetime import timedelta
from django.conf import settings


# ===========================
# 🧾 PLAN MODEL
# ===========================
class Plan(models.Model):
    BILLING_CYCLE_CHOICES = [
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('yearly', 'Yearly'),
    ]

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
    ]

    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    billing_cycle = models.CharField(
        max_length=10,
        choices=BILLING_CYCLE_CHOICES,
        default='monthly'
    )
    trial_days = models.PositiveIntegerField(default=0)
    max_users = models.PositiveIntegerField(default=1)
    product_limit = models.PositiveIntegerField(default=100)
    featured = models.BooleanField(default=False)
    features = models.JSONField(blank=True, null=True)
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='active'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.billing_cycle})"

    @property
    def is_trial_plan(self):
        """Return True if this plan is meant for trial usage."""
        return self.trial_days > 0 and self.price == 0


# ===========================
# 🏢 TENANT MODEL
# ===========================
class Tenant(models.Model):
    name = models.CharField(max_length=255)
    domain = models.CharField(max_length=255, unique=True, blank=True, null=True)
    subscription_plan = models.ForeignKey(
        Plan,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='tenants'
    )
    subscription_starts_at = models.DateTimeField(null=True, blank=True)
    subscription_ends_at = models.DateTimeField(null=True, blank=True)
    on_trial = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ✅ Subscription validation logic
    def has_active_plan(self):
        """Return True if tenant has an active subscription plan."""
        if not self.is_active:
            return False

        if not self.subscription_plan or self.subscription_plan.status != 'active':
            return False

        # Expiry check
        if self.subscription_ends_at and self.subscription_ends_at < timezone.now():
            return False

        return True

    def start_trial(self, plan: Plan):
        """Initialize a trial subscription for this tenant."""
        self.subscription_plan = plan
        self.subscription_starts_at = timezone.now()
        self.subscription_ends_at = timezone.now() + timedelta(days=plan.trial_days)
        self.on_trial = True
        self.save()

    def activate_plan(self, plan: Plan, duration_days: int):
        """Activate a paid plan for this tenant."""
        self.subscription_plan = plan
        self.subscription_starts_at = timezone.now()
        self.subscription_ends_at = timezone.now() + timedelta(days=duration_days)
        self.on_trial = False
        self.is_active = True
        self.save()

    def deactivate(self):
        """Deactivate tenant subscription."""
        self.is_active = False
        self.save()

    def __str__(self):
        return self.name


# ===========================
# 🏷️ BRAND MODEL
# ===========================
class Brand(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='brands')
    name = models.CharField(max_length=255)
    image = models.ImageField(upload_to='brand_logos/', blank=True, null=True)
    primary_color = models.CharField(max_length=7, default='#000000')  # Hex color code
    secondary_color = models.CharField(max_length=7, default='#FFFFFF')  # Hex color code
    created_by = models.ForeignKey(  # ✅ Track who created this tenant
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='brands_created'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.tenant.name})"


# ===========================
# ⚖️ UNIT MODEL
# ===========================
class Unit(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='units')
    name = models.CharField(max_length=100)
    abbreviation = models.CharField(max_length=20)
    created_by = models.ForeignKey(  # ✅ Track who created this tenant
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='units_created'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.abbreviation})"


# ===========================
# 🗂️ CATEGORY MODEL (NESTED)
# ===========================
class Category(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='categories')
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='subcategories'
    )
    image = models.ImageField(upload_to='category_images/', blank=True, null=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(  # ✅ Track who created this tenant
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='categories_created'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('tenant', 'name', 'parent')
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        if self.parent:
            return f"{self.parent.name} → {self.name}"
        return f"{self.name}"

    def get_full_path(self):
        """Return full hierarchical path, e.g., 'Electronics > Mobiles > Android'"""
        names = [self.name]
        parent = self.parent
        while parent:
            names.insert(0, parent.name)
            parent = parent.parent
        return " > ".join(names)

    def get_level(self):
        """Return depth level in the hierarchy (root=0)."""
        level = 0
        parent = self.parent
        while parent:
            level += 1
            parent = parent.parent
        return level
