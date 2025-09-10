
#from django.shortcuts import render
#from django.http import HttpResponse

#def theater_app(request):
#    return HttpResponse("Hello theater! You will do it girl!")


from django.http import HttpResponse # type: ignore
from django.template import loader # type: ignore

from django.views.generic import ListView, DetailView # type: ignore
from .models import Show, Seat, Ticket,Session

# PROGRAM
from datetime import date, datetime

from django.views import View # type: ignore
from django.shortcuts import redirect, get_object_or_404 # type: ignore
from django.urls import reverse # type: ignore

from django.shortcuts import render # type: ignore

# LOGIN
from django.contrib.auth import login # type: ignore
from django.contrib import messages # type: ignore
from django.contrib.auth.forms import UserCreationForm # type: ignore
from django import forms # type: ignore

# REGISTRATION
from django.contrib.auth.forms import UsernameField # type: ignore
from django.contrib.auth.models import User # type: ignore
from django.core.validators import validate_email # type: ignore
from django.contrib.auth.password_validation import validate_password # type: ignore

# купи билет -> логин/зала (book_sesion)
from django.contrib.auth.decorators import login_required # type: ignore

from django.db import transaction # type: ignore

# за my_tickets
from .models import Ticket, ResaleListing, Voucher
from django.utils import timezone
from django.db.models import Q
from django.db.models import F, ExpressionWrapper, DateTimeField

# za add_to_resell & book_session
from django.db import transaction, IntegrityError
from .models import Ticket, ResaleListing, Voucher
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal

# за еmail
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.contrib.auth import get_user_model


from datetime import datetime
MONTH_NAMES_BG = {
    1: 'Януари',   2: 'Февруари', 3: 'Март',
    4: 'Април',    5: 'Май',      6: 'Юни',
    7: 'Юли',      8: 'Август',   9: 'Септември',
    10: 'Октомври',11: 'Ноември', 12: 'Декември',
}

def home(request):
    productions = Show.objects.all()
    return render(request, 'theater_app/index.html', {
        'productions': productions
    })


def show_detail(request, pk):
    show = get_object_or_404(Show, pk=pk)

    
    now = timezone.localtime()              # текуща дата и час (локално)
    today = now.date()                      # днешна дата ,напр. 2025-07-18
    current_time = now.time()               # текущ час, напр. 14:25
    # sessions са вече дефинирани с related_name='sessions'
    sessions = show.sessions.all()
    
    # филтрираме: всички сесии със:
    #   дата > днес  OR  (дата == днес AND час >= сега)
    upcoming_sessions = show.sessions.filter(
        Q(date__gt=today) |
        Q(date=today, time__gte=current_time)
    ).order_by('date', 'time')

    for sess in sessions:
        d = sess.date
        # примерно "18 Юли 2025"
        sess.formatted_date = f"{d.day} {MONTH_NAMES_BG[d.month]} {d.year}"

    for up_sess in upcoming_sessions:
        d = up_sess.date
        # примерно "18 Юли 2025"
        up_sess.formatted_date = f"{d.day} {MONTH_NAMES_BG[d.month]} {d.year}"    

    return render(request, 'theater_app/show_detail.html', {
        'show': show,
        'sessions': sessions,
        'upcoming_sessions': upcoming_sessions,
    })

def program(request, year=None, month=None):
    # Ако не е подаден месец/година – вземаме днешния
    today = date.today()
    now = timezone.localtime()  # текуща дата+час в локалната часова зона
    y = year or today.year
    m = month or today.month
    
    # Вадим всички сеанси за този месец
    sessions = Session.objects.filter(
        date__year=y,
        date__month=m
    ).order_by('date', 'time')

    # За всеки сеанс създаваме часово-зона осъзнат start_datetime
    for sess in sessions:
        dt = datetime.combine(sess.date, sess.time)
        sess.start_datetime = timezone.make_aware(dt, timezone.get_current_timezone())

     # Разделяме сесиите на предстоящи и изминали
    upcoming_sessions = [sess for sess in sessions if sess.start_datetime >= now]
    past_sessions     = [sess for sess in sessions if sess.start_datetime <  now]

    # спрямо year/month решаваме какво да показваме
    # (year, month) идват от URL, а now.year и now.month – от текущата дата
    if (y, m) <  (now.year, now.month):
        show_upcoming = False
        show_past     = True
    elif (y, m) == (now.year, now.month):
        show_upcoming = True
        show_past     = True
    else:
        show_upcoming = True
        show_past     = False

    # Пресмятаме предишен и следващ месец
    prev_y, prev_m = (y-1, 12) if m == 1 else (y, m-1)
    next_y, next_m = (y+1, 1)  if m == 12 else (y, m+1)

    # българското име на месеца:
    month_name = MONTH_NAMES_BG[m]

    return render(request, 'theater_app/program.html', {
        'sessions':    sessions,
        'upcoming_sessions': upcoming_sessions,
        'past_sessions':     past_sessions,
        'show_upcoming':     show_upcoming,
        'show_past':         show_past,
        'year':        y,
        'month':       m,
        'month_name':  month_name,
        'prev_year':   prev_y,
        'prev_month':  prev_m,
        'next_year':   next_y,
        'next_month':  next_m,
        'now':           now, 
    })

def contacts(request):
    return render(request, 'theater_app/contacts.html')

def materials(request):
    return render(request, 'theater_app/materials.html')

def etiquette(request):
    return render(request, 'theater_app/etiquette.html')

def about(request):
    return render(request, 'theater_app/about.html')

from django.templatetags.static import static
def gallery(request):
    # Примерна снимкова колекция, може да се зарежда от база или static
    gallery_images = [
        {'url': static('theater_app/images/ekspres-XX-vek.jpg'), 'alt': 'Ekspres20vek'},
        {'url': static('theater_app/images/odisey-back.jpg'), 'alt': 'Odi-2'},
        {'url': static('theater_app/images/odisey.jpg'), 'alt': 'Odisey'},
        {'url': static('theater_app/images/poklon.jpg'), 'alt': 'Актьори на сцена'},
        {'url': static('theater_app/images/StarecatIMOreto.jpg'), 'alt': 'StarecytIMoreto'},
        {'url': static('theater_app/images/Boryana.jpg'), 'alt': 'Boryana'},
        {'url': static('theater_app/images/BaiGanio.jpg'), 'alt': 'BaiGanio'},
    ]
    return render(request, 'theater_app/gallery.html', {'gallery_images': gallery_images})


"""  ----------------       РЕГИСТРАЦИЯ   -----------------      """

from django.utils.translation import gettext_lazy as _
from django.contrib.auth import password_validation

class RegistrationForm(forms.ModelForm):
    """
    Форма за регистрация с firstname, lastname, username, email, password1, password2.
    Валидация за имейл и за password strength ползваме Django вградените валидатори.
    """
    first_name = forms.CharField(
        label="Име",
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Вашето име'})
    )
    last_name = forms.CharField(
        label="Фамилия",
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={'placeholder': 'Вашата фамилия'})
    )
    username = UsernameField(
        label="Потребителско име",
        widget=forms.TextInput(attrs={'placeholder': 'Изберете потребителско име', 'autocomplete': 'new-username'})
    )
    email = forms.EmailField(
        label="Имейл",
        required=True,
        validators=[validate_email],
        widget=forms.EmailInput(attrs={'placeholder': 'your@example.com', 'autocomplete': 'new-email'})
    )
    password1 = forms.CharField(
        label="Парола",
        strip=False,
        widget=forms.PasswordInput(attrs={'placeholder': 'Парола','autocomplete': 'new-password'}), 
        # help_text=validate_password.__doc__,
        help_text=password_validation.password_validators_help_text_html(),
    )
    password2 = forms.CharField(
        label="Повтори парола",
        widget=forms.PasswordInput(attrs={'placeholder': 'Повторете паролата','autocomplete': 'new-password'}),
        strip=False,
        help_text="Въведете същата парола отново за потвърждение."
    )

    class Meta:
        model = User
        fields = ("first_name","last_name","username","email")
        field_classes = {'username': UsernameField}

    def clean_password1(self):
        pw1 = self.cleaned_data.get("password1") or ""
        UserModel = get_user_model()
        tmp_user = UserModel(
            username   = self.cleaned_data.get("username") or "",
            first_name = self.cleaned_data.get("first_name") or "",
            last_name  = self.cleaned_data.get("last_name") or "",
            email      = self.cleaned_data.get("email") or "",
        )
        validate_password(pw1, tmp_user)   # <-- вече с попълнени атрибути
        return pw1

    def clean(self):
        cleaned = super().clean()
        pw1 = cleaned.get("password1")
        pw2 = cleaned.get("password2")
        if pw1 and pw2 and pw1 != pw2:
            self.add_error('password2', "Паролите не съвпадат.")
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user

def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # по подразбиране новите потребители не са staff
            login(request, user)
            messages.success(request, "Регистрацията беше успешна! Вие влязохте автоматично.")
            return redirect('home')
    else:
        form = RegistrationForm()

    return render(request, 'theater_app/register.html', {
        'form': form
    })



from collections import OrderedDict

@login_required(login_url='login')
def book_session(request, session_pk):
    session = get_object_or_404(Session, pk=session_pk)
    hall    = session.show.hall
    # Всички места за тази зала, сортираме по ред и номер
    layout_qs = Seat.objects.filter(hall=hall).order_by('row','number')
    # ID-та на вече резервираните места за тази сесия
    occupied_seat_ids = set(session.tickets.filter(status='active').values_list('seat_id', flat=True))
                            
    # Групираме по редове A, B, C...
    rows = [chr(ord('A') + i) for i in range(hall.num_rows)]
    layout = OrderedDict()
    for r in rows:
        layout[r] = [seat for seat in layout_qs if seat.row == r]

    # Зареждаме активните (неизтекли) ваучери на потребителя
    vouchers = Voucher.objects.filter(
        user=request.user,
        used=False,
        expires_at__gte=timezone.now().date()
    )

    if request.method == 'POST':
            seat_ids = [int(s) for s in request.POST.get('seats','').split(',') if s.strip()]
            user = request.user

            successful = []
            failed     = []
            # 1) Прочитаме кои ваучери е избрал клиентът
            used_ids_raw = request.POST.get('used_vouchers', '')
            used_ids = [int(i) for i in used_ids_raw.split(',') if i.strip()]

            # 2) Вземаме само валидните (неизползвани и ненадвишили срока) за този потребител
            valid_vouchers = Voucher.objects.filter(
                id__in=used_ids,
                user=request.user,
                used=False,
                expires_at__gte=timezone.now().date()
            )

            # 3) Маркираме ги като изразходени
            valid_vouchers.update(used=True)

            # **ПРЕДВАРИТЕЛНА ПРОВЕРКА**
            occupied = (Ticket.objects
                            .filter(session=session,
                                    seat_id__in=seat_ids,
                                    status='active')
                            .select_related('seat'))
            if occupied.exists():
                failed = [f"{t.seat.row}{t.seat.number}" for t in occupied]
                messages.error(
                request,
                "Някои места вече са заети: " + ", ".join(failed)
                )
                # връщаме обратно на картата, преди да сме влезли в плащане
                return render(request, 'theater_app/seat_map_try.html', {
                'session': session,
                'layout': layout,
                'occupied_seat_ids': occupied_seat_ids,
                })
    
            print(">>> book_session POST, seats raw:", request.POST.get('seats'))

            # 1) заключваме session-а веднъж
            with transaction.atomic():
                session = Session.objects.select_for_update().get(pk=session_pk)

            # 2) за всяка седалка: заключваме я + опитваме операцията в собствен atomic
            for sid in seat_ids:
                try:
                    with transaction.atomic():
                        seat = Seat.objects.select_for_update().get(pk=sid)

                        # — първо: проверка за ResaleListing —
                        listing = (ResaleListing.objects
                                    .select_for_update()
                                    .filter(ticket__session=session,
                                            ticket__seat=seat,
                                            status='open')
                                    .select_related('ticket')
                                    .first())
                        if listing:
                            # … логика за resale …
                            successful.append(f"{seat.row}{seat.number} (resale)")
                            continue

                        # — иначе: опитваме нормална резервация —
                        Ticket.objects.create(
                            session=session,
                            user=user,
                            seat=seat,
                            price=session.price,
                            status='active'
                        )
                        successful.append(f"{seat.row}{seat.number}")

                except IntegrityError:
                    # само тук се връща обратно savepoint-а и можем да продължим
                    failed.append(f"{seat.row}{seat.number}")


                # вън от atomic-а, даваме фийдбек
                if successful:
                    messages.success(
                        request,
                        "Успешно резервирани места: " + ", ".join(successful)
                    )
                if failed:
                    messages.error(
                        request,
                        "Някои места не могат да бъдат резервирани (вече заети): "
                        + ", ".join(failed)
                    )

            return redirect('show_detail', pk=session.show.pk)

    return render(request, 'theater_app/seat_map_try.html', {
        'session':            session,
        'layout':             layout,
        'occupied_seat_ids':  occupied_seat_ids,
        'STRIPE_PUBLIC_KEY': settings.STRIPE_PUBLIC_KEY,
        'vouchers':           vouchers,
    })



# ========================================================================================= БИЛЕТИ =============================================================================================

@login_required
def my_tickets1(request):
    user = request.user
    now = timezone.now()   # aware datetime

    # Общ queryset само с активни билети
    qs = Ticket.objects.filter(user=user, status='active') \
        .select_related('session__show__hall', 'seat') \
        .annotate(
            session_dt=ExpressionWrapper(
                F('session__date') + F('session__time'),
                output_field=DateTimeField()
            )
        )

    # Билети в бъдещето
    upcoming = qs.filter(session_dt__gte=now)

    # Билети в миналото
    past     = qs.filter(session_dt__lt= now)

    # … resale_open и vouchers остават както сте ги направили …
    resale_open = ResaleListing.objects.filter(
        seller=user, status='open'
    ).filter(
        Q(ticket__session__date__gt=now.date())
      | (Q(ticket__session__date=now.date())
         & Q(ticket__session__time__gte=now.time()))
    ).select_related('ticket__session__show__hall','ticket__seat')

    vouchers = Voucher.objects.filter(
        user=user,
        used=False,
        expires_at__gte=now.date()
    ).select_related('listing__ticket__session__show__hall','listing__ticket__seat')

    return render(request, 'theater_app/my_tickets.html', {
        'upcoming':    upcoming,
        'past':        past,
        'resale_open': resale_open,
        'vouchers':    vouchers,
    })


@login_required
def my_tickets(request):
    user = request.user

    # текуща дата и час в локалната зона
    now = timezone.localtime()
    today = now.date()
    current_time = now.time()
    one_hour_later = now + timedelta(hours=1)

    # Предстоящи – активни билети с час ≥ сега
   # Предстоящи: ако датата е НАСТОЯЩА или ПО-КЪСНА
    upcoming = Ticket.objects.filter(
        user=user,
        status='active'
    ).filter(
        Q(session__date__gt=today)
      | (Q(session__date=today) & Q(session__time__gte=current_time))
    ).select_related('session__show__hall', 'seat')

    # Изминали – активни билети с час < сега
    past = Ticket.objects.filter(
        user=user,
        status='active'
    ).filter(
        Q(session__date__lt=today)
      | (Q(session__date=today) & Q(session__time__lt=current_time))
    ).select_related('session__show__hall', 'seat')

    # 3) Билети за препродажба 
    resale_open = (
        ResaleListing.objects
        .filter(seller=user, status='open')
        # анотиране на комбинираната дата+час на сесията
        .annotate(
            session_dt=ExpressionWrapper(
                F('ticket__session__date') + F('ticket__session__time'),
                output_field=DateTimeField()
            )
        )
        # филтър: session_dt ≥ now + 1 час
        .filter(session_dt__gte=one_hour_later)
        .select_related('ticket__session__show__hall', 'ticket__seat')
    )

    # Ваучери за вече продадени препродажби,само неизминали
    vouchers = Voucher.objects.filter(
        user=user,
        used=False,
        expires_at__gte=today
    ).select_related(
        'listing__ticket__session__show__hall',
        'listing__ticket__seat'
    ).order_by('expires_at')

    return render(request, 'theater_app/my_tickets.html', {
        'upcoming':    upcoming,
        'past':        past,
        'resale_open': resale_open,
        'vouchers':    vouchers,
    })

# ========================================================================================= ПРЕПРОДАЖБА =============================================================================================
from django.contrib         import messages
from django.db              import transaction
from django.utils           import timezone
from decimal                import Decimal
from datetime               import timedelta

from .models import Ticket, ResaleListing, Voucher

@login_required
def add_to_resell(request, ticket_pk):
    ticket = get_object_or_404(
        Ticket, pk=ticket_pk, user=request.user, status='active'
    )
     # Проверка дали билетът вече е пуснат за препродажба
    if ResaleListing.objects.filter(ticket=ticket).exists():
        messages.error(request, "Билетът вече е пуснат за препродажба.")
        return redirect('my_tickets')

    with transaction.atomic():
        # маркираме билета като препродаден
        ticket.status = 'resold'
        ticket.save()
        # създаваме листинг за препродажба
        ResaleListing.objects.create(
            ticket=ticket,
            seller=request.user
        )
    messages.success(request, "Билетът е пуснат за препродажба! Мястото вече е свободно.")
    return redirect('my_tickets')


@login_required
def buy_resale(request, listing_pk):
    listing = get_object_or_404(
        ResaleListing, pk=listing_pk, status='open'
    )
    if request.method == 'POST':
        with transaction.atomic():
            # финализираме продажбата
            listing.status     = 'sold'
            listing.sold_to    = request.user
            listing.sold_at    = timezone.now()
            listing.sale_price = listing.ticket.price
            listing.save()

            # прехвърляме билетa на новия потребител
            ticket = listing.ticket
            ticket.user   = request.user
            ticket.status = 'active'
            ticket.price  = listing.sale_price
            ticket.save()

            # генерираме ваучер от 50% към оригиналния продавач
            voucher_amount = listing.sale_price * Decimal('0.5')
            expires = timezone.now().date() + timedelta(days=365)
            Voucher.objects.create(
                user=listing.seller,
                listing=listing,
                value=voucher_amount,
                expires_at=expires
            )
            
        messages.success(request,
            "Успешно закупихте билет! ")
        return redirect('my_tickets')

    # GET: потвърждение
    return render(request, 'theater_app/resale_confirm.html', {
        'listing': listing
    })


from django.contrib.admin.views.decorators import staff_member_required

@staff_member_required(login_url='login')
def staff_dashboard(request):
    """
    Административно табло само за staff потребители.
    """
    return render(request, 'theater_app/staffCRUD/staff_dashboard.html', {
        'user': request.user
    })

# ========================================================================================= Staff CRUD HALL =============================================================================================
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
    template_name = 'theater_app/staffCRUD/halls/hall_list.html'
    context_object_name = 'halls'  # в шаблона: {% for hall in halls %}

# 2. Детайли за конкретна зала
class HallDetailView(LoginRequiredMixin, StaffRequiredMixin, DetailView):
    model = Hall
    template_name = 'theater_app/staffCRUD/halls/hall_detail.html'
    context_object_name = 'hall'

# 3. Създаване на нова зала
class HallCreateView(LoginRequiredMixin, StaffRequiredMixin, CreateView):
    model = Hall
    fields = ['name', 'num_rows', 'seats_per_row']
    template_name = 'theater_app/staffCRUD/halls/hall_form.html'
    success_url = reverse_lazy('hall_list')

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except IntegrityError:
            messages.error(self.request, "Зала с такова име вече съществува.")
            return redirect('hall_list')

# 4. Редактиране на зала
class HallUpdateView(LoginRequiredMixin, StaffRequiredMixin, UpdateView):
    model = Hall
    fields = ['name', 'num_rows', 'seats_per_row']
    template_name = 'theater_app/staffCRUD/halls/hall_form.html'
    success_url = reverse_lazy('hall_list')

    def form_valid(self, form):
        hall = self.get_object()

        if hall.shows.exists():
            changed_fields = form.changed_data
            if 'num_rows' in changed_fields or 'seats_per_row' in changed_fields:
                # Добавяме грешка към формата:
                form.add_error(None, "Залата вече има представления. Местата не могат да се променят.")
                return self.form_invalid(form)  # <-- така формата остава с грешката

        return super().form_valid(form)

# 5. Изтриване на зала
class HallDeleteView(LoginRequiredMixin, StaffRequiredMixin, DeleteView):
    model = Hall
    template_name = 'theater_app/staffCRUD/halls/hall_confirm_delete.html'
    success_url = reverse_lazy('hall_list')


# ========================================================================================= CRUD - SHOW =============================================================================================
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView
)
from .forms import ShowForm

from .models import Show  # моделът Show с title, description, hall, tags, poster :contentReference[oaicite:1]{index=1}

class StaffRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff

# 1) Списък на представления
class ShowListView(LoginRequiredMixin, StaffRequiredMixin, ListView):
    model = Show
    template_name = 'theater_app/staffCRUD/shows/staff_show_list.html'
    context_object_name = 'shows'
    ordering = ['-id']

# 2) Детайл на представление
class ShowDetailView(LoginRequiredMixin, StaffRequiredMixin, DetailView):
    model = Show
    template_name = 'theater_app/staffCRUD/shows/staff_show_detail.html'
    context_object_name = 'show'

# 3) Създаване на ново представление
from .models import Show, Ticket, Notification  # Show/Tag/Ticket/Notification са ти в models.py

class ShowCreateView(LoginRequiredMixin, StaffRequiredMixin, CreateView):
    model = Show
    form_class = ShowForm
    # fields = ['title', 'description', 'hall', 'tags', 'poster']
    template_name = 'theater_app/staffCRUD/shows/staff_show_form.html'
    success_url = reverse_lazy('staff_show_list')
    def form_valid(self, form):
        # 1) записваме шоуто + таговете
        self.object = form.save()      # (commit=True: записва и M2M)
        # form.save_m2m(self.object)
        show = self.object
        tags = show.tags.all()

        if tags.exists():
            now = timezone.localtime()
            today = now.date()
            current_time = now.time()

            # 2) всички потребители с ИЗМИНАЛИ билети за представления с някой от тези тагове
            user_ids = (
                Ticket.objects
                .filter(status='active', session__show__tags__in=tags)
                .filter(Q(session__date__lt=today) |
                        Q(session__date=today, session__time__lt=current_time))
                .values_list('user', flat=True)
                .distinct()
            )

            User = get_user_model()
            for uid in user_ids:
                # анти-дублиране – еднократно на шоу
                if Notification.objects.filter(user_id=uid, show=show).exists():
                    continue
                user = User.objects.get(pk=uid)
                if not user.email:
                    continue

                Notification.objects.create(user_id=uid, show=show)

                subject = f"Това може да ви хареса: {show.title}"
                html_body = render_to_string(
                    'theater_app/emails/new_show_notification.html',
                    {'user': user, 'show': show, 'site_url': settings.SITE_URL.rstrip('/')}
                )
                send_mail(subject, '', settings.DEFAULT_FROM_EMAIL, [user.email], html_message=html_body)

        # 3) стандартния redirect
        return redirect(self.get_success_url())

# 4) Редактиране на представление
class ShowUpdateView(LoginRequiredMixin, StaffRequiredMixin, UpdateView):
    model = Show
    form_class = ShowForm
    # fields = ['title', 'description', 'hall', 'tags', 'poster']
    template_name = 'theater_app/staffCRUD/shows/staff_show_form.html'
    success_url = reverse_lazy('staff_show_list')

# 5) Изтриване на представление
class ShowDeleteView(LoginRequiredMixin, StaffRequiredMixin, DeleteView):
    model = Show
    template_name = 'theater_app/staffCRUD/shows/staff_show_confirm_delete.html'
    success_url = reverse_lazy('staff_show_list')



# ========================================================================================= CRUD - USER =============================================================================================
# views.py (замени блока CRUD - USER)
from django.contrib.auth.models import User
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from .forms import CreateUserForm, UpdateUserForm

class StaffRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff

class UserListView(LoginRequiredMixin, StaffRequiredMixin, ListView):
    model = User
    template_name = 'theater_app/staffCRUD/users/user_list.html'   # <-- наличните при теб са theater_app/*
    context_object_name = 'users'
    paginate_by = 20
    ordering = ['-is_staff', 'last_name', 'first_name']

class UserDetailView(LoginRequiredMixin, StaffRequiredMixin, DetailView):
    model = User
    template_name = 'theater_app/staffCRUD/users/user_detail.html'
    context_object_name = 'user_obj'

class UserCreateView(LoginRequiredMixin, StaffRequiredMixin, CreateView):
    model = User
    form_class = CreateUserForm
    template_name = 'theater_app/staffCRUD/users/user_form.html'
    success_url = reverse_lazy('user_list')

class UserUpdateView(LoginRequiredMixin, StaffRequiredMixin, UpdateView):
    model = User
    form_class = UpdateUserForm
    template_name = 'theater_app/staffCRUD/users/user_form.html'
    success_url = reverse_lazy('user_list')

class UserDeleteView(LoginRequiredMixin, StaffRequiredMixin, DeleteView):
    model = User
    template_name = 'theater_app/staffCRUD/users/user_confirm_delete.html'
    success_url = reverse_lazy('user_list')


# ========================================================================================= CRUD - SESSIONS =============================================================================================

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages
from .models import Session
from .forms import SessionForm
from django.utils.timezone import now
from django.utils.timezone import make_aware



class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    login_url = 'login'  # смени ако е различен при теб
    def test_func(self):
        return self.request.user.is_staff

class SessionListView(StaffRequiredMixin,LoginRequiredMixin, ListView):
    model = Session
    template_name = 'theater_app/staffCRUD/sessions/staff_session_list.html'
    context_object_name = 'sessions'
    paginate_by = 20
    ordering = ['date', 'time', 'show__title']
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        current_time = now()

        upcoming = []
        past = []

        for session in self.get_queryset().select_related('show', 'show__hall'):
            session_datetime = timezone.make_aware(datetime.combine(session.date, session.time))
            if session_datetime >= current_time:
                upcoming.append(session)
            else:
                past.append(session)

        context['upcoming_sessions'] = upcoming
        context['past_sessions'] = past
        return context


class SessionDetailView(StaffRequiredMixin, DetailView):
    model = Session
    template_name = 'theater_app/staffCRUD/sessions/staff_session_detail.html'
    context_object_name = 'sess'

class SessionCreateView(StaffRequiredMixin, CreateView):
    model = Session
    form_class = SessionForm
    template_name = 'theater_app/staffCRUD/sessions/staff_session_form.html'
    success_url = reverse_lazy('session_list')

    def form_valid(self, form):
        messages.success(self.request, 'Сесията е създадена успешно.')
        return super().form_valid(form)

class SessionUpdateView(StaffRequiredMixin, UpdateView):
    model = Session
    form_class = SessionForm
    template_name = 'theater_app/staffCRUD/sessions/staff_session_form.html'
    success_url = reverse_lazy('session_list')

    def form_valid(self, form):
        messages.success(self.request, 'Промените по сесията са записани успешно.')
        return super().form_valid(form)

class SessionDeleteView(StaffRequiredMixin, DeleteView):
    model = Session
    template_name = 'theater_app/staffCRUD/sessions/staff_session_confirm_delete.html'
    success_url = reverse_lazy('session_list')

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        # По-безопасно: не позволяваме изтриване ако има издадени билети
        if self.object.tickets.exists():
            messages.error(request, 'Не може да изтриете сесия, за която има издадени билети.')
            return redirect('session_detail', pk=self.object.pk)
        messages.success(request, 'Сесията беше изтрита.')
        return super().delete(request, *args, **kwargs)
    

    
# ========================================================================================= CRUD - Tags =============================================================================================
from django.db.models import Count

from .models import Tag
from .forms import TagForm

class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    login_url = 'login'
    def test_func(self):
        return self.request.user.is_staff

class TagListView(StaffRequiredMixin, ListView):
    model = Tag
    template_name = 'theater_app/staffCRUD/tags/staff_tag_list.html'
    context_object_name = 'tags'
    paginate_by = 20

    def get_queryset(self):
        return Tag.objects.annotate(num_shows=Count('shows')).order_by('name')

class TagDetailView(StaffRequiredMixin, DetailView):
    model = Tag
    template_name = 'theater_app/staffCRUD/tags/staff_tag_detail.html'
    context_object_name = 'tag'

class TagCreateView(StaffRequiredMixin, CreateView):
    model = Tag
    form_class = TagForm
    template_name = 'theater_app/staffCRUD/tags/staff_tag_form.html'
    success_url = reverse_lazy('tag_list')

    def form_valid(self, form):
        messages.success(self.request, 'Тагът е създаден успешно.')
        return super().form_valid(form)

class TagUpdateView(StaffRequiredMixin, UpdateView):
    model = Tag
    form_class = TagForm
    template_name = 'theater_app/staffCRUD/tags/staff_tag_form.html'
    success_url = reverse_lazy('tag_list')

    def form_valid(self, form):
        messages.success(self.request, 'Промените са записани успешно.')
        return super().form_valid(form)

class TagDeleteView(StaffRequiredMixin, DeleteView):
    model = Tag
    template_name = 'theater_app/staffCRUD/tags/staff_tag_confirm_delete.html'
    success_url = reverse_lazy('tag_list')

    def delete(self, request, *args, **kwargs):
        self.object = self.get_object()
        # ако не искаш да се трие таг, който се ползва от представления, блокирай:
        # if self.object.shows.exists():
        #     messages.error(request, 'Не може да изтриете таг, който е зададен на представления.')
        #     return redirect('tag_detail', pk=self.object.pk)
        messages.success(request, 'Тагът беше изтрит.')
        return super().delete(request, *args, **kwargs)



# ========================================================================================= PAYMENTS =============================================================================================
import stripe
from django.conf       import settings
from django.views.decorators.http import require_POST
from django.http       import JsonResponse, HttpResponseBadRequest
from django.utils.timezone import localtime 
from django.utils.timezone import make_aware


stripe.api_key = settings.STRIPE_SECRET_KEY

@require_POST
@login_required
def create_checkout_session(request, pk):
    session = get_object_or_404(Session, pk=pk)
    import json
    data = json.loads(request.body)
    seat_ids = data.get('seats', [])
    voucher_ids = data.get('voucher_ids', [])

    try:
        payload = json.loads(request.body)
        seat_ids = payload.get("seats", [])
    except ValueError:
        return HttpResponseBadRequest("Invalid JSON")

    # Проверка за заети места
    occupied = list(
        Ticket.objects
              .filter(session=session, seat_id__in=seat_ids, status='active')
              .values_list('seat_id', flat=True)
    )
    if occupied:
        return JsonResponse({"error": "occupied", "occupied": occupied}, status=400)

    # Ваучери
    vouchers_qs = Voucher.objects.filter(
        id__in=voucher_ids,
        user=request.user,
        used=False,
        expires_at__gte=timezone.now().date()
    )
    seats_total = session.price * len(seat_ids)
    vouchers_total = sum(v.value for v in vouchers_qs)
    final_amount = max(seats_total - vouchers_total, 0)
    amount = int(final_amount * 100)

    #  Списък с места
    from theater_app.models import Seat  # ако не е импортнат
    seats = Seat.objects.filter(id__in=seat_ids)
    seat_list = ', '.join([f'ред {s.row}, място {s.number}' for s in seats])

    #  Детайли за сесията
    session_dt = make_aware(datetime.combine(session.date, session.time))
    session_title = f"{session.show.title} – {session_dt.strftime('%d.%m.%Y %H:%M')} ч."
    session_description = (
        f"Зала: {session.show.hall.name}\n"
        f"Места: {seat_list}"
    )

    # Създаваме Stripe сесия
    checkout_session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=[{
            'price_data': {
                'currency': 'eur',
                'unit_amount': amount,
                'product_data': {
                    'name': session_title,
                    'description': session_description,
                },
            },
            'quantity': 1,
        }],
        mode='payment',
        success_url=request.build_absolute_uri("/payments/success/") +
                     "?checkout_session_id={CHECKOUT_SESSION_ID}",
        cancel_url = request.build_absolute_uri(f"/payments/cancel/"),
        metadata={
            'session_id': str(session.pk),
            'seat_ids': ",".join(map(str, seat_ids)),
            'user_id': str(request.user.pk),
            'voucher_ids': ",".join(map(str, voucher_ids)),
        }
    )

    return JsonResponse({"id": checkout_session.id})


@login_required
def payment_success(request):
    checkout_id = request.GET.get('checkout_session_id')
    stripe_sess = stripe.checkout.Session.retrieve(checkout_id, expand=['payment_intent'])
    meta        = stripe_sess.metadata
    session_pk  = int(meta['session_id'])
    seat_ids    = [int(x) for x in meta['seat_ids'].split(',')]

    
   # Маркираме ваучерите по ID и така няма да има объркване при еднакви стойности
    voucher_ids = [int(x) for x in meta.get('voucher_ids','').split(',') if x]
    Voucher.objects.filter(
        id__in=voucher_ids,
        user=request.user,
        used=False,
        expires_at__gte=timezone.now().date()
    ).update(used=True)


    session = get_object_or_404(Session, pk=session_pk)
    created, resold, skipped = [], [], []

    with transaction.atomic():
        for seat_id in seat_ids:
            # 1) Опитваме се да намерим open resale listing
            listing = (ResaleListing.objects
                               .select_for_update()  # заключва
                               .filter(ticket__session=session,
                                       ticket__seat_id=seat_id,
                                       status='open')
                               .select_related('ticket')
                               .first())
            if listing:
                # --- обрабатваме resale purchase ---
                listing.status     = 'sold'
                listing.sold_to    = request.user
                listing.sold_at    = timezone.now()
                listing.sale_price = listing.ticket.price
                listing.save()

                # прехвърляме съществуващия билет
                ticket = listing.ticket
                ticket.user   = request.user
                ticket.status = 'active'
                ticket.price  = listing.sale_price
                ticket.save()

                # ваучер за оригиналния продавач
                voucher = Voucher.objects.create(
                    user       = listing.seller,
                    listing    = listing,
                    value      = listing.sale_price * Decimal('0.5'),
                    expires_at = timezone.now().date() + timedelta(days=365)
                )
                
                # Изпращаме имейла СЛЕД commit, за да няма дублиране/фалшиви нотификации
                seller = listing.seller
                if seller.email:
                    html_body = render_to_string(
                        'theater_app/emails/new_voucher.html',
                        {
                            'user': seller,
                            'voucher': voucher,
                            'show': listing.ticket.session.show,
                            'session': listing.ticket.session,
                            'site_url': settings.SITE_URL.rstrip('/'),
                        }
                    )
                    transaction.on_commit(lambda html=html_body, to=seller.email: send_mail(
                        subject='Нов ваучер от препродаден билет',
                        message='',
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[to],
                        html_message=html
                    ))
                resold.append(seat_id)
                continue

            # 2) Няма open listing → нормална покупка
            try:
                Ticket.objects.create(
                    session_id = session_pk,
                    seat_id    = seat_id,
                    user       = request.user,
                    price      = session.price,
                    status     = 'active',
                )
                created.append(seat_id)
            except IntegrityError:
                # вече е има билет (race condition или дублиране)
                skipped.append(seat_id)

        # Връщаме пари за неуспешните места
    if skipped:
        refund_amount = int(len(skipped) * session.price * 100)
        stripe.Refund.create(
            payment_intent=stripe_sess.payment_intent.id,
            amount=refund_amount,
            reason="requested_by_customer",
        )
        
        skipped_seats = Seat.objects.filter(id__in=skipped)
        skipped_list = [f"ред {s.row}, място {s.number}" for s in skipped_seats]
        skipped_text = ", ".join(skipped_list)

        messages.warning(request,
            f"Следните места вече бяха резервирани от друг потребител: {skipped_text}. "
            f"Възстановена е сума от {refund_amount / 100:.2f} евро за тях."
        )

    # Рендираме шаблона и подаваме отделно създадените и препродадените
    return render(request, 'theater_app/payment_success.html', {
        'session':       session,
        'created':       created,
        'resold':        resold,
        'skipped':       skipped,
    })



@login_required
def payment_cancel(request):
    return render(request, 'theater_app/payment_cancel.html')

