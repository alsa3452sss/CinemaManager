from django import forms
from django.utils import timezone
from .models import Movie, Screening, Booking


class MovieForm(forms.ModelForm):
    class Meta:
        model = Movie
        fields = ["title", "genre", "duration", "age_rating", "description", "poster_url"]
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}


class ScreeningForm(forms.ModelForm):
    starts_at = forms.DateTimeField(
        label="Дата и время",
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"},
                                   format="%Y-%m-%dT%H:%M")
    )

    class Meta:
        model = Screening
        fields = ["movie", "hall", "starts_at", "price"]

    def clean_starts_at(self):
        value = self.cleaned_data["starts_at"]
        if value <= timezone.now():
            raise forms.ValidationError("Нельзя создать сеанс в прошлом.")
        return value


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["customer_name", "phone"]
        widgets = {
            "customer_name": forms.TextInput(attrs={"placeholder": "Имя покупателя"}),
            "phone": forms.TextInput(attrs={"placeholder": "+7 ..."}),
        }

    def clean_customer_name(self):
        value = self.cleaned_data["customer_name"].strip()
        if len(value) < 2:
            raise forms.ValidationError("Введите имя полностью.")
        return value

    def clean_phone(self):
        value = self.cleaned_data["phone"].strip()
        if len(value) < 5:
            raise forms.ValidationError("Проверьте номер телефона.")
        return value
