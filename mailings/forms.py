from django import forms

from .models import Mailing, Message, Recipient


class RecipientForm(forms.ModelForm):
    """
    Форма для создания и редактирования объекта Recipient.
    """

    class Meta:
        model = Recipient
        fields = ("email", "full_name", "comment")


class MessageForm(forms.ModelForm):
    """
    Форма для создания и редактирования объекта Message.
    """

    class Meta:
        model = Message
        fields = ("subject", "body")


class MailingForm(forms.ModelForm):
    """
    Форма для создания и редактирования объекта Mailing.
    """

    class Meta:
        model = Mailing
        fields = ("start_time", "end_time", "message", "recipients", "is_active")
        widgets = {
            "recipients": forms.CheckboxSelectMultiple(),
        }
