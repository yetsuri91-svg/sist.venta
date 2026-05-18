import customtkinter as ctk
from PIL import Image
import os


class TarjetaProducto(ctk.CTkFrame):
    def __init__(self, master, producto, on_agregar_callback):
        super().__init__(master, fg_color="#222222", corner_radius=10)

        self.producto = producto
        self.on_agregar_callback = on_agregar_callback

        # ============================
        # IMAGEN DEL PRODUCTO
        # ============================
        ruta_img = f"imagenes/{producto.nombre}.png"

        if os.path.exists(ruta_img):
            img = ctk.CTkImage(Image.open(ruta_img), size=(80, 80))
        else:
            img = ctk.CTkImage(Image.new("RGB", (80, 80), "gray"), size=(80, 80))

        ctk.CTkLabel(self, image=img, text="").pack(pady=5)

        # ============================
        # NOMBRE
        # ============================
        ctk.CTkLabel(
            self,
            text=producto.nombre,
            font=("Arial", 16, "bold"),
            text_color="white"
        ).pack()

        # ============================
        # PRECIO
        # ============================
        ctk.CTkLabel(
            self,
            text=f"${producto.precio}",
            font=("Arial", 14),
            text_color="#00E5FF"
        ).pack()

        # ============================
        # STOCK
        # ============================
        ctk.CTkLabel(
            self,
            text=f"Stock: {producto.stock} {producto.unidad}",
            font=("Arial", 12),
            text_color="#CCCCCC"
        ).pack(pady=2)

        # ============================
        # BOTÓN AGREGAR
        # ============================
        ctk.CTkButton(
            self,
            text="Agregar",
            fg_color="#2E7D32",
            hover_color="#1B5E20",
            command=self.agregar
        ).pack(pady=8)

    # ============================================================
    # LLAMAR A LA FUNCIÓN DE PANTALLA_VENTAS
    # ============================================================
    def agregar(self):
        self.on_agregar_callback(self.producto)
