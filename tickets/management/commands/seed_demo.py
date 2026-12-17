from django.core.management.base import BaseCommand
from tickets.models import Hall, Seat


class Command(BaseCommand):
    help = "Создаёт демонстрационный зал на 60 мест, если его ещё нет."

    def handle(self, *args, **options):
        hall, created = Hall.objects.get_or_create(
            name="Зал 1", defaults={"capacity": 60}
        )
        if created or not hall.seats.exists():
            Seat.objects.bulk_create([
                Seat(hall=hall, row_no=row, seat_no=seat)
                for row in range(1, 7)
                for seat in range(1, 11)
            ], ignore_conflicts=True)
            hall.capacity = hall.seats.count()
            hall.save(update_fields=["capacity"])
            self.stdout.write(self.style.SUCCESS("Демонстрационный зал готов."))
        else:
            self.stdout.write("Демонстрационный зал уже существует.")
