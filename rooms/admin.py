from django.contrib import admin
from .models import RoomCategory, Room


@admin.register(RoomCategory)
class RoomCategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('id', 'number', 'name', 'category', 'capacity', 'price_per_hour', 'is_available')
    list_filter = ('category', 'is_available')
    search_fields = ('number', 'name')