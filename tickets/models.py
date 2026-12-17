from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q


class Hall(models.Model):
    name = models.CharField("Название зала", max_length=80, unique=True)
    capacity = models.PositiveIntegerField("Количество мест", default=0)

    class Meta:
        verbose_name = "Кинозал"
        verbose_name_plural = "Кинозалы"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Seat(models.Model):
    hall = models.ForeignKey(Hall, on_delete=models.CASCADE, related_name="seats",
                             verbose_name="Зал")
    row_no = models.PositiveIntegerField("Ряд")
    seat_no = models.PositiveIntegerField("Место")

    class Meta:
        verbose_name = "Место"
        verbose_name_plural = "Места"
        ordering = ["row_no", "seat_no"]
        constraints = [
            models.UniqueConstraint(fields=["hall", "row_no", "seat_no"],
                                    name="unique_seat_in_hall")
        ]

    def __str__(self):
        return f"{self.row_no} ряд, {self.seat_no} место ({self.hall})"


class Movie(models.Model):
    title = models.CharField("Название", max_length=180)
    genre = models.CharField("Жанр", max_length=80)
    duration = models.PositiveIntegerField("Продолжительность (мин.)",
                                           validators=[MinValueValidator(1)])
    age_rating = models.CharField("Возрастное ограничение", max_length=10, default="0+")
    description = models.TextField("Описание", blank=True)
    poster_url = models.URLField("Ссылка на постер", blank=True)

    class Meta:
        verbose_name = "Фильм"
        verbose_name_plural = "Фильмы"
        ordering = ["title"]

    def __str__(self):
        return self.title


class Screening(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.PROTECT, related_name="screenings",
                              verbose_name="Фильм")
    hall = models.ForeignKey(Hall, on_delete=models.PROTECT, related_name="screenings",
                             verbose_name="Зал")
    starts_at = models.DateTimeField("Дата и время")
    price = models.DecimalField("Цена билета", max_digits=10, decimal_places=2,
                                validators=[MinValueValidator(0.01)])

    class Meta:
        verbose_name = "Сеанс"
        verbose_name_plural = "Сеансы"
        ordering = ["starts_at"]

    def __str__(self):
        return f"{self.movie} — {self.starts_at:%d.%m.%Y %H:%M}"


class Booking(models.Model):
    STATUS_CHOICES = [
        ("reserved", "Забронирован"),
        ("paid", "Оплачен"),
        ("cancelled", "Отменён"),
    ]
    customer_name = models.CharField("Покупатель", max_length=120)
    phone = models.CharField("Телефон", max_length=30)
    created_at = models.DateTimeField("Дата оформления", auto_now_add=True)
    status = models.CharField("Статус", max_length=12, choices=STATUS_CHOICES,
                              default="reserved")

    class Meta:
        verbose_name = "Бронирование"
        verbose_name_plural = "Бронирования"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Бронь №{self.pk} — {self.customer_name}"


class Ticket(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.PROTECT, related_name="tickets",
                                verbose_name="Бронирование")
    screening = models.ForeignKey(Screening, on_delete=models.PROTECT, related_name="tickets",
                                  verbose_name="Сеанс")
    seat = models.ForeignKey(Seat, on_delete=models.PROTECT, related_name="tickets",
                             verbose_name="Место")
    price = models.DecimalField("Цена", max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = "Билет"
        verbose_name_plural = "Билеты"
        constraints = [
            models.UniqueConstraint(fields=["screening", "seat"],
                                    name="one_ticket_per_seat_and_screening")
        ]
        ordering = ["-id"]

    def __str__(self):
        return f"Билет №{self.pk} — {self.screening}"
