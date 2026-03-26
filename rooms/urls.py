from django.urls import path
from .views import room_list_view, room_detail_view

urlpatterns = [
    path('', room_list_view, name='room_list'),
    path('<int:pk>/', room_detail_view, name='room_detail'),
]