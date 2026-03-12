from django.contrib import admin

from .models import Attempt, Mailing, Message, Recipient


@admin.register(Recipient)
class RecipientAdmin(admin.ModelAdmin):
    """
    Админка для модели Recipient.
    """

    list_display = ("email", "owner", "full_name")
    search_fields = ("email", "full_name", "owner__username")
    list_filter = ("owner",)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    """
    Админка для модели Message.
    """

    list_display = ("subject", "owner")
    search_fields = ("subject", "owner__username")
    list_filter = ("owner",)


@admin.register(Mailing)
class MailingAdmin(admin.ModelAdmin):
    """
    Админка для модели Mailing.
    """

    list_display = ("id", "owner", "start_time", "end_time", "status", "is_active")
    list_filter = ("is_active", "start_time", "end_time")
    search_fields = ("owner__username", "message__subject")


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    """
    Админка для модели Attempt.
    """

    list_display = ("mailing", "status", "attempt_time")
    list_filter = ("status", "attempt_time")
    search_fields = ("mailing__owner__username",)
