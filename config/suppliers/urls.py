from django.urls import path
from . import views

urlpatterns = [
    path('', views.supplier_list, name='supplier_list'),
    path('edit/<int:pk>/', views.supplier_edit, name='supplier_edit'),
    path('delete/<int:pk>/', views.supplier_delete, name='supplier_delete'),
]