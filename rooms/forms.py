from django import forms

class RoomFilterForm(forms.Form):
    category = forms.CharField(required=False, label='Категорія')
    min_capacity = forms.IntegerField(required=False, label='Мінімальна місткість')