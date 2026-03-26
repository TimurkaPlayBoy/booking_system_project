from django.urls import path
from .views import (
    booking_create_view,
    booking_success_view,
    my_bookings_view,
    edit_booking_view,
    cancel_booking_view,
    check_availability_view,
    room_availability_view,
)

urlpatterns = [
    path('create/<int:room_id>/', booking_create_view, name='booking_create'),
    path('success/', booking_success_view, name='booking_success'),
    path('my/', my_bookings_view, name='my_bookings'),
    path('edit/<int:booking_id>/', edit_booking_view, name='edit_booking'),
    path('cancel/<int:booking_id>/', cancel_booking_view, name='cancel_booking'),
    path('check-availability/', check_availability_view, name='check_availability'),
    path('availability/<int:room_id>/', room_availability_view, name='room_availability'),
]