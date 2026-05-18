from PIL import Image, ImageDraw, ImageFont
from datetime import datetime
import os


def generar_factura_png(productos, total, metodo_pago, archivo_salida="factura.png"):
    # ============================
    # CONFIGURACIÓN DE LA IMAGEN
    # ============================
    width = 500
    height = 600
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)

    # Fuente (usa una genérica para evitar errores)
    try:
        font_title = ImageFont.truetype("arial.ttf", 28)
        font_text = ImageFont.truetype("arial.ttf", 18)
    except:
        font_title = ImageFont.load_default()
        font_text = ImageFont.load_default()

    y = 20

    # ============================
    # ENCABEZADO
    # ============================
    draw.text((20, y), "FACTURA DE VENTA", fill="black", font=font_title)
    y += 40

    fecha = datetime.now().strftime("%d/%m/%Y")
    hora = datetime.now().strftime("%H:%M")

    draw.text((20, y), f"Fecha: {fecha}", fill="black", font=font_text); y += 25
    draw.text((20, y), f"Hora: {hora}", fill="black", font=font_text); y += 35

    draw.line((10, y, width - 10, y), fill="black"); y += 15

    # ============================
    # LISTA DE PRODUCTOS
    # ============================
    for p in productos:
        nombre = p["nombre"]
        cantidad = p["cantidad"]
        precio = p["precio"]
        total_linea = cantidad * precio

        draw.text((20, y), f"{cantidad} x {nombre}", fill="black", font=font_text)
        draw.text((350, y), f"${total_linea:.2f}", fill="black", font=font_text)
        y += 25

    draw.line((10, y, width - 10, y), fill="black"); y += 15

    # ============================
    # TOTAL Y MÉTODO DE PAGO
    # ============================
    draw.text((20, y), f"TOTAL: ${total:.2f}", fill="black", font=font_title)
    y += 40

    draw.text((20, y), f"Método de pago: {metodo_pago}", fill="black", font=font_text)
    y += 40

    draw.text((20, y), "Gracias por su compra", fill="black", font=font_text)

    # ============================
    # RECORTAR IMAGEN
    # ============================
    img = img.crop((0, 0, width, y + 20))

    # ============================
    # GUARDAR ARCHIVO
    # ============================
    img.save(archivo_salida)

    return archivo_salida
