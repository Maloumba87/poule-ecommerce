from django.contrib import admin
from .models import Product, ProductOption, Specificity, Order, OrderItem

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'base_price', 'created_at')

@admin.register(ProductOption)
class ProductOptionAdmin(admin.ModelAdmin):
    list_display = ('product', 'name', 'value', 'price_adjustment')

@admin.register(Specificity)
class SpecificityAdmin(admin.ModelAdmin):
    list_display = ('product', 'name', 'value')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'email', 'total', 'created_at', 'status')
    readonly_fields = ('created_at',)

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'selected_option', 'quantity', 'price_at_purchase')