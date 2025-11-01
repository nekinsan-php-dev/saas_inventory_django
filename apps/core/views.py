from rest_framework import viewsets, permissions
from apps.core.models import Brand, Unit, Category
from apps.core.serializers.brand_serializer import BrandSerializer
from apps.core.serializers.unit_serializer import UnitSerializer
from apps.core.serializers.category_serializer import CategorySerializer


class BrandViewSet(viewsets.ModelViewSet):
    """
    CRUD operations for Brand — tenant-specific and user-tracked.
    """
    serializer_class = BrandSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Brand.objects.filter(tenant=self.request.user.tenant).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(
            tenant=self.request.user.tenant,
            created_by=self.request.user
        )


class UnitViewSet(viewsets.ModelViewSet):
    """
    CRUD operations for Unit — tenant-specific and user-tracked.
    """
    serializer_class = UnitSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Unit.objects.filter(tenant=self.request.user.tenant).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(
            tenant=self.request.user.tenant,
            created_by=self.request.user
        )


class CategoryViewSet(viewsets.ModelViewSet):
    """
    CRUD operations for Category — supports parent-child nesting.
    """
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Category.objects.filter(tenant=self.request.user.tenant).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(
            tenant=self.request.user.tenant,
            created_by=self.request.user
        )
