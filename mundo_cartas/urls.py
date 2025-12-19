# mundo_cartas/urls.py
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('auditoria/', include('auditoria.urls')),
    path('usuarios/', include('usuarios.urls')),
    path('', include('inventario.urls')),
    path('carrito/', include('carrito.urls')),
    path('ventas/', include('ventas.urls')),
    path('stock/', include('stock.urls')),
    path('reservas/', include('reservas.urls')),
    path('proveedores/', include('proveedores.urls')),
    path('pagos/', include('pagos.urls')),
]
# Servir imágenes en modo local
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
