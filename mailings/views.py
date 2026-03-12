from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, ListView, TemplateView, UpdateView

from .models import Attempt, Mailing, Message, Recipient


class HomeView(TemplateView):
    """
    Главная страница с общей статистикой рассылок и получателей.
    """

    template_name = "home.html"

    def get_context_data(self, **kwargs):
        """Добавляет в контекст статистику"""
        context = super().get_context_data(**kwargs)
        now = timezone.now()
        context["total_mailings"] = Mailing.objects.count()
        context["active_mailings"] = Mailing.objects.filter(
            start_time__lte=now,
            end_time__gte=now,
        ).count()
        context["total_recipients"] = Recipient.objects.count()
        return context


# --------------------- Recipient Views ---------------------
class RecipientListView(LoginRequiredMixin, ListView):
    """
    Список получателей текущего пользователя.
    """

    model = Recipient
    template_name = "recipients/recipient_list.html"

    def get_queryset(self):
        """Возвращает только получателей текущего пользователя."""
        return Recipient.objects.filter(owner=self.request.user)


class RecipientCreateView(LoginRequiredMixin, CreateView):
    """
    Создание нового получателя.
    """

    model = Recipient
    fields = ("email", "full_name", "comment")
    template_name = "recipients/recipient_form.html"
    success_url = reverse_lazy("mailings:recipients_list")

    def form_valid(self, form):
        """Устанавливает текущего пользователя как владельца перед сохранением."""
        form.instance.owner = self.request.user
        return super().form_valid(form)


class RecipientUpdateView(LoginRequiredMixin, UpdateView):
    """
    Редактирование существующего получателя
    """

    model = Recipient
    fields = ("email", "full_name", "comment")
    template_name = "recipients/recipient_form.html"
    success_url = reverse_lazy("mailings:recipients_list")


class RecipientDeleteView(LoginRequiredMixin, DeleteView):
    """
    Удаление получателя.
    """

    model = Recipient
    template_name = "recipients/recipient_confirm_delete.html"
    success_url = reverse_lazy("mailings:recipients_list")


# --------------------- Message Views ---------------------
class MessageListView(LoginRequiredMixin, ListView):
    """
    Список сообщений текущего пользователя.
    """

    model = Message
    template_name = "messages/message_list.html"

    def get_queryset(self):
        """Возвращает только сообщения текущего пользователя."""
        return Message.objects.filter(owner=self.request.user)


class MessageCreateView(LoginRequiredMixin, CreateView):
    """
    Создание нового сообщения
    """

    model = Message
    fields = ("subject", "body")
    template_name = "messages/message_form.html"
    success_url = reverse_lazy("mailings:messages_list")

    def form_valid(self, form):
        """Устанавливает текущего пользователя как владельца перед сохранением."""
        form.instance.owner = self.request.user
        return super().form_valid(form)


class MessageUpdateView(LoginRequiredMixin, UpdateView):
    """
    Редактирование существующего сообщения.
    """

    model = Message
    fields = ("subject", "body")
    template_name = "messages/message_form.html"
    success_url = reverse_lazy("mailings:messages_list")


class MessageDeleteView(LoginRequiredMixin, DeleteView):
    """
    Удаление сообщения.
    """

    model = Message
    template_name = "messages/message_confirm_delete.html"
    success_url = reverse_lazy("mailings:messages_list")


# --------------------- Mailing Views ---------------------
class MailingListView(LoginRequiredMixin, ListView):
    """
    Список рассылок текущего пользователя.
    """

    model = Mailing
    template_name = "mailings/mailing_list.html"

    def get_queryset(self):
        """Возвращает только рассылки текущего пользователя."""
        return Mailing.objects.filter(owner=self.request.user)


class MailingCreateView(LoginRequiredMixin, CreateView):
    """
    Создание новой рассылки.
    """

    model = Mailing
    fields = ("start_time", "end_time", "message", "recipients")
    template_name = "mailings/mailing_form.html"
    success_url = reverse_lazy("mailings:list")

    def form_valid(self, form):
        """Устанавливает текущего пользователя как владельца перед сохранением."""
        form.instance.owner = self.request.user
        return super().form_valid(form)


class MailingUpdateView(LoginRequiredMixin, UpdateView):
    """
    Редактирование существующей рассылки.
    """

    model = Mailing
    fields = ("start_time", "end_time", "message", "recipients")
    template_name = "mailings/mailing_form.html"
    success_url = reverse_lazy("mailings:list")


class MailingDeleteView(LoginRequiredMixin, DeleteView):
    """
    Удаление рассылки.
    """

    model = Mailing
    template_name = "mailings/mailing_confirm_delete.html"
    success_url = reverse_lazy("mailings:list")


# --------------------- Send Mailing ---------------------
def send_mailing(request, pk):
    """
    Запуск рассылки и отправка писем всем получателям.

    Создает объект Attempt для каждой попытки отправки:
        - статус "success" при успешной отправке
        - статус "failed" при ошибке

    После завершения отображает сообщение об успешном запуске рассылки.
    """
    mailing = get_object_or_404(Mailing, pk=pk, owner=request.user)

    now = timezone.localtime(timezone.now())
    start = timezone.localtime(mailing.start_time)
    end = timezone.localtime(mailing.end_time)

    for recipient in mailing.recipients.all():
        try:
            send_mail(
                mailing.message.subject,
                mailing.message.body,
                None,
                [recipient.email],
            )
            Attempt.objects.create(
                mailing=mailing,
                status=Attempt.STATUS_SUCCESS,
                server_response="OK",
            )
        except Exception as error:
            Attempt.objects.create(
                mailing=mailing,
                status=Attempt.STATUS_FAILED,
                server_response=str(error),
            )

    messages.success(request, "Рассылка запущена")
    return redirect("mailings:list")


# --------------------- Attempt Views ---------------------
class AttemptListView(LoginRequiredMixin, ListView):
    """
    Список всех попыток отправки рассылок текущего пользователя.
    """

    model = Attempt
    template_name = "attempts/attempt_list.html"

    def get_queryset(self):
        """Возвращает только попытки текущего пользователя."""
        # Показываем только попытки текущего пользователя
        return Attempt.objects.filter(mailing__owner=self.request.user)
