from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.core.views import BrandViewSet, UnitViewSet, CategoryViewSet

router = DefaultRouter()
router.register(r'brands', BrandViewSet, basename='brand')
router.register(r'units', UnitViewSet, basename='unit')
router.register(r'categories', CategoryViewSet, basename='category')

urlpatterns = [
    path('', include(router.urls)),
]
