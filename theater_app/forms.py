
#  форма за Show с админския widget

# theater_app/forms.py
from django import forms
from django.contrib.admin.widgets import FilteredSelectMultiple
from .models import Show, Tag

class ShowForm(forms.ModelForm):
    tags = forms.ModelMultipleChoiceField(
        queryset=Tag.objects.all(),
        required=False,
        widget=FilteredSelectMultiple(verbose_name='Тагове', is_stacked=False),
        label="Тагове",
        help_text=""
    )

    class Meta:
        model = Show
        fields = ['title', 'description', 'hall', 'tags', 'poster']
        widgets = {
            # запазваме двуколонния widget за тагове
            'tags': FilteredSelectMultiple("Тагове", is_stacked=False),
        }

    class Media:
        # Взимаме CSS/JS от Django admin, за да работи двуколонния widget
        css = {'all': ('admin/css/widgets.css',)}
        js = (
            'admin/js/core.js',
            'admin/js/SelectBox.js',
            'admin/js/SelectFilter2.js',
        )






from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

STATUS_CHOICES = (('client', 'Клиент'), ('staff', 'Персонал'))

class CreateUserForm(UserCreationForm):
    first_name = forms.CharField(label='Име', max_length=30, required=False)
    last_name  = forms.CharField(label='Фамилия', max_length=150, required=False)
    email      = forms.EmailField(label='Имейл', required=True)
    status     = forms.ChoiceField(label='Статус', choices=STATUS_CHOICES)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2', 'status')
        labels = {
            'username': 'Потребителско име',
            'password1': 'Парола',
            'password2': 'Повтори парола',
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name  = self.cleaned_data['last_name']
        user.is_staff   = (self.cleaned_data['status'] == 'staff')
        if commit:
            user.save()
        return user

class UpdateUserForm(forms.ModelForm):
    status = forms.ChoiceField(label='Статус', choices=STATUS_CHOICES)

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')
        labels = {'first_name': 'Име', 'last_name': 'Фамилия', 'email': 'Имейл'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['status'].initial = 'staff' if self.instance.is_staff else 'client'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_staff = (self.cleaned_data['status'] == 'staff')
        if commit:
            user.save()
        return user

# sesii
from .models import Session, Show

class SessionForm(forms.ModelForm):
    class Meta:
        model = Session
        fields = ['show', 'date', 'time', 'price']
        labels = {
            'show':  'Представление',
            'date':  'Дата',
            'time':  'Час',
            'price': 'Цена на билет (лв.)',
        }
        widgets = {
            'show': forms.Select(attrs={'class': 'input'}),
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'input'}),
            'time': forms.TimeInput(attrs={'type': 'time', 'class': 'input'}),
            'price': forms.NumberInput(attrs={'step': '0.01', 'min': '0', 'class': 'input'}),
        }

    def clean(self):
        cleaned = super().clean()
        show  = cleaned.get('show')
        date  = cleaned.get('date')
        time  = cleaned.get('time')
        if show and date and time:
            qs = Session.objects.filter(show=show, date=date, time=time)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError('Вече има сесия за това представление на същите дата и час.')
        return cleaned

    def clean_price(self):
        price = self.cleaned_data['price']
        if price is not None and price < 0:
            raise forms.ValidationError('Цената не може да е отрицателна.')
        return price


# Тагове
from .models import Tag

class TagForm(forms.ModelForm):
    name = forms.CharField(
        label='Име на таг',
        max_length=50,
        widget=forms.TextInput(attrs={'class': 'input', 'placeholder': 'напр. Комедия'})
    )

    class Meta:
        model = Tag
        fields = ['name']
        labels = {'name': 'Име'}

    def clean_name(self):
        name = self.cleaned_data['name'].strip()
        qs = Tag.objects.filter(name__iexact=name)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('Таг с това име вече съществува.')
        return name
