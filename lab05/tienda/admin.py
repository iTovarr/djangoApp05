import csv
from django import forms
from django.contrib import admin
from django.http import HttpResponse
from django.utils.html import format_html
from django.shortcuts import render
from .models import Categoria, Producto, Cliente

class CantidadForm(forms.Form):
    cantidad = forms.IntegerField(label="Cantidad a sumar", min_value=1)

# --- DEFINICIÓN DE ACCIONES ---

@admin.action(description="🚀 Incrementar stock en 20 unidades")
def incrementar_stock(modeladmin, request, queryset):
    for producto in queryset:
        producto.stock += 20
        producto.save()
    modeladmin.message_user(request, "Se incrementó el stock con éxito.")

@admin.action(description="⚡ Incrementar stock (Elegir cantidad...)")
def incrementar_stock_manual(modeladmin, request, queryset):
    if 'apply' in request.POST:
        form = CantidadForm(request.POST)
        if form.is_valid():
            cantidad = form.cleaned_data['cantidad']
            for producto in queryset:
                producto.stock += cantidad
                producto.save()
            modeladmin.message_user(request, f"Se sumaron {cantidad} unidades correctamente.")
            return None

    form = CantidadForm()
    return render(request, 'admin/incrementar_stock.html', {
        'items': queryset,
        'form': form,
        'action': 'incrementar_stock_manual' # Este nombre debe coincidir con el de la función
    })

# Aquí estaba el error: el % debe ser %% para que Django no falle
@admin.action(description="💰 Aplicar descuento del 10%%")
def aplicar_descuento_10(modeladmin, request, queryset):
    for producto in queryset:
        producto.precio = round(float(producto.precio) * 0.90, 2)
        producto.save()
    modeladmin.message_user(request, "Precios actualizados con -10%.")

@admin.action(description="⚠️ Marcar como Liquidación")
def marcar_liquidacion(modeladmin, request, queryset):
    for producto in queryset:
        if not producto.nombre.startswith("[LIQUIDACIÓN]"):
            producto.nombre = f"[LIQUIDACIÓN] {producto.nombre}"
            producto.save()
    modeladmin.message_user(request, "Nombres actualizados para liquidación.")

@admin.action(description="📥 Exportar seleccionados a CSV")
def exportar_a_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="inventario.csv"'
    response.write(u'\ufeff'.encode('utf8'))
    writer = csv.writer(response)
    writer.writerow(['Nombre', 'Categoría', 'Precio', 'Stock'])
    for obj in queryset:
        writer.writerow([obj.nombre, obj.categoria, obj.precio, obj.stock])
    return response

# --- CONFIGURACIÓN DEL PANEL ---

class ProductoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'categoria', 'precio', 'stock', 'colorear_stock')
    list_filter = ('categoria', 'pub_date')
    search_fields = ('nombre',)
    actions = [
        incrementar_stock_manual,
        incrementar_stock,
        aplicar_descuento_10,
        marcar_liquidacion,
        exportar_a_csv
    ]

    @admin.display(description='Estado de Inventario')
    def colorear_stock(self, obj):
        if obj.stock == 0:
            return format_html('<span style="color: #e74c3c; font-weight: bold;">❌ SIN STOCK</span>')
        elif 1 <= obj.stock <= 5:
            return format_html('<span style="color: #f39c12; font-weight: bold;">⚠️ REABASTECER</span>')
        else:
            return format_html('<span style="color: #27ae60; font-weight: bold;">✅ DISPONIBLE</span>')

# --- REGISTRO DE MODELOS ---

admin.site.register(Categoria)
admin.site.register(Producto, ProductoAdmin)
admin.site.register(Cliente)

admin.site.site_header = "Sistema de Ventas Tecsup"
admin.site.index_title = "Gestión de Inventario y Clientes"
