from django.contrib import admin
from django.urls import path
from django.urls import include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/auth/', include('apps.users.urls')),
    path('api/users/', include('apps.users.urls')),
    path('api/core/', include('apps.core.urls')),
    # Customers (CRUD)
    path('api/v1/customers/', include('apps.customers.urls')),
]
