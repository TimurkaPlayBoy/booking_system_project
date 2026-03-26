from django.conf import settings
from django.db import models
from rooms.models import Room


class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Очікує підтвердження'),
        ('confirmed', 'Підтверджено'),
        ('cancelled', 'Скасовано'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings',
        null=True,
        blank=True
    )
    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        related_name='bookings'
    )
    customer_name = models.CharField(max_length=120)
    customer_email = models.EmailField()
    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Бронювання'
        verbose_name_plural = 'Бронювання'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.customer_name} - {self.room.name}'

    def has_conflict(self):
        if not self.room_id or not self.start_datetime or not self.end_datetime:
            return False

        overlapping_bookings = Booking.objects.filter(
            room=self.room,
            start_datetime__lt=self.end_datetime,
            end_datetime__gt=self.start_datetime,
        ).exclude(pk=self.pk).exclude(status='cancelled')

        return overlapping_bookings.exists()

    def clean(self):
        from django.core.exceptions import ValidationError

        if not self.room_id:
            return

        if self.start_datetime and self.end_datetime:
            if self.start_datetime >= self.end_datetime:
                raise ValidationError('Дата завершення має бути пізніше за дату початку.')

            if self.has_conflict():
                raise ValidationError('Ця кімната вже заброньована на вибраний час.')