from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'usuarios'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # CRUD usuarios (solo admin)
    path('lista/', views.UsuarioListaView.as_view(), name='lista'),
    path('crear/', views.UsuarioCrearView.as_view(), name='crear'),
    path('editar/<int:pk>/', views.UsuarioEditarView.as_view(), name='editar'),
    path('eliminar/<int:pk>/', views.UsuarioEliminarView.as_view(), name='eliminar'),

    # Registro de clientes desde el catálogo público
    path('registro_cliente/', views.registro_cliente, name='registro_cliente'),

    # 🔐 Recuperar contraseña (simulación mediante consola)
    path(
        'password_reset/',
        auth_views.PasswordResetView.as_view(
            template_name='usuarios/password_reset.html',
            email_template_name='usuarios/password_reset_email.txt',
            subject_template_name='usuarios/password_reset_subject.txt',
            success_url='/usuarios/password_reset_done/',
        ),
        name='password_reset',
    ),
    path(
        'password_reset_done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='usuarios/password_reset_done.html'
        ),
        name='password_reset_done',
    ),
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='usuarios/password_reset_confirm.html',
            success_url='/usuarios/reset_complete/',
        ),
        name='password_reset_confirm',
    ),
    path(
        'reset_complete/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='usuarios/password_reset_complete.html'
        ),
        name='password_reset_complete',
    ),
]