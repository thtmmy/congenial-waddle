from django.urls import path
from . import views

app_name = 'talent'

urlpatterns = [
    path('', views.talent_list, name='list'),
    path('<int:pk>/', views.talent_detail, name='detail'),
    path('<int:talent_id>/favorite/', views.toggle_favorite, name='toggle_favorite'),
    path('favorites/', views.favorite_list, name='favorites'),
]