from django.contrib import admin
from django.urls import path
from django.urls import include
from django.conf import settings          
from django.conf.urls.static import static 
# urlpatterns = [
#     path('admin/', admin.site.urls),
#     path('api/v1/auth/', include('apps.users.urls')),
#     path('api/users/', include('apps.users.urls')),
#     path('api/core/', include('apps.core.urls')),
    
#     # Customers
#     path('api/v1/', include('apps.customers.urls')),
#     # Products
#     path('api/v1/', include('apps.products.urls')),
#     #Warehouses
#     path('api/v1/', include('apps.warehouses.urls')),

# ]



urlpatterns = [
    path('admin/', admin.site.urls),

    # Versioned API prefix
    path('api/v1/', include([
        path('auth/', include('apps.users.urls')),
        path('core/', include('apps.core.urls')),
        path('customers/', include('apps.customers.urls')),
        path('products/', include('apps.products.urls')),
        path('warehouses/', include('apps.warehouses.urls')),
    ])),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
