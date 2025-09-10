from django.db.models.signals import m2m_changed
from django.dispatch import receiver
from django.utils import timezone
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db.models import Q

from .models import Show, Ticket, Notification

User = get_user_model()

def _send_notifications_for_show(show: Show):
    # ако вече сме пращали – спирай
    if show.notified:
        return

    tags = show.tags.all()
    if not tags.exists():
        return

    now = timezone.localtime()
    today = now.date()
    current_time = now.time()

    # всички потребители с ИЗМИНАЛИ билети за представления с някой от тези тагове
    user_ids = (
        Ticket.objects
        .filter(session__show__tags__in=tags)
        .filter(
            Q(session__date__lt=today) |
            Q(session__date=today, session__time__lt=current_time)
        )
        .values_list('user', flat=True)
        .distinct()
    )

    for uid in user_ids:
        user = User.objects.get(pk=uid)
        if not user.email:
            continue

        # анти-дублиране
        if Notification.objects.filter(user_id=uid, show=show).exists():
            continue

        # запис + имейл
        Notification.objects.create(user_id=uid, show=show)
        subject = f"Това може да ви хареса: {show.title}"
        html_body = render_to_string(
            "theater_app/emails/new_show_notification.html",
            {"user": user, "show": show, "site_url": settings.SITE_URL.rstrip('/')}
        )
        send_mail(subject, "", settings.DEFAULT_FROM_EMAIL, [user.email], html_message=html_body)

    # маркираме, че за това шоу вече сме пратили
    show.notified = True
    show.save(update_fields=["notified"])


@receiver(m2m_changed, sender=Show.tags.through)
def show_tags_changed(sender, instance: Show, action, **kwargs):
    # пускаме при първото реално добавяне на тагове към новото шоу
    if action == "post_add":
        _send_notifications_for_show(instance)
