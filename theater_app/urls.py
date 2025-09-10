from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

from .views import (
    HallListView, HallDetailView,
    HallCreateView, HallUpdateView, HallDeleteView
)

from .views import (
    ShowListView, ShowDetailView,
    ShowCreateView, ShowUpdateView, ShowDeleteView,
    # … други импорти …
)

from .views import (
    UserListView, UserDetailView,
    UserCreateView, UserUpdateView, UserDeleteView,
    # … останалите ти CRUD и публични views …
)

from .views import (
    SessionListView, SessionDetailView,
    SessionCreateView, SessionUpdateView, SessionDeleteView,
)

from .views import (
    TagListView, TagDetailView, TagCreateView, TagUpdateView, TagDeleteView,
)

from django.urls import  include   


urlpatterns = [
  
    path('', views.home, name='home'),
    path('shows/<int:pk>/', views.show_detail, name='show_detail'),
    path('sessions/<int:session_pk>/book/', views.book_session, name='book_session'),
    path('program/', views.program, name='program_current'),
    path('program/<int:year>/<int:month>/', views.program, name='program'),
    path('my-tickets/', views.my_tickets, name='my_tickets'),
    path('contacts/', views.contacts, name='contacts'),
    path('materials/', views.materials, name='materials'),
    path('etiquette/', views.etiquette, name='etiquette'),
    path('gallery/', views.gallery, name='gallery'),
    path('about/', views.about, name='about'),

    path('sessions/<int:pk>/create-checkout-session/', views.create_checkout_session, name='create_checkout_session'),
    path('payment-success/', views.payment_success, name='payment_success'),
    path('payment-cancel/',  views.payment_cancel,  name='payment_cancel'), 
    # Stripe is calling /payments/success/ so we need to catch that:
    path('payments/success/', views.payment_success, name='payment_success'),
    path('payments/cancel/',  views.payment_cancel,  name='payment_cancel'),


    # login води към вграденото LoginView, което гледа шаблона login.html.
    # logout води към вграденото LogoutView, което по POST пренасочва към home.
    path('login/', 
         auth_views.LoginView.as_view(
             template_name='theater_app/login.html'), 
             name='login'),
    path('logout/',
         auth_views.LogoutView.as_view(next_page='home'),
         name='logout'),
 # новият маршрут за регистрация:
    path('register/', views.register, name='register'),


    # Натискане на “Препродай” за конкретен билет
    path('resell/<int:ticket_pk>/', views.add_to_resell, name='add_to_resell'),
    # Покупка на билет от листинг за препродажба
    path('buy-resale/<int:listing_pk>/', views.buy_resale, name='buy_resale'),

    path('staff/', views.staff_dashboard, name='staff_dashboard'),
    
    # --------------------------- CRUD за зали (само за staff)
    path('staff/halls/',       HallListView.as_view(),   name='hall_list'),
    path('staff/halls/add/',   HallCreateView.as_view(), name='hall_add'),
    path('staff/halls/<int:pk>/',        HallDetailView.as_view(),  name='hall_detail'),
    path('staff/halls/<int:pk>/edit/',   HallUpdateView.as_view(),  name='hall_edit'),
    path('staff/halls/<int:pk>/delete/', HallDeleteView.as_view(),  name='hall_delete'),

    # CRUD за Show
    path('staff/shows/',           ShowListView.as_view(),   name='staff_show_list'),
    path('staff/shows/add/',       ShowCreateView.as_view(), name='staff_show_add'),
    path('staff/shows/<int:pk>/',  ShowDetailView.as_view(), name='staff_show_detail'),
    path('staff/shows/<int:pk>/edit/',   ShowUpdateView.as_view(), name='staff_show_edit'),
    path('staff/shows/<int:pk>/delete/', ShowDeleteView.as_view(), name='staff_show_delete'),

   # CRUD за Потребители (само за персонал)
    path('staff/users/',                 UserListView.as_view(),   name='user_list'),
    path('staff/users/add/',             UserCreateView.as_view(), name='user_add'),
    path('staff/users/<int:pk>/',        UserDetailView.as_view(), name='user_detail'),
    path('staff/users/<int:pk>/edit/',   UserUpdateView.as_view(), name='user_edit'),
    path('staff/users/<int:pk>/delete/', UserDeleteView.as_view(), name='user_delete'),

    # CRUD за Сесии (само персонал)
    path('sessions/',                 SessionListView.as_view(),   name='session_list'),
    path('sessions/add/',             SessionCreateView.as_view(), name='session_add'),
    path('sessions/<int:pk>/',        SessionDetailView.as_view(), name='session_detail'),
    path('sessions/<int:pk>/edit/',   SessionUpdateView.as_view(), name='session_edit'),
    path('sessions/<int:pk>/delete/', SessionDeleteView.as_view(), name='session_delete'),

    # CRUD за Тагове (само персонал)
    path('tags/',                 TagListView.as_view(),   name='tag_list'),
    path('tags/add/',             TagCreateView.as_view(), name='tag_add'),
    path('tags/<int:pk>/',        TagDetailView.as_view(), name='tag_detail'),
    path('tags/<int:pk>/edit/',   TagUpdateView.as_view(), name='tag_edit'),
    path('tags/<int:pk>/delete/', TagDeleteView.as_view(), name='tag_delete'),

    path('i18n/', include('django.conf.urls.i18n')), 


    # -------- staro -----------------------------------
    # # Път за списък на всички представления
    # path('', views.ShowListView.as_view(), name='show_list'),
    # # По-късно тук ще добавим и детайлните изгледи
    # path('shows/<int:pk>/book/', views.BookTicketsView.as_view(), name='show_book'),
    
]