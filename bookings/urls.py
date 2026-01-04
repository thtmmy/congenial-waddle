from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
    path('', views.booking_list, name='list'),
    path('create/<int:talent_id>/', views.booking_create, name='create'),
    path('<int:pk>/', views.booking_detail, name='detail'),
    path('<int:pk>/update/', views.booking_update, name='update'),
    path('<int:pk>/message/', views.booking_message, name='message'),
    path('<int:pk>/update-status/', views.booking_update_status, name='update_status'),
    path('bookmembershipcard/', views.bookmembershipcard, name='bookmembershipcard'),
]