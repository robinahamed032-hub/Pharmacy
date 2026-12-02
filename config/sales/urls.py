from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('pos/', views.pos_billing, name='pos_billing'),
    path('history/', views.sale_list, name='sales_history'),
    path('salesman-report/', views.salesman_report, name='salesman_report'),
    path('invoice/<str:invoice_no>/', views.invoice_detail, name='invoice_detail'),
    path('return/<int:sale_id>/', views.sale_return, name='sale_return'),
]