from django.apps import AppConfig

class ProductsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.products'   # 👈 VERY IMPORTANT
    verbose_name = 'Products'
