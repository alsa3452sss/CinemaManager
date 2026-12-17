from django.contrib import messages
from django.db import IntegrityError, transaction
from django.db.models import Sum, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import MovieForm, ScreeningForm, BookingForm
from .models import Movie, Screening, Ticket, Booking, Seat


def dashboard(request):
    today = timezone.localdate()
    context = {
        "movie_count": Movie.objects.count(),
        "screening_count": Screening.objects.filter(starts_at__date__gte=today).count(),
        "ticket_count": Ticket.objects.count(),
        "revenue": Ticket.objects.filter(booking__status="paid").aggregate(total=Sum("price"))["total"] or 0,
        "recent_tickets": Ticket.objects.select_related(
            "booking", "screening__movie", "screening__hall", "seat"
        )[:6],
    }
    return render(request, "tickets/dashboard.html", context)


def movie_list(request):
    query = request.GET.get("q", "").strip()
    movies = Movie.objects.all()
    if query:
        movies = movies.filter(Q(title__icontains=query) | Q(genre__icontains=query))
    return render(request, "tickets/movie_list.html", {"movies": movies, "query": query})


def movie_create(request):
    form = MovieForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Фильм добавлен в каталог.")
        return redirect("movie_list")
    return render(request, "tickets/form.html", {"form": form, "title": "Добавить фильм"})


def movie_edit(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    form = MovieForm(request.POST or None, instance=movie)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Изменения сохранены.")
        return redirect("movie_list")
    return render(request, "tickets/form.html", {"form": form, "title": "Изменить фильм"})


def movie_delete(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    if request.method == "POST":
        try:
            movie.delete()
            messages.success(request, "Фильм удалён.")
        except Exception:
            messages.error(request, "Нельзя удалить фильм, связанный с сеансами.")
        return redirect("movie_list")
    return render(request, "tickets/confirm_delete.html", {"object": movie})


def screening_list(request):
    query = request.GET.get("q", "").strip()
    screenings = Screening.objects.select_related("movie", "hall")
    if query:
        screenings = screenings.filter(movie__title__icontains=query)
    return render(request, "tickets/screening_list.html",
                  {"screenings": screenings, "query": query})


def screening_create(request):
    form = ScreeningForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Сеанс создан.")
        return redirect("screening_list")
    return render(request, "tickets/form.html", {"form": form, "title": "Создать сеанс"})


def seat_selection(request, screening_id):
    screening = get_object_or_404(
        Screening.objects.select_related("movie", "hall"), pk=screening_id
    )
    seats = Seat.objects.filter(hall=screening.hall).order_by("row_no", "seat_no")
    occupied_ids = set(
        Ticket.objects.filter(screening=screening)
        .exclude(booking__status="cancelled").values_list("seat_id", flat=True)
    )
    if request.method == "POST":
        form = BookingForm(request.POST)
        seat_id = request.POST.get("seat_id")
        seat = get_object_or_404(Seat, pk=seat_id, hall=screening.hall)
        if form.is_valid():
            try:
                with transaction.atomic():
                    booking = form.save()
                    Ticket.objects.create(
                        booking=booking, screening=screening,
                        seat=seat, price=screening.price
                    )
                messages.success(request, f"Билет оформлен. Номер бронирования: {booking.pk}.")
                return redirect("ticket_list")
            except IntegrityError:
                messages.error(request, "Это место уже занято. Обновите страницу и выберите другое.")
        else:
            messages.error(request, "Проверьте данные покупателя.")
    else:
        form = BookingForm()
    return render(request, "tickets/seat_selection.html", {
        "screening": screening, "seats": seats,
        "occupied_ids": occupied_ids, "form": form
    })


def ticket_list(request):
    query = request.GET.get("q", "").strip()
    tickets = Ticket.objects.select_related(
        "booking", "screening__movie", "screening__hall", "seat"
    )
    if query:
        tickets = tickets.filter(
            Q(booking__customer_name__icontains=query) |
            Q(booking__phone__icontains=query) |
            Q(screening__movie__title__icontains=query)
        )
    return render(request, "tickets/ticket_list.html", {"tickets": tickets, "query": query})


def booking_status(request, booking_id, status):
    if request.method != "POST" or status not in {"paid", "cancelled"}:
        return redirect("ticket_list")
    booking = get_object_or_404(Booking, pk=booking_id)
    if booking.status == "cancelled":
        messages.error(request, "Отменённое бронирование нельзя изменить.")
    else:
        booking.status = status
        booking.save(update_fields=["status"])
        messages.success(request, "Статус бронирования обновлён.")
    return redirect("ticket_list")


def statistics(request):
    paid = Ticket.objects.filter(booking__status="paid")
    context = {
        "all_tickets": Ticket.objects.count(),
        "reserved": Booking.objects.filter(status="reserved").count(),
        "cancelled": Booking.objects.filter(status="cancelled").count(),
        "revenue": paid.aggregate(total=Sum("price"))["total"] or 0,
        "top_movies": Ticket.objects.filter(booking__status="paid")
            .values("screening__movie__title").annotate(sold=Count("id"))
            .order_by("-sold")[:5],
    }
    return render(request, "tickets/statistics.html", context)
