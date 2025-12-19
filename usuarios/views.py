from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from .models import Usuario
from .forms import UsuarioCrearForm, UsuarioEditarForm, RegistroClienteForm


# --- Mixins y permisos ---


class SoloAdminMixin(UserPassesTestMixin):
    """Solo los usuarios administradores pueden acceder."""
    def test_func(self):
        user = self.request.user
        if not user.is_authenticated:
            return False

        if hasattr(user, "es_admin"):
            attr = getattr(user, "es_admin")
            return attr() if callable(attr) else bool(attr)
        return False

    def handle_no_permission(self):
        messages.error(self.request, "Solo un administrador puede acceder a esta sección.")
        return redirect('inventario:dashboard')


# --- Autenticación ---


def login_view(request):
    """
    Vista de inicio de sesión.
    Si entra un usuario autenticado por GET, se cierra su sesión para evitar confusiones.
    """
    if request.user.is_authenticated and request.method == "GET":
        logout(request)
        messages.info(request, "Tu sesión anterior se cerró automáticamente por seguridad.")
        return redirect('usuarios:login')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Bienvenido {user.username} 👋")

            # 🔹 Admin → dashboard interno
            if getattr(user, "es_admin", False) or user.is_staff:
                return redirect('inventario:dashboard')

            # 🔹 Vendedor → listado de reservas
            if getattr(user, "es_vendedor", False):
                return redirect('inventario:reservas_lista')

            # 🔹 Comprador → NUEVO dashboard de cliente
            if getattr(user, "es_comprador", False):
                return redirect('inventario:cliente_dashboard')

            # 🔹 Cualquier otro caso raro → landing pública
            return redirect('inventario:landing')

        else:
            messages.error(request, "Usuario o contraseña incorrectos.")
    else:
        form = AuthenticationForm()

    return render(request, 'usuarios/login.html', {'form': form})



@login_required
def logout_view(request):
    """Cierra sesión y vuelve al login."""
    logout(request)
    messages.info(request, "Has cerrado sesión correctamente.")
    return redirect('usuarios:login')


# --- CRUD de usuarios (solo admin) ---


class UsuarioListaView(LoginRequiredMixin, SoloAdminMixin, ListView):
    model = Usuario
    template_name = 'usuarios/usuarios_list.html'
    context_object_name = 'usuarios'
    ordering = ['username']


class UsuarioCrearView(LoginRequiredMixin, SoloAdminMixin, CreateView):
    model = Usuario
    form_class = UsuarioCrearForm
    template_name = 'usuarios/usuario_form.html'
    success_url = reverse_lazy('usuarios:lista')

    def form_valid(self, form):
        messages.success(self.request, "Usuario creado correctamente.")
        return super().form_valid(form)


class UsuarioEditarView(LoginRequiredMixin, SoloAdminMixin, UpdateView):
    model = Usuario
    form_class = UsuarioEditarForm
    template_name = 'usuarios/usuario_form.html'
    success_url = reverse_lazy('usuarios:lista')

    def form_valid(self, form):
        messages.success(self.request, "Usuario actualizado correctamente.")
        return super().form_valid(form)


class UsuarioEliminarView(LoginRequiredMixin, SoloAdminMixin, DeleteView):
    model = Usuario
    template_name = 'usuarios/usuario_confirm_delete.html'
    success_url = reverse_lazy('usuarios:lista')

    def delete(self, request, *args, **kwargs):
        messages.warning(self.request, "Usuario eliminado correctamente.")
        return super().delete(request, *args, **kwargs)


# --- Registro público de compradores ---


def registro_cliente(request):
    """
    Registro público de clientes COMPRADORES.
    Ahora incluye:
    - Hash de contraseña correcto
    - Rol comprador forzado
    - Login automático después de registrarse
    - Redirección respetando ?next=
    """
    next_url = request.GET.get('next', reverse_lazy('inventario:landing'))

    if request.method == 'POST':
        form = RegistroClienteForm(request.POST)

        if form.is_valid():
            user = form.save(commit=False)

            # 🔐 Rol fijo comprador
            user.rol = Usuario.Roles.COMPRADOR
            user.is_staff = False
            user.is_superuser = False

            # Si tu modelo tiene algún flag extra:
            if hasattr(user, "es_cliente"):
                user.es_cliente = True

            # 🔑 HASH DE CONTRASEÑA CORRECTO
            password = (
                form.cleaned_data.get("password1")
                or form.cleaned_data.get("password")
            )
            if password:
                user.set_password(password)

            # Guardamos el usuario
            user.save()

            # 🔥 LOGIN AUTOMÁTICO
            login(request, user)

            messages.success(request, "Cuenta creada correctamente. ¡Bienvenido!")
            return redirect(next_url)

    else:
        form = RegistroClienteForm()

    return render(request, 'usuarios/registro_cliente.html', {'form': form})