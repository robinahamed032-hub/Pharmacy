from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('register/', views.register_salesman, name='register'),
    path('salesmen/', views.salesman_list, name='salesman_list'),
    path('branches/', views.branch_list, name='branch_list'),
]