from django.contrib import admin
from .models import Booking

# admin потрібен для зручного керування бронюваннями в адмінці


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'customer_name',
        'customer_email',
        'room',
        'start_datetime',
        'end_datetime',
        'status',
        'created_at',
    )
    list_filter = ('status', 'room')
    search_fields = ('customer_name', 'customer_email')
    list_editable = ('status',)