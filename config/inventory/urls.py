from django.urls import path
from . import views

urlpatterns = [
    path('', views.medicine_list, name='medicine_list'),
    path('add/', views.medicine_create, name='medicine_create'),
    path('edit/<int:pk>/', views.medicine_update, name='medicine_update'),
    path('delete/<int:pk>/', views.medicine_delete, name='medicine_delete'),
    path('transfer/', views.stock_transfer, name='stock_transfer'),
    path('transfer/approve/<int:pk>/', views.approve_transfer, name='approve_transfer'),
    path('transfer/reject/<int:pk>/', views.reject_transfer, name='reject_transfer'),
    path('export-csv/', views.export_inventory_csv, name='export_inventory_csv'),
]