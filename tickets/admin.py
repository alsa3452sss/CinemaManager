from django.contrib import admin
from .models import Hall, Seat, Movie, Screening, Booking, Ticket


class SeatInline(admin.TabularInline):
    model = Seat
    extra = 0


@admin.register(Hall)
class HallAdmin(admin.ModelAdmin):
    list_display = ("name", "capacity")
    inlines = [SeatInline]


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ("title", "genre", "duration", "age_rating")
    search_fields = ("title", "genre")


@admin.register(Screening)
class ScreeningAdmin(admin.ModelAdmin):
    list_display = ("movie", "hall", "starts_at", "price")
    list_filter = ("hall", "starts_at")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("id", "customer_name", "phone", "created_at", "status")
    list_filter = ("status",)
    search_fields = ("customer_name", "phone")


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("id", "booking", "screening", "seat", "price")
    search_fields = ("booking__customer_name", "screening__movie__title")
