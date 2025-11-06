from django.urls import path
from apps.products.views import (
    ProductListCreateView, ProductDetailView,
    ProductImageListCreateView, ProductImageDetailView
)

urlpatterns = [
    # Product endpoints
    path('', ProductListCreateView.as_view(), name='product-list-create'),
    path('<int:pk>/', ProductDetailView.as_view(), name='product-detail'),

    # Product images endpoints
    path('<int:product_id>/images/', ProductImageListCreateView.as_view(), name='product-image-list-create'),
    path('images/<int:pk>/', ProductImageDetailView.as_view(), name='product-image-detail'),
]
