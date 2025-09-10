from django.db import models
from django.conf import settings

import math
import string
import json


class Hall(models.Model):
    name           = models.CharField("Име",max_length=100,unique=True)
    num_rows       = models.PositiveIntegerField("Брой редове", default=10)
    seats_per_row  = models.PositiveIntegerField("Места на ред", default=12)

# override save() , за да създадем записи за местата в базата данни при създаването на залата (num_rows, seats_per_row)
    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            rows = [chr(ord('A') + i) for i in range(self.num_rows)]
            seats_to_create = [
                Seat(hall=self, row=r, number=n)
                for r in rows
                for n in range(1, self.seats_per_row + 1)
            ]
            Seat.objects.bulk_create(seats_to_create)
    
    def __str__(self):
        return self.name


class Seat(models.Model):
    hall = models.ForeignKey(Hall, on_delete=models.CASCADE, related_name='seats')
    row = models.CharField(max_length=10)
    number = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.hall.name} {self.row}{self.number}"

class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name

class Show(models.Model):
    title       = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    hall        = models.ForeignKey(Hall, on_delete=models.CASCADE, related_name='shows')
    tags        = models.ManyToManyField(Tag, related_name='shows')
   
    created_at  = models.DateTimeField(auto_now_add=True)
    poster      = models.ImageField(
                     upload_to='shows/posters/', #указва, че качените файлове ще се записват в папката MEDIA_ROOT/shows/posters/.
                      blank=True,  # ако искаш да не е задължително
                      null=True
                  )
    
    notified = models.BooleanField(default=False)  # <- НОВО: пращано ли е вече съобщение за това шоу?

    def __str__(self):
        return self.title

class Session(models.Model):
    show = models.ForeignKey(
        Show,
        on_delete=models.CASCADE,
        related_name='sessions'
    )
    date = models.DateField()
    time = models.TimeField()
    price = models.DecimalField(
        "Цена на билет", 
        max_digits=8, 
        decimal_places=2,
        default=0.00    # временно задаваме 0 за всички стари записи
    ) 
    class Meta:
        unique_together = ('show', 'date', 'time')
        ordering = ['date', 'time']

    def __str__(self):
        return f"{self.show.title} – {self.date} {self.time}"


class Ticket(models.Model):
    STATUS_CHOICES = [
        ('active',   'Active'),
        ('resold',   'Resold'),
        ('refunded', 'Refunded'),
    ]
    session       = models.ForeignKey(Session, on_delete=models.CASCADE, related_name='tickets',null=True, blank=True)
    user          = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tickets')
    seat          = models.ForeignKey(Seat, on_delete=models.CASCADE)
    purchase_time = models.DateTimeField(auto_now_add=True)
    price         = models.DecimalField(max_digits=8, decimal_places=2)
    status        = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')

    class Meta:
        # С това не позволяваме едно и също seat да бъде купено два пъти за една session
        unique_together = ('session','seat') 

    def __str__(self):
        return f"Ticket {self.id} – {self.user} - {self.session}"


class ResaleListing(models.Model):
    STATUS_CHOICES = [
        ('open',      'Open'),
        ('sold',      'Sold'),
        ('cancelled', 'Cancelled'),
    ]
    ticket      = models.OneToOneField(Ticket, on_delete=models.CASCADE, related_name='resale_listing')
    seller      = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='resale_listings')
    listed_at   = models.DateTimeField(auto_now_add=True)
    status      = models.CharField(max_length=10, choices=STATUS_CHOICES, default='open')
    sold_to     = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='purchased_listings')
    sold_at     = models.DateTimeField(null=True, blank=True)
    sale_price  = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)

    def __str__(self):
        return f"Resale for Ticket {self.ticket.id}"

class Voucher(models.Model):
    user       = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='vouchers')
    listing    = models.OneToOneField(ResaleListing, on_delete=models.CASCADE)
    value      = models.DecimalField(max_digits=8, decimal_places=2)
    issued_at  = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateField()
    used       = models.BooleanField(default=False)

    def __str__(self):
        return f"Voucher {self.id} – {self.value}лв. – {'валиден' if not self.used else 'използван'}"

class Comment(models.Model):
    user       = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    show       = models.ForeignKey(Show, on_delete=models.CASCADE, related_name='comments')
    rating     = models.PositiveSmallIntegerField()
    text       = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by User: {self.user} on Show: {self.show}"

class Notification(models.Model):
    user    = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    show    = models.ForeignKey(Show, on_delete=models.CASCADE)
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['user', 'show'], name='uniq_notification_user_show')
        ]
    def __str__(self):
        return f"Notification to {self.user} for {self.show}"



# ========================================================================================= CRUD - Hall =====================================================================

from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView
)
from .models import Hall  # Hall има полета name, num_rows, seats_per_row :contentReference[oaicite:0]{index=0}

class StaffRequiredMixin(UserPassesTestMixin):
    """
    Разрешава достъп само на потребители staff (is_staff=True).
    """
    def test_func(self):
        return self.request.user.is_staff

# 1. Списък на зали
class HallListView(LoginRequiredMixin, StaffRequiredMixin, ListView):
    model = Hall
    template_name = 'theater_app/hall_list.html'
    context_object_name = 'halls'  # в шаблона: {% for hall in halls %}

# 2. Детайли за конкретна зала
class HallDetailView(LoginRequiredMixin, StaffRequiredMixin, DetailView):
    model = Hall
    template_name = 'theater_app/hall_detail.html'
    context_object_name = 'hall'

# 3. Създаване на нова зала
from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse
class HallCreateView(LoginRequiredMixin, StaffRequiredMixin, CreateView):
    model = Hall
    fields = ['name', 'num_rows', 'seats_per_row']
    template_name = 'theater_app/hall_form.html'
    success_url = reverse_lazy('hall_list')
    
    def form_valid(self, form):
        hall = self.get_object()

        # Проверка дали вече има представления
        if hall.shows.exists():
            # Разрешаваме само редакция на името
            changed_fields = form.changed_data
            if 'num_rows' in changed_fields or 'seats_per_row' in changed_fields:
                messages.error(self.request, "Не може да променяте местата в зала, към която вече има представления.")
                return redirect('hall_list')
        
        return super().form_valid(form)

# 4. Редактиране на зала
class HallUpdateView(LoginRequiredMixin, StaffRequiredMixin, UpdateView):
    model = Hall
    fields = ['name', 'num_rows', 'seats_per_row']
    template_name = 'theater_app/hall_form.html'
    success_url = reverse_lazy('hall_list')

# 5. Изтриване на зала
class HallDeleteView(LoginRequiredMixin, StaffRequiredMixin, DeleteView):
    model = Hall
    template_name = 'theater_app/hall_confirm_delete.html'
    success_url = reverse_lazy('hall_list')

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        if self.object.shows.exists():
            messages.error(request, "Залата не може да бъде изтрита, защото вече има представления.")
            return redirect('hall_list')
        return super().delete(request, *args, **kwargs)
