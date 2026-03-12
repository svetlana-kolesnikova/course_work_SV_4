from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User


class UserRegisterForm(UserCreationForm):
    """
    Форма для регистрации нового пользователя.
    """

    class Meta:
        model = User
        fields = ("email", "password1", "password2")


class UserProfileForm(forms.ModelForm):
    """
    Форма для редактирования профиля пользователя.
    """

    class Meta:
        model = User
        fields = ("avatar", "phone", "country")
