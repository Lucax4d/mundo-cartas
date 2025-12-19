from django import forms
from .models import Producto, Reserva, Categoria, Subcategoria
from proveedores.models import Proveedor
from django import forms
from .models import Producto

class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = [
            'nombre', 'codigo', 'descripcion', 'categoria', 'subcategoria',
            'proveedor', 'precio', 'precio_compra', 'stock_actual', 
            'stock_minimo', 'activo', 'destacado', 'imagen'
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej: Pokémon Sword'
            }),
            'codigo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Código de barras o SKU',
                'id': 'id_codigo'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Descripción del producto...'
            }),
            'categoria': forms.Select(attrs={
                'class': 'form-select'
            }),
            'subcategoria': forms.Select(attrs={
                'class': 'form-select'
            }),
            'proveedor': forms.Select(attrs={
                'class': 'form-select'
            }),
            'precio': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0',
                'step': '1'
            }),
            'precio_compra': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0',
                'step': '1'
            }),
            'stock_actual': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0'
            }),
            'stock_minimo': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '1'
            }),
            'activo': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'destacado': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'imagen': forms.FileInput(attrs={
                'class': 'form-control',
                'id': 'id_imagen',
                'accept': 'image/*'
            })
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtrar solo proveedores activos
        try:
            self.fields['proveedor'].queryset = Proveedor.objects.filter(activo=True)
            self.fields['proveedor'].empty_label = "Seleccionar proveedor (opcional)"
        except Exception as e:
            # Si hay algún error con proveedores, simplemente no filtrar
            print(f"Advertencia: No se pudieron cargar proveedores - {e}")
            self.fields['proveedor'].required = False



class ReservaForm(forms.ModelForm):
    class Meta:
        model = Reserva
        fields = [
            "producto",
            "cliente_nombre",
            "cliente_email",
            "cantidad",
            "estado",
            "fecha_vencimiento",
        ]
        widgets = {
            "producto": forms.Select(
                attrs={"class": "form-select rounded-3"}
            ),
            "cliente_nombre": forms.TextInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "Nombre del cliente",
                }
            ),
            "cliente_email": forms.EmailInput(
                attrs={
                    "class": "form-control rounded-3",
                    "placeholder": "correo@ejemplo.cl",
                }
            ),
            "cantidad": forms.NumberInput(
                attrs={
                    "class": "form-control rounded-3",
                    "min": "1",
                }
            ),
            "estado": forms.Select(
                attrs={"class": "form-select rounded-3"}
            ),
            "fecha_vencimiento": forms.DateInput(
                attrs={
                    "type": "date",
                    "class": "form-control rounded-3",
                }
            ),
        }


class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nombre']

    def clean_nombre(self):
        nombre = self.cleaned_data['nombre'].strip()

        if Categoria.objects.filter(nombre__iexact=nombre).exists():
            raise forms.ValidationError("Ya existe una categoría con este nombre.")

        return nombre


class SubcategoriaForm(forms.ModelForm):
    class Meta:
        model = Subcategoria
        fields = ['nombre', 'categoria']

    def clean(self):
        cleaned_data = super().clean()
        nombre = cleaned_data.get('nombre')
        categoria = cleaned_data.get('categoria')

        if categoria and nombre:
            if Subcategoria.objects.filter(
                categoria=categoria,
                nombre__iexact=nombre
            ).exists():
                raise forms.ValidationError(
                    "Esta subcategoría ya existe dentro de esta categoría."
                )

        return cleaned_data