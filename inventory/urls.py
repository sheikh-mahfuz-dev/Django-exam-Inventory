from django.urls import path
from . views import product_list, product_add, movement_list, details, delete_product, update_product


urlpatterns = [
    path("",product_list, name="product_list"),
    path("products/add/", product_add, name="product_add"),
    path("movements/", movement_list, name="movement_list"),
    path("products/<int:id>/", details, name="product_details"),
    path("products/<int:id>/delete/",delete_product, name="delete_product"),
    path('update/<int:id>/', update_product, name='update_product'),
]
