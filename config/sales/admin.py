from django.contrib import admin
from .models import Sale, SaleItem

class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 0

@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ('invoice_no', 'salesman', 'customer', 'grand_total', 'paid_amount', 'due_amount', 'created_at')
    search_fields = ('invoice_no', 'salesman__username')
    list_filter = ('salesman', 'created_at')
    inlines = [SaleItemInline]