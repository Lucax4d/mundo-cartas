# proveedores/forms.py
from django import forms
from inventario.models import Categoria, Producto
from proveedores.models import Proveedor
from django import forms
from django.forms import inlineformset_factory
from django.apps import apps
from .models import RecepcionMercancia
from .models import (
    Proveedor, 
    OrdenCompra, 
    DetalleOrdenCompra,
    RecepcionMercancia,
    DetalleRecepcion
)

# Obtener el modelo Producto de forma diferida
def get_producto_model():
    return apps.get_model('productos', 'Producto')


class ProveedorForm(forms.ModelForm):
    """Formulario para crear y editar proveedores"""
    class Meta:
        model = Proveedor
        fields = [
            'nombre', 'rut', 'contacto', 'email', 
            'telefono', 'direccion', 'activo', 'notas'
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'rut': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '12.345.678-9'}),
            'contacto': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+56 9 1234 5678'}),
            'direccion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'notas': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class OrdenCompraForm(forms.ModelForm):
    """Formulario para crear y editar órdenes de compra"""
    class Meta:
        model = OrdenCompra
        fields = [
            'proveedor', 'fecha_esperada', 
            'estado', 'notas'
        ]
        widgets = {
            'proveedor': forms.Select(attrs={'class': 'form-control', 'required': True}),
            'fecha_esperada': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'estado': forms.Select(attrs={'class': 'form-control'}),
            'notas': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Solo proveedores activos
        self.fields['proveedor'].queryset = Proveedor.objects.filter(activo=True)


class DetalleOrdenCompraForm(forms.ModelForm):
    """Formulario individual para cada detalle de orden"""
    class Meta:
        model = DetalleOrdenCompra
        fields = ['producto', 'cantidad', 'precio_unitario']
        widgets = {
            'producto': forms.Select(attrs={'class': 'form-control'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'step': 1}),
            'precio_unitario': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': 0}),
        }
    
    def clean_cantidad(self):
        """Validar cantidad"""
        cantidad = self.cleaned_data.get('cantidad')
        if cantidad and cantidad < 1:
            raise forms.ValidationError('La cantidad debe ser al menos 1')
        return cantidad
    
    def clean_precio_unitario(self):
        """Validar precio"""
        precio = self.cleaned_data.get('precio_unitario')
        if precio and precio < 0:
            raise forms.ValidationError('El precio debe ser mayor o igual a 0')
        return precio


class RecepcionMercanciaForm(forms.ModelForm):
    recibido_por = forms.CharField(
        label='Recibido Por',
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ej: Lucas'
        })
    )

    class Meta:
        model = RecepcionMercancia
        fields = ['fecha_recepcion', 'recibido_por', 'notas']
        widgets = {
            'fecha_recepcion': forms.DateTimeInput(
                attrs={'type': 'datetime-local', 'class': 'form-control'}
            ),
            'notas': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 3}
            )
        }

class FiltroStockBajoForm(forms.Form):
    """Formulario para filtrar productos con stock bajo"""
    stock_minimo = forms.IntegerField(
        required=False, 
        label='Stock mínimo',
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '10'}),
        initial=10
    )


class GenerarOrdenRapidaForm(forms.Form):
    """Formulario para generar órdenes de compra rápidas"""
    proveedor = forms.ModelChoiceField(
        queryset=Proveedor.objects.filter(activo=True),
        required=True,
        label='Proveedor',
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label='Seleccione un proveedor'
    )
    fecha_esperada = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        label='Fecha esperada de entrega'
    )
    productos = forms.CharField(
        widget=forms.HiddenInput(),
        required=True
    )


# ============================================================================
# FORMSETS - CONFIGURACIÓN CORREGIDA CON VALIDACIONES
# ============================================================================

def get_detalle_orden_formset(extra=1):
    """
    Retorna el formset para detalles de orden de compra.
    Permite crear órdenes con mínimo 1 producto.
    """
    return inlineformset_factory(
        OrdenCompra,
        DetalleOrdenCompra,
        fields=['producto', 'cantidad', 'precio_unitario'],
        extra=extra,  # Solo 1 formulario vacío por defecto
        min_num=1,  # Mínimo 1 producto requerido
        validate_min=True,  # Validar el mínimo
        can_delete=True,  # Permitir eliminar productos
        widgets={
            'producto': forms.Select(attrs={
                'class': 'form-control',
                'required': True
            }),
            'cantidad': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'step': '1',
                'required': True
            }),
            'precio_unitario': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'step': '0.01',
                'required': True
            }),
        }
    )


def get_detalle_recepcion_formset():
    """Retorna el formset para detalles de recepción"""
    return inlineformset_factory(
        RecepcionMercancia,
        DetalleRecepcion,
        fields=['detalle_orden', 'cantidad_recibida', 'en_buen_estado', 'observaciones'],
        extra=1,
        can_delete=True,
        widgets={
            'detalle_orden': forms.Select(attrs={'class': 'form-control'}),
            'cantidad_recibida': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'en_buen_estado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'observaciones': forms.TextInput(attrs={'class': 'form-control'}),
        }
    )


# Variables para mantener compatibilidad con el código existente
DetalleOrdenFormSet = None
DetalleRecepcionFormSet = None


class FiltroStockBajoForm(forms.Form):
    categoria = forms.ModelChoiceField(
        queryset=Categoria.objects.all(),
        required=False,
        empty_label="Todas las categorías",
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    
    proveedor = forms.ModelChoiceField(
        queryset=Proveedor.objects.filter(activo=True),
        required=False,
        empty_label="Todos los proveedores",
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )

