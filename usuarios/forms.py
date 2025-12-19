from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import Usuario


class UsuarioCrearForm(UserCreationForm):
    """Formulario para que el ADMIN cree usuarios (admin / vendedor / comprador)."""
    class Meta:
        model = Usuario
        fields = ['username', 'first_name', 'last_name', 'email', 'rol']


class UsuarioEditarForm(UserChangeForm):
    """Formulario para editar usuarios desde el panel admin (sin password)."""
    password = None  # ocultar campo password

    class Meta:
        model = Usuario
        fields = ['first_name', 'last_name', 'email', 'rol']


class RegistroClienteForm(UserCreationForm):
    """
    Formulario de registro público para compradores.
    No se expone el campo 'rol' (siempre será COMPRADOR).
    """
    email = forms.EmailField(label="Correo electrónico", required=True)
    first_name = forms.CharField(label="Nombre", required=True)
    last_name = forms.CharField(label="Apellido", required=True)

    class Meta:
        model = Usuario
        fields = ["username", "first_name", "last_name", "email", "password1", "password2"]

    def clean_email(self):
        email = self.cleaned_data["email"]
        if Usuario.objects.filter(email=email).exists():
            raise forms.ValidationError("Este correo ya está registrado.")
        return email
