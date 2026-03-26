from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_GET, require_POST

from rooms.models import Room
from .forms import BookingForm
from .models import Booking


def booking_create_view(request, room_id):
    room = get_object_or_404(Room, pk=room_id, is_available=True)

    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.room = room

            if request.user.is_authenticated:
                booking.user = request.user

            try:
                booking.full_clean()
                booking.save()
            except ValidationError as error:
                form.add_error(None, error)
            else:
                send_mail(
                    subject='Підтвердження бронювання',
                    message=(
                        f'Ваше бронювання для кімнати "{room.name}" успішно створено.\n'
                        f'Початок: {booking.start_datetime}\n'
                        f'Завершення: {booking.end_datetime}\n'
                        f'Статус: {booking.get_status_display()}'
                    ),
                    from_email='noreply@example.com',
                    recipient_list=[booking.customer_email],
                    fail_silently=True,
                )

                messages.success(request, 'Бронювання успішно створено.')
                return redirect('booking_success')
    else:
        initial_data = {}
        if request.user.is_authenticated:
            initial_data = {
                'customer_name': request.user.username,
                'customer_email': request.user.email,
            }
        form = BookingForm(initial=initial_data)

    existing_bookings = room.bookings.exclude(status='cancelled').order_by('start_datetime')

    context = {
        'form': form,
        'room': room,
        'existing_bookings': existing_bookings,
    }
    return render(request, 'bookings/booking_create.html', context)


def booking_success_view(request):
    return render(request, 'bookings/booking_success.html')


@login_required
def my_bookings_view(request):
    bookings = Booking.objects.filter(user=request.user).select_related('room').order_by('-created_at')
    return render(request, 'bookings/my_bookings.html', {'bookings': bookings})


@login_required
def edit_booking_view(request, booking_id):
    booking = get_object_or_404(
        Booking.objects.select_related('room'),
        pk=booking_id,
        user=request.user
    )

    if booking.status == 'cancelled':
        messages.error(request, 'Скасоване бронювання не можна редагувати.')
        return redirect('my_bookings')

    if request.method == 'POST':
        form = BookingForm(request.POST, instance=booking)
        if form.is_valid():
            updated_booking = form.save(commit=False)
            updated_booking.room = booking.room
            updated_booking.user = request.user

            try:
                updated_booking.full_clean()
                updated_booking.save()
            except ValidationError as error:
                form.add_error(None, error)
            else:
                messages.success(request, 'Бронювання успішно оновлено.')
                return redirect('my_bookings')
    else:
        form = BookingForm(instance=booking)

    context = {
        'form': form,
        'booking': booking,
        'room': booking.room,
        'existing_bookings': booking.room.bookings.exclude(status='cancelled').exclude(pk=booking.pk).order_by('start_datetime'),
    }
    return render(request, 'bookings/edit_booking.html', context)


@login_required
@require_POST
def cancel_booking_view(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id, user=request.user)

    if booking.status != 'cancelled':
        booking.status = 'cancelled'
        booking.save(update_fields=['status'])
        messages.success(request, 'Бронювання скасовано.')
    else:
        messages.info(request, 'Це бронювання вже було скасоване.')

    return redirect('my_bookings')


@require_GET
def check_availability_view(request):
    room_id = request.GET.get('room_id')
    start_datetime = request.GET.get('start_datetime')
    end_datetime = request.GET.get('end_datetime')
    booking_id = request.GET.get('booking_id')

    if not room_id or not start_datetime or not end_datetime:
        return JsonResponse({
            'available': False,
            'message': 'Заповніть дату та час початку і завершення.'
        })

    try:
        room = Room.objects.get(pk=room_id, is_available=True)
    except Room.DoesNotExist:
        return JsonResponse({
            'available': False,
            'message': 'Кімната не знайдена або недоступна.'
        })

    temp_booking = Booking(
        room=room,
        customer_name='Temporary Check',
        customer_email='temp@example.com',
        start_datetime=start_datetime,
        end_datetime=end_datetime,
    )

    if booking_id:
        temp_booking.pk = booking_id

    try:
        temp_booking.full_clean()
    except ValidationError as error:
        messages_list = []
        if hasattr(error, 'messages'):
            messages_list = error.messages
        message_text = ' '.join(messages_list) if messages_list else 'Час недоступний для бронювання.'

        return JsonResponse({
            'available': False,
            'message': message_text
        })

    return JsonResponse({
        'available': True,
        'message': 'Кімната вільна на вибраний час.'
    })


def room_availability_view(request, room_id):
    room = get_object_or_404(Room.objects.select_related('category'), pk=room_id)
    bookings = room.bookings.exclude(status='cancelled').order_by('start_datetime')

    context = {
        'room': room,
        'bookings': bookings,
    }
    return render(request, 'bookings/room_availability.html', context)