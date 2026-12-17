from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("movies/", views.movie_list, name="movie_list"),
    path("movies/add/", views.movie_create, name="movie_create"),
    path("movies/<int:pk>/edit/", views.movie_edit, name="movie_edit"),
    path("movies/<int:pk>/delete/", views.movie_delete, name="movie_delete"),
    path("screenings/", views.screening_list, name="screening_list"),
    path("screenings/add/", views.screening_create, name="screening_create"),
    path("screenings/<int:screening_id>/seats/", views.seat_selection, name="seat_selection"),
    path("tickets/", views.ticket_list, name="ticket_list"),
    path("bookings/<int:booking_id>/<str:status>/", views.booking_status, name="booking_status"),
    path("statistics/", views.statistics, name="statistics"),
]
