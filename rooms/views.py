from django.db.models import Q
from django.shortcuts import render, get_object_or_404
from .models import Room, RoomCategory


def room_list_view(request):
    rooms = Room.objects.select_related('category').all()
    categories = RoomCategory.objects.all()

    search_query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '').strip()
    min_capacity = request.GET.get('min_capacity', '').strip()
    available_only = request.GET.get('available_only', '').strip()

    if search_query:
        rooms = rooms.filter(
            Q(name__icontains=search_query) |
            Q(number__icontains=search_query)
        )

    if category_id:
        rooms = rooms.filter(category_id=category_id)

    if min_capacity:
        rooms = rooms.filter(capacity__gte=min_capacity)

    if available_only == 'on':
        rooms = rooms.filter(is_available=True)

    context = {
        'rooms': rooms,
        'categories': categories,
        'search_query': search_query,
        'selected_category': category_id,
        'selected_min_capacity': min_capacity,
        'available_only': available_only,
    }
    return render(request, 'rooms/room_list.html', context)


def room_detail_view(request, pk):
    room = get_object_or_404(Room.objects.select_related('category'), pk=pk)

    context = {
        'room': room,
    }
    return render(request, 'rooms/room_detail.html', context)