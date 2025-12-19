# pagos/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.conf import settings
from django.utils import timezone
from django.http import JsonResponse, HttpResponse
import uuid

#from transbank.webpay.webpay_plus.transaction import Transaction
# from transbank.common.integration_type import IntegrationType
# from transbank.common.options import WebpayOptions

from .models import TransaccionWebpay
from carrito.models import Pedido, ItemPedido

# Configurar SDK de Transbank
def configurar_webpay():
    """Configura el SDK de Webpay con las credenciales"""
    commerce_code = settings.WEBPAY_CONFIG['COMMERCE_CODE']
    api_key = settings.WEBPAY_CONFIG['API_KEY']
    environment = settings.WEBPAY_CONFIG['ENVIRONMENT']
    
    if environment == 'integration':
        integration_type = IntegrationType.TEST
    else:
        integration_type = IntegrationType.LIVE
    
    return WebpayOptions(commerce_code, api_key, integration_type)

# pagos/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.conf import settings
from django.utils import timezone
from django.http import JsonResponse, HttpResponse
import uuid

# from transbank.webpay.webpay_plus.transaction import Transaction
# from transbank.common.integration_type import IntegrationType
# from transbank.common.options import WebpayOptions

from .models import TransaccionWebpay
from carrito.models import Pedido, ItemPedido

# Configurar SDK de Transbank
def configurar_webpay():
    """Configura el SDK de Webpay con las credenciales"""
    commerce_code = settings.WEBPAY_CONFIG['COMMERCE_CODE']
    api_key = settings.WEBPAY_CONFIG['API_KEY']
    environment = settings.WEBPAY_CONFIG['ENVIRONMENT']
    
    if environment == 'integration':
        integration_type = IntegrationType.TEST
    else:
        integration_type = IntegrationType.LIVE
    
    return WebpayOptions(commerce_code, api_key, integration_type)

# ============================================================================
# VISTA 1: INICIAR PAGO (Desde el carrito del cliente)
# ============================================================================

@login_required
@require_POST
def iniciar_pago_webpay(request):
    """
    Vista para iniciar el pago con Webpay desde el carrito
    Se llama cuando el cliente presiona "Pagar con Webpay"
    """
    try:
        # Obtener el carrito del usuario
        carrito = request.session.get('carrito', {})
        
        if not carrito:
            messages.error(request, 'Tu carrito está vacío')
            return redirect('carrito:ver_carrito')
        
        # Calcular total
        total = 0
        for item_id, item_data in carrito.items():
            total += item_data['precio'] * item_data['cantidad']
        
        # Convertir a entero (Webpay no acepta decimales)
        amount = int(total)
        
        # Generar IDs únicos
        buy_order = f"MC-{uuid.uuid4().hex[:20].upper()}"
        session_id = f"SES-{request.user.id}-{uuid.uuid4().hex[:10]}"
        
        # Crear pedido en estado "pendiente_pago"
        pedido = Pedido.objects.create(
            usuario=request.user,
            numero_pedido=buy_order,
            total=amount,
            estado='pendiente_pago',
            metodo_pago='webpay'
        )
        
        # Guardar items del pedido
        for item_id, item_data in carrito.items():
            ItemPedido.objects.create(
                pedido=pedido,
                producto_id=item_id,
                cantidad=item_data['cantidad'],
                precio_unitario=item_data['precio']
            )
        
        # Crear transacción en BD
        transaccion = TransaccionWebpay.objects.create(
            buy_order=buy_order,
            session_id=session_id,
            amount=amount,
            pedido=pedido,
            usuario=request.user,
            estado='iniciada',
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        # Configurar Webpay
        options = configurar_webpay()
        
        # Crear transacción en Webpay
        response = Transaction(options).create(
            buy_order=buy_order,
            session_id=session_id,
            amount=amount,
            return_url=settings.WEBPAY_RETURN_URL
        )
        
        # Guardar token de Webpay
        transaccion.token = response['token']
        transaccion.estado = 'pendiente'
        transaccion.save()
        
        # Redirigir a Webpay
        return redirect(response['url'] + '?token_ws=' + response['token'])
        
    except Exception as e:
        messages.error(request, f'Error al iniciar el pago: {str(e)}')
        return redirect('carrito:ver_carrito')

# ============================================================================
# VISTA 2: RETORNO DE WEBPAY (Después de pagar)
# ============================================================================

@csrf_exempt
def retorno_webpay(request):
    """
    Vista que recibe la respuesta de Webpay después del pago
    Webpay redirige aquí con el resultado de la transacción
    """
    try:
        # Obtener token de la URL
        token = request.GET.get('token_ws') or request.POST.get('token_ws')
        
        if not token:
            messages.error(request, 'Token de transacción no válido')
            return redirect('carrito:ver_carrito')
        
        # Buscar transacción
        try:
            transaccion = TransaccionWebpay.objects.get(token=token)
        except TransaccionWebpay.DoesNotExist:
            messages.error(request, 'Transacción no encontrada')
            return redirect('carrito:ver_carrito')
        
        # Configurar Webpay
        options = configurar_webpay()
        
        # Confirmar transacción con Webpay
        response = Transaction(options).commit(token)
        
        # Guardar respuesta de Webpay
        transaccion.vci = response.get('vci')
        transaccion.authorization_code = response.get('authorization_code')
        transaccion.payment_type_code = response.get('payment_type_code')
        transaccion.response_code = response.get('response_code')
        transaccion.installments_number = response.get('installments_number')
        transaccion.card_number = response.get('card_detail', {}).get('card_number')
        transaccion.fecha_autorizacion = timezone.now()
        
        # Verificar si el pago fue autorizado
        if response['response_code'] == 0:
            transaccion.estado = 'autorizada'
            transaccion.pedido.estado = 'confirmado'
            transaccion.pedido.fecha_confirmacion = timezone.now()
            transaccion.pedido.save()
            
            # Limpiar carrito
            request.session['carrito'] = {}
            request.session.modified = True
            
            messages.success(request, '¡Pago realizado con éxito!')
            
            # Redirigir a página de confirmación
            return redirect('pagos:confirmacion_pago', transaccion_id=transaccion.id)
        else:
            transaccion.estado = 'rechazada'
            transaccion.pedido.estado = 'cancelado'
            transaccion.pedido.save()
            
            messages.error(request, 'El pago fue rechazado. Por favor intenta nuevamente.')
            return redirect('carrito:ver_carrito')
        
        transaccion.save()
        
    except Exception as e:
        messages.error(request, f'Error al procesar el pago: {str(e)}')
        return redirect('carrito:ver_carrito')

# ============================================================================
# VISTA 3: CONFIRMACIÓN DE PAGO
# ============================================================================

@login_required
def confirmacion_pago(request, transaccion_id):
    """Vista para mostrar la confirmación del pago"""
    transaccion = get_object_or_404(
        TransaccionWebpay, 
        id=transaccion_id, 
        usuario=request.user
    )
    
    context = {
        'transaccion': transaccion,
        'pedido': transaccion.pedido
    }
    return render(request, 'pagos/confirmacion.html', context)

# ============================================================================
# VISTA 4: WEBHOOK (Opcional - para notificaciones asíncronas)
# ============================================================================

@csrf_exempt
@require_POST
def webhook_webpay(request):
    """
    Webhook para recibir notificaciones de Webpay
    (Configurar URL en portal de Transbank)
    """
    try:
        # Procesar notificación
        # Implementar según necesidades
        return JsonResponse({'status': 'ok'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

# ============================================================================
# VISTA ADMIN: REVISAR TRANSACCIONES
# ============================================================================

from django.contrib.admin.views.decorators import staff_member_required

@staff_member_required
def dashboard_transacciones(request):
    """Dashboard para administradores con todas las transacciones"""
    transacciones = TransaccionWebpay.objects.select_related(
        'pedido', 'usuario'
    ).order_by('-fecha_creacion')
    
    # Filtros
    estado_filtro = request.GET.get('estado')
    if estado_filtro:
        transacciones = transacciones.filter(estado=estado_filtro)
    
    # Estadísticas
    stats = {
        'total_transacciones': transacciones.count(),
        'autorizadas': transacciones.filter(estado='autorizada').count(),
        'rechazadas': transacciones.filter(estado='rechazada').count(),
        'pendientes': transacciones.filter(estado='pendiente').count(),
        'monto_total': sum(t.amount for t in transacciones.filter(estado='autorizada'))
    }
    
    context = {
        'transacciones': transacciones,
        'stats': stats,
        'estado_filtro': estado_filtro
    }
    return render(request, 'admin/dashboard_transacciones.html', context)