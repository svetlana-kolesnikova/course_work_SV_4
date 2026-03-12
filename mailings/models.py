from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

User = settings.AUTH_USER_MODEL


class Recipient(models.Model):
    """
    Модель получателя рассылки.
    """

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="recipients")
    email = models.EmailField()
    full_name = models.CharField(max_length=255)
    comment = models.TextField(blank=True)

    class Meta:
        unique_together = ("owner", "email")
        permissions = [
            ("view_all_recipients", "Can view all recipients"),
        ]

    def __str__(self):
        """Возвращает email получателя как строковое представление объекта."""
        return self.email


class Message(models.Model):
    """
    Модель сообщения для рассылки.
    """

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="messages")
    subject = models.CharField(max_length=255)
    body = models.TextField()

    class Meta:
        permissions = [
            ("view_all_messages", "Can view all messages"),
        ]

    def __str__(self):
        """Возвращает тему сообщения как строковое представление объекта."""
        return self.subject


class Mailing(models.Model):
    """
    Модель рассылки сообщений.
    """

    STATUS_CREATED = "created"
    STATUS_STARTED = "started"
    STATUS_FINISHED = "finished"

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="mailings")
    start_time = models.DateTimeField(help_text="ГГГГ-ММ-ДД ЧЧ:ММ:СС")
    end_time = models.DateTimeField(help_text="ГГГГ-ММ-ДД ЧЧ:ММ:СС")
    message = models.ForeignKey(Message, on_delete=models.CASCADE)
    recipients = models.ManyToManyField(Recipient)
    is_active = models.BooleanField(default=True)

    class Meta:
        permissions = [
            ("view_all_mailings", "Can view all mailings"),
            ("disable_mailing", "Can disable mailing"),
        ]

    def clean(self):
        """Валидация модели Mailing."""
        if self.start_time < timezone.now():
            raise ValidationError("Дата начала не может быть в прошлом")
        if self.start_time >= self.end_time:
            raise ValidationError("Дата начала должна быть раньше даты окончания")

    @property
    def status(self):
        """Вычисляемое свойство текущего статуса рассылки."""
        now = timezone.now()
        if now < self.start_time:
            return "Создана"
        if self.start_time <= now <= self.end_time:
            return "Запущена"
        return "Завершена"

    def __str__(self):
        """Возвращает строковое представление рассылки с её ID."""
        return f"Рассылка #{self.pk}"


class Attempt(models.Model):
    """
    Модель попытки отправки рассылки.
    """

    STATUS_SUCCESS = "success"
    STATUS_FAILED = "failed"

    STATUS_CHOICES = [
        (STATUS_SUCCESS, "Успешно"),
        (STATUS_FAILED, "Не успешно"),
    ]

    attempt_time = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)
    server_response = models.TextField()
    mailing = models.ForeignKey(Mailing, on_delete=models.CASCADE, related_name="attempts")

    def __str__(self):
        """Возвращает строковое представление попытки с рассылкой и статусом."""
        return f"{self.mailing} — {self.get_status_display()}"
