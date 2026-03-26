from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import Booking


class BookingForm(forms.ModelForm):
    start_datetime = forms.DateTimeField(
        label='Дата і час початку',
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'})
    )
    end_datetime = forms.DateTimeField(
        label='Дата і час завершення',
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'})
    )

    class Meta:
        model = Booking
        fields = ['customer_name', 'customer_email', 'start_datetime', 'end_datetime']
        labels = {
            'customer_name': "Ім'я",
            'customer_email': 'Електронна пошта',
        }

    def clean(self):
        cleaned_data = super().clean()
        start_datetime = cleaned_data.get('start_datetime')
        end_datetime = cleaned_data.get('end_datetime')

        if not start_datetime or not end_datetime:
            return cleaned_data

        if start_datetime >= end_datetime:
            raise ValidationError('Дата завершення має бути пізніше за дату початку.')

        if start_datetime < timezone.now():
            raise ValidationError('Не можна створити бронювання на минулий час.')

        duration = end_datetime - start_datetime
        if duration.total_seconds() > 60 * 60 * 24:
            raise ValidationError('Максимальна тривалість бронювання — 24 години.')

        return cleaned_data