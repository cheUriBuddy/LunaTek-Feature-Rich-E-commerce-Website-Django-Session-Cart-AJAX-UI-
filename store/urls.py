from django.urls import path
from . import views

urlpatterns = [
    path('', views.shop, name='shop'),
    path('product/<int:id>/', views.product_detail, name='product'),
    path('add/<int:id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart, name='cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('increase/<int:id>/', views.increase_qty, name='increase_qty'),
    path('decrease/<int:id>/', views.decrease_qty, name='decrease'),
    path('buy-now/<int:id>/', views.buy_now, name='buy_now'),
    path('remove/<int:id>/', views.remove_from_cart, name='remove'),
        path('success/', views.success, name='success'),
    path('buy-now/<int:id>/', views.buy_now, name='buy_now'),
    path('search/', views.search_api, name='search_api'),
]