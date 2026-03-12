from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView as DjangoLoginView
from django.contrib.auth.views import LogoutView as DjangoLogoutView
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, UpdateView

from .forms import UserProfileForm, UserRegisterForm
from .models import User


class LoginView(DjangoLoginView):
    """
    ViewSet для входа пользователя.
    """

    template_name = "users/login.html"


class LogoutView(DjangoLogoutView):
    """
    ViewSet для выхода пользователя.
    """

    next_page = reverse_lazy("mailings:home")


class RegisterView(CreateView):
    """
    ViewSet для регистрации нового пользователя.
    """

    model = User
    form_class = UserRegisterForm
    template_name = "users/register.html"
    success_url = reverse_lazy("mailings:home")

    def form_valid(self, form):
        """После успешного сохранения формы выполняет автоматический вход пользователя."""
        response = super().form_valid(form)
        login(self.request, self.object)
        return response


class ProfileView(LoginRequiredMixin, TemplateView):
    """
    Просмотр профиля текущего пользователя.
    """

    template_name = "users/profile.html"


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    """
    Редактирование профиля текущего пользователя.
    """

    model = User
    form_class = UserProfileForm
    template_name = "users/profile_form.html"
    success_url = reverse_lazy("users:profile")

    def get_object(self, queryset=None):
        """Возвращает текущего пользователя для редактирования профиля."""
        return self.request.user
