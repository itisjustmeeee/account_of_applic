
from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import CustomUser


class CustomUserCreationForm(UserCreationForm):

    class Meta(UserCreationForm.Meta):
        model = CustomUser

        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
        )


class ProfileUpdateForm(forms.ModelForm):

    class Meta:
        model = CustomUser

        # username намеренно отсутствует
        fields = (
            'first_name',
            'last_name',
            'email',
        )

        labels = {
            'first_name': 'Имя',
            'last_name': 'Фамилия',
            'email': 'Электронная почта',
        }

        widgets = {
            'first_name': forms.TextInput(
                attrs={'placeholder': 'Введите имя'}
            ),
            'last_name': forms.TextInput(
                attrs={'placeholder': 'Введите фамилию'}
            ),
            'email': forms.EmailInput(
                attrs={'placeholder': 'Введите электронную почту'}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['first_name'].required = True
        self.fields['email'].required = True
