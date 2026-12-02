from django.contrib import admin
from .models import Medicine

@admin.register(Medicine)
class MedicineAdmin(admin.ModelAdmin):
    list_display = ('name', 'generic_name', 'supplier', 'purchase_price', 'selling_price', 'stock_quantity', 'expiry_date')
    search_fields = ('name', 'generic_name')
    list_filter = ('supplier', 'expiry_date')