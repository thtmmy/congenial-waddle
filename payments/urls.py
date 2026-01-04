from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('methods/', views.payment_methods_list, name='methods_list'),
    path('create/<int:booking_id>/', views.payment_create, name='create'),
    path('<int:pk>/', views.payment_detail, name='detail'),
    path('<int:pk>/verify/', views.payment_verify, name='verify'),
    path('pending/', views.pending_payments, name='pending'),
]