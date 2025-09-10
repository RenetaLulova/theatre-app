# за бг съобщения във формата за регистрация

from django.contrib.auth.password_validation import MinimumLengthValidator
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

class BgMinimumLengthValidator(MinimumLengthValidator):
    def get_help_text(self):
        return _("Паролата трябва да съдържа най-малко %(min_length)d символа.") % {
            'min_length': self.min_length
        }

    def validate(self, password, user=None):
        if len(password) < self.min_length:
            raise ValidationError(
                _("Паролата е твърде кратка. Трябва да съдържа поне %(min_length)d символа."),
                code='password_too_short',
                params={'min_length': self.min_length},
            )


# from django.core.exceptions import ValidationError
# from django.utils.translation import gettext_lazy as _

# class AttributeSubstringPasswordValidator:
#     """
#     Забранява пароли, които съдържат като подниз някой от атрибутите:
#     username, first_name, last_name, email (без значение главни/малки).
#     """
#     def __init__(self, attributes=None):
#         self.attributes = attributes or ('username', 'first_name', 'last_name', 'email')

#     def validate(self, password, user=None):
#         if not user:
#             return
#         pw = (password or '').lower()
#         for attr in self.attributes:
#             val = getattr(user, attr, '') or ''
#             # при email взимаме и localpart преди @
#             candidates = [val]
#             if attr == 'email' and '@' in val:
#                 candidates.append(val.split('@', 1)[0])
#             for c in candidates:
#                 c = (c or '').strip().lower()
#                 if c and c in pw:
#                     raise ValidationError(
#                         _("Паролата не може да съдържа вашето %(attr)s."),
#                         code='password_contains_user_attribute',
#                         params={'attr': attr.replace('_', ' ')},
#                     )

#     def get_help_text(self):
#         return _("Паролата не трябва да съдържа ваши лични данни (потребителско име, име, фамилия или имейл).")
