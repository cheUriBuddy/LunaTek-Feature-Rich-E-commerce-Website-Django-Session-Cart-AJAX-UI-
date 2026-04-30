from django.contrib import admin
from .models import Product, ProductImage, Order, OrderItem, Category




class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3


class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'category']
    list_filter = ['category']
    search_fields = ['name']


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer_name', 'phone', 'created_at')
    inlines = [OrderItemInline]


admin.site.register(Product, ProductAdmin)
admin.site.register(ProductImage)
admin.site.register(Order, OrderAdmin)
admin.site.register(OrderItem)
admin.site.register(Category)