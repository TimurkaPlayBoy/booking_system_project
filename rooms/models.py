from django.db import models


class RoomCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Категорія кімнати'
        verbose_name_plural = 'Категорії кімнат'

    def __str__(self):
        return self.name


class Room(models.Model):
    number = models.CharField(
        max_length=20,
        unique=True,
        verbose_name='Номер кімнати',
        blank=True,
        null=True
    )
    name = models.CharField(max_length=150, verbose_name='Назва кімнати')
    category = models.ForeignKey(
        RoomCategory,
        on_delete=models.CASCADE,
        related_name='rooms',
        verbose_name='Категорія'
    )
    capacity = models.PositiveIntegerField(verbose_name='Місткість')
    price_per_hour = models.DecimalField(max_digits=8, decimal_places=2, verbose_name='Ціна за годину')
    features = models.TextField(blank=True, verbose_name='Особливості')
    description = models.TextField(blank=True, verbose_name='Опис')
    is_available = models.BooleanField(default=True, verbose_name='Доступна')

    class Meta:
        verbose_name = 'Кімната'
        verbose_name_plural = 'Кімнати'
        ordering = ['number']

    def __str__(self):
        return f'{self.number} - {self.name}'