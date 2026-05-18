import customtkinter as ctk
from PIL import Image
import webbrowser
import platform
import os
import json
from tkinter import messagebox
from datetime import datetime

from database import (
    obtener_inventario,
    obtener_tasa,
    guardar_tasa,
    actualizar_stock,
    registrar_venta,
    registrar_fiado,
    obtener_morosos,
    actualizar_fiado,
    actualizar_tablas,
    obtener_stock_producto      # <-- nueva función para consultar stock
)


# =======================================================================
# CLASE PRINCIPAL - PANTALLA DE VENTAS
# =======================================================================

class PantallaVentas(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="#0A0F1F")

        actualizar_tablas()

        # VARIABLES DE LA CLASE
        self.card_width = 160
        self.card_height = 130
        self.carrito = []
        self.ultimo_carrito = []               # copia para el ticket
        self.productos = []
        self.productos_filtrados = []

        # Variables para el pago
        self.metodo_seleccionado = None
        self.referencia_pago = ""
        self.monto_usd_recibido = 0
        self.monto_bs_recibido = 0
        self.moneda_unica = "USD"

        # Variables para el ticket
        self.metodo_guardado = ""
        self.referencia_guardada = ""

        # Cargar configuración del negocio
        self.cargar_configuracion()

        # FRAME PRINCIPAL
        main_frame = ctk.CTkFrame(self, fg_color="#0A0F1F")
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # ===================================================================
        # BARRA SUPERIOR - BUSCADOR Y ESCÁNER
        # ===================================================================
        top_frame = ctk.CTkFrame(main_frame, fg_color="#112240", corner_radius=10)
        top_frame.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(top_frame, text="🔍 Buscar:", text_color="white", font=("Arial", 12)).pack(side="left", padx=10)
        self.entry_buscar = ctk.CTkEntry(top_frame, width=250, placeholder_text="Nombre o código...",
                                         fg_color="#0A0F1F", border_color="#3B82F6")
        self.entry_buscar.pack(side="left", padx=5, pady=8)
        self.entry_buscar.bind("<KeyRelease>", self.buscar_producto)

        ctk.CTkLabel(top_frame, text="📷 Escáner:", text_color="white", font=("Arial", 12)).pack(side="left", padx=10)
        self.entry_codigo = ctk.CTkEntry(top_frame, width=150, placeholder_text="Código de barras...",
                                         fg_color="#0A0F1F", border_color="#3B82F6")
        self.entry_codigo.pack(side="left", padx=5, pady=8)
        self.entry_codigo.bind("<Return>", self.leer_codigo_barras)

        ctk.CTkButton(top_frame, text="✖ Limpiar", fg_color="#DC2626", hover_color="#B91C1C", width=80,
                      command=self.limpiar_busqueda).pack(side="left", padx=10)

        # ===================================================================
        # PANEL DE PRODUCTOS (IZQUIERDA) - CON SCROLL
        # ===================================================================
        productos_frame = ctk.CTkFrame(main_frame, fg_color="#0A0F1F")
        productos_frame.pack(side="left", fill="both", expand=True)

        self.canvas = ctk.CTkCanvas(productos_frame, bg="#0A0F1F", highlightthickness=0)
        self.canvas.pack(side="left", fill="both", expand=True)

        scrollbar = ctk.CTkScrollbar(productos_frame, command=self.canvas.yview, fg_color="#1A2A4A")
        scrollbar.pack(side="right", fill="y")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.productos_container = ctk.CTkFrame(self.canvas, fg_color="#0A0F1F")
        self.canvas.create_window((0, 0), window=self.productos_container, anchor="nw")

        self.productos_container.bind("<Configure>", self._on_container_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        # Scroll con teclado (verificando existencia)
        self.canvas.bind_all("<Up>", lambda e: self._on_scroll_tecla(e, -1))
        self.canvas.bind_all("<Down>", lambda e: self._on_scroll_tecla(e, 1))
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        # ===================================================================
        # PANEL DEL CARRITO (DERECHA)
        # ===================================================================
        carrito_frame = ctk.CTkFrame(main_frame, fg_color="#112240", corner_radius=15, width=320)
        carrito_frame.pack(side="right", fill="y", padx=(10, 0))
        carrito_frame.pack_propagate(False)

        ctk.CTkLabel(carrito_frame, text="🛒 CARRITO DE COMPRAS", text_color="#FFFFFF",
                     font=("Arial", 18, "bold")).pack(pady=8)

        tasa_frame = ctk.CTkFrame(carrito_frame, fg_color="#1A2A4A", corner_radius=8)
        tasa_frame.pack(fill="x", padx=8, pady=5)

        ctk.CTkLabel(tasa_frame, text="Tasa Bs/USD:", text_color="#CCCCCC", font=("Arial", 11)).pack(side="left", padx=8)

        self.entry_tasa = ctk.CTkEntry(tasa_frame, width=80, fg_color="#0A0F1F", border_color="#3B82F6", height=28)
        self.entry_tasa.insert(0, str(obtener_tasa()))
        self.entry_tasa.pack(side="right", padx=8)

        ctk.CTkButton(tasa_frame, text="Guardar", fg_color="#3B82F6", hover_color="#2563EB", width=50, height=28,
                      font=("Arial", 10), command=self.guardar_tasa_sistema).pack(side="right", padx=5)

        self.carrito_items = ctk.CTkScrollableFrame(carrito_frame, fg_color="#112240", height=250)
        self.carrito_items.pack(fill="both", expand=True, pady=8, padx=8)

        resumen_frame = ctk.CTkFrame(carrito_frame, fg_color="#1A2A4A", corner_radius=8)
        resumen_frame.pack(fill="x", padx=8, pady=5)

        self.label_total_usd = ctk.CTkLabel(resumen_frame, text="Total: $0.00", text_color="#3B82F6",
                                            font=("Arial", 16, "bold"))
        self.label_total_usd.pack(pady=3)

        self.label_total_bs = ctk.CTkLabel(resumen_frame, text="Bs 0.00", text_color="#10B981",
                                           font=("Arial", 14, "bold"))
        self.label_total_bs.pack(pady=3)

        self.btn_pagar = ctk.CTkButton(carrito_frame, text="💳 PAGAR", fg_color="#10B981", hover_color="#059669",
                                       font=("Arial", 16, "bold"), height=40, corner_radius=8,
                                       command=self.abrir_ventana_pago)
        self.btn_pagar.pack(pady=8, padx=8, fill="x")

        self.cargar_productos_desde_bd()

    # =======================================================================
    # CONFIGURACIÓN DEL NEGOCIO
    # =======================================================================
    def cargar_configuracion(self):
        ruta_config = "config/config.json"
        self.config = {
            "nombre_negocio": "tu tiendita actual",
            "rif": "j5009755",
            "telefono": "045555",
            "direccion": "Av. Principal, Local 1"
        }
        if os.path.exists(ruta_config):
            try:
                with open(ruta_config, "r") as f:
                    config_guardada = json.load(f)
                    self.config.update(config_guardada)
            except:
                pass

    # =======================================================================
    # MÉTODOS DE SCROLL (con verificación de existencia)
    # =======================================================================
    def _on_container_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        width = event.width
        if width < 600:
            columnas = 3
        elif width < 800:
            columnas = 4
        else:
            columnas = 5
        if hasattr(self, 'productos_filtrados') and self.productos_filtrados:
            self.reorganizar_productos(columnas, self.productos_filtrados)

    def _on_mousewheel(self, event):
        if hasattr(self, 'canvas') and self.canvas.winfo_exists():
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _on_scroll_tecla(self, event, delta):
        if hasattr(self, 'canvas') and self.canvas.winfo_exists():
            self.canvas.yview_scroll(delta, "units")

    # =======================================================================
    # CONFIGURACIÓN - TASA DEL DÍA
    # =======================================================================
    def guardar_tasa_sistema(self):
        try:
            tasa = float(self.entry_tasa.get())
            guardar_tasa(tasa)
        except:
            pass

    # =======================================================================
    # PRODUCTOS - BÚSQUEDA Y FILTRADO
    # =======================================================================
    def buscar_producto(self, event=None):
        texto = self.entry_buscar.get().lower()
        if not texto:
            self.productos_filtrados = self.productos.copy()
        else:
            self.productos_filtrados = [p for p in self.productos
                                        if texto in p['nombre'].lower()
                                        or texto in p.get('codigo_barra', '').lower()]
        self.reorganizar_productos(4, self.productos_filtrados)

    def leer_codigo_barras(self, event=None):
        codigo = self.entry_codigo.get().strip()
        if not codigo:
            return
        for p in self.productos:
            if p.get('codigo_barra') == codigo:
                self.ventana_cantidad(p['nombre'], p['precio'])
                self.entry_codigo.delete(0, ctk.END)
                return
        messagebox.showerror("Error", f"Producto con código {codigo} no encontrado")

    def limpiar_busqueda(self):
        self.entry_buscar.delete(0, ctk.END)
        self.productos_filtrados = self.productos.copy()
        self.reorganizar_productos(4, self.productos_filtrados)

    # =======================================================================
    # PRODUCTOS - CARGA DE BASE DE DATOS
    # =======================================================================
    def cargar_productos_desde_bd(self):
        self.productos = obtener_inventario()
        self.productos_filtrados = self.productos.copy()
        self.reorganizar_productos(4, self.productos_filtrados)

    def reorganizar_productos(self, columnas, productos):
        for w in self.productos_container.winfo_children():
            w.destroy()
        for idx, producto in enumerate(productos):
            fila = idx // columnas
            columna = idx % columnas
            self.agregar_tarjeta_producto(producto, fila, columna)

    # =======================================================================
    # PRODUCTOS - TARJETAS INDIVIDUALES
    # =======================================================================
    def agregar_tarjeta_producto(self, producto, fila, columna):
        tarjeta = ctk.CTkFrame(self.productos_container, fg_color="#112240", corner_radius=10,
                               width=self.card_width, height=self.card_height)
        tarjeta.grid(row=fila, column=columna, padx=6, pady=6, sticky="n")
        tarjeta.grid_propagate(False)

        def on_click(event=None):
            self.ventana_cantidad(producto['nombre'], producto['precio'])
        tarjeta.bind("<Button-1>", on_click)

        ruta_img = f"imagenes/{producto['nombre']}.png"
        try:
            if os.path.exists(ruta_img):
                img = ctk.CTkImage(Image.open(ruta_img), size=(50, 50))
            else:
                img = ctk.CTkImage(Image.new("RGB", (50, 50), "#1A2A4A"), size=(50, 50))
        except:
            img = None

        if img:
            lbl_img = ctk.CTkLabel(tarjeta, image=img, text="")
            lbl_img.pack(pady=(5, 0))
            lbl_img.bind("<Button-1>", on_click)

        nombre = producto['nombre'][:14] + ".." if len(producto['nombre']) > 14 else producto['nombre']
        lbl_nombre = ctk.CTkLabel(tarjeta, text=nombre, text_color="#FFFFFF", font=("Arial", 11, "bold"))
        lbl_nombre.pack(pady=(3, 0))
        lbl_nombre.bind("<Button-1>", on_click)

        lbl_precio = ctk.CTkLabel(tarjeta, text=f"${producto['precio']:.2f}", text_color="#3B82F6",
                                  font=("Arial", 12, "bold"))
        lbl_precio.pack()
        lbl_precio.bind("<Button-1>", on_click)

        stock_color = "#FF5555" if producto['stock'] < 5 else "#888888"
        lbl_stock = ctk.CTkLabel(tarjeta, text=f"Stock: {producto['stock']}", text_color=stock_color, font=("Arial", 9))
        lbl_stock.pack()
        lbl_stock.bind("<Button-1>", on_click)

        ctk.CTkButton(tarjeta, text="Agregar", fg_color="#3B82F6", hover_color="#2563EB",
                      font=("Arial", 10, "bold"), corner_radius=6, width=70, height=28,
                      command=lambda: self.ventana_cantidad(producto['nombre'], producto['precio'])).pack(pady=5)

    # =======================================================================
    # CANTIDAD - VENTANA PARA INGRESAR CANTIDAD (CON ENTER)
    # =======================================================================
    def ventana_cantidad(self, nombre, precio):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Cantidad")
        dialog.geometry("320x220")
        dialog.configure(fg_color="#112240")
        dialog.grab_set()
        dialog.resizable(False, False)

        ctk.CTkLabel(dialog, text=f"📦 {nombre}", font=("Arial", 16, "bold"), text_color="white").pack(pady=15)
        ctk.CTkLabel(dialog, text=f"Precio unitario: ${precio:.2f}", font=("Arial", 12), text_color="#3B82F6").pack()

        ctk.CTkLabel(dialog, text="Cantidad:", font=("Arial", 14), text_color="white").pack(pady=(15, 5))
        entry_cantidad = ctk.CTkEntry(dialog, width=150, fg_color="#0A0F1F", border_color="#3B82F6", font=("Arial", 14))
        entry_cantidad.pack(pady=5)
        entry_cantidad.insert(0, "1")
        entry_cantidad.focus()

        def confirmar(event=None):
            try:
                cantidad = float(entry_cantidad.get())
                if cantidad > 0:
                    self.agregar_producto_carrito(nombre, precio, cantidad)
                    dialog.destroy()
                else:
                    messagebox.showwarning("Cantidad inválida", "Ingrese una cantidad mayor a 0")
            except:
                messagebox.showerror("Error", "Ingrese un número válido")

        entry_cantidad.bind("<Return>", confirmar)

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=15)
        ctk.CTkButton(btn_frame, text="✓ Agregar", fg_color="#10B981", hover_color="#059669", width=100,
                      command=confirmar).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="✖ Cancelar", fg_color="#DC2626", hover_color="#B91C1C", width=100,
                      command=dialog.destroy).pack(side="left", padx=10)
        dialog.bind("<Return>", confirmar)

    # =======================================================================
    # CARRITO - AGREGAR CON VALIDACIÓN DE STOCK
    # =======================================================================
    def agregar_producto_carrito(self, nombre, precio, cantidad=1):
        # Obtener stock disponible en la base de datos
        stock_disponible = obtener_stock_producto(nombre)

        # Calcular cuánto ya hay en el carrito
        cantidad_en_carrito = 0
        for item in self.carrito:
            if item["nombre"] == nombre:
                cantidad_en_carrito = item["cantidad"]
                break

        nueva_cantidad_total = cantidad_en_carrito + cantidad

        if nueva_cantidad_total > stock_disponible:
            messagebox.showerror(
                "Stock insuficiente",
                f"No hay suficiente stock de '{nombre}'.\n\n"
                f"Stock disponible: {stock_disponible}\n"
                f"Ya tienes en carrito: {cantidad_en_carrito}\n"
                f"Intentas agregar: {cantidad}\n"
                f"Total sería: {nueva_cantidad_total}\n\n"
                f"No se puede agregar."
            )
            return

        # Si ya existe, aumenta la cantidad
        for item in self.carrito:
            if item["nombre"] == nombre:
                item["cantidad"] += cantidad
                self.actualizar_carrito_visual()
                return

        # Nuevo producto
        self.carrito.append({"nombre": nombre, "precio": precio, "cantidad": cantidad})
        self.actualizar_carrito_visual()

    def actualizar_carrito_visual(self):
        for widget in self.carrito_items.winfo_children():
            widget.destroy()
        total_usd = 0
        for item in self.carrito:
            subtotal = item["precio"] * item["cantidad"]
            total_usd += subtotal
            fila = ctk.CTkFrame(self.carrito_items, fg_color="#1A2A4A", corner_radius=6)
            fila.pack(fill="x", pady=2, padx=3)
            ctk.CTkLabel(fila, text=f"{item['cantidad']:.0f}", text_color="#3B82F6", font=("Arial", 10, "bold"), width=30).pack(side="left", padx=3)
            ctk.CTkLabel(fila, text="x", text_color="#888888", font=("Arial", 9)).pack(side="left")
            nombre_corto = item['nombre'][:12] + ".." if len(item['nombre']) > 12 else item['nombre']
            ctk.CTkLabel(fila, text=nombre_corto, text_color="#FFFFFF", font=("Arial", 9)).pack(side="left", padx=3, expand=True, fill="x")
            ctk.CTkLabel(fila, text=f"${subtotal:.2f}", text_color="#10B981", font=("Arial", 9, "bold")).pack(side="right", padx=3)
            ctk.CTkButton(fila, text="✖", width=22, height=22, fg_color="#DC2626", hover_color="#B91C1C",
                          corner_radius=4, font=("Arial", 8),
                          command=lambda n=item['nombre']: self.eliminar_producto(n)).pack(side="right", padx=3)
        self.label_total_usd.configure(text=f"Total: ${total_usd:.2f}")
        try:
            tasa = float(self.entry_tasa.get())
            self.label_total_bs.configure(text=f"Bs {total_usd * tasa:,.0f}")
        except:
            self.label_total_bs.configure(text="Bs 0")

    def eliminar_producto(self, nombre):
        self.carrito = [item for item in self.carrito if item["nombre"] != nombre]
        self.actualizar_carrito_visual()

    # =======================================================================
    # VENTANA DE PAGO (solo se muestra la estructura, sin cambios profundos)
    # =======================================================================
    def abrir_ventana_pago(self):
        if not self.carrito:
            return

        self.win_pago = ctk.CTkToplevel(self)
        self.win_pago.title("Seleccionar Método de Pago")
        self.win_pago.geometry("580x800")
        self.win_pago.configure(fg_color="#0A0F1F")
        self.win_pago.grab_set()
        self.win_pago.resizable(False, False)

        total_usd = sum(item["precio"] * item["cantidad"] for item in self.carrito)
        tasa = float(self.entry_tasa.get())
        total_bs = total_usd * tasa

        main_scroll = ctk.CTkScrollableFrame(self.win_pago, fg_color="#0A0F1F", scrollbar_button_color="#3B82F6")
        main_scroll.pack(fill="both", expand=True, padx=15, pady=15)

        tabview = ctk.CTkTabview(main_scroll, fg_color="#112240", segmented_button_fg_color="#1A2A4A", height=680)
        tabview.pack(fill="both", expand=True)

        tab_normal = tabview.add("💵 PAGO NORMAL")
        tab_fiado = tabview.add("📋 FIADO")

        # ----- TAB NORMAL (resumido, igual que antes) -----
        total_frame = ctk.CTkFrame(tab_normal, fg_color="#112240", corner_radius=12)
        total_frame.pack(fill="x", padx=20, pady=(15, 10))
        ctk.CTkLabel(total_frame, text="💰 TOTAL A PAGAR", font=("Arial", 16, "bold"), text_color="#FBBF24").pack(pady=(10, 5))
        ctk.CTkLabel(total_frame, text=f"${total_usd:.2f} USD", font=("Arial", 32, "bold"), text_color="#3B82F6").pack()
        ctk.CTkLabel(total_frame, text=f"Bs {total_bs:,.2f}", font=("Arial", 18), text_color="#10B981").pack(pady=(0, 10))

        switch_frame = ctk.CTkFrame(tab_normal, fg_color="#1A2A4A", corner_radius=12)
        switch_frame.pack(fill="x", padx=20, pady=5)
        self.pago_mixto = ctk.BooleanVar(value=False)
        self.switch_mixto = ctk.CTkSwitch(
            switch_frame, text="🔄 PAGO MIXTO (USD + BS al mismo tiempo)",
            variable=self.pago_mixto, command=self.toggle_pago_mixto,
            font=("Arial", 13, "bold"), text_color="#FBBF24"
        )
        self.switch_mixto.pack(pady=10)

        self.panel_selector = ctk.CTkFrame(tab_normal, fg_color="#0A0F1F")
        selector_frame = ctk.CTkFrame(self.panel_selector, fg_color="#1A2A4A", corner_radius=12)
        selector_frame.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(selector_frame, text="💰 Seleccione moneda de pago:", font=("Arial", 13, "bold"), text_color="white").pack(pady=(8, 5))
        btn_selector_frame = ctk.CTkFrame(selector_frame, fg_color="transparent")
        btn_selector_frame.pack(pady=5)
        self.btn_usd_unico = ctk.CTkButton(btn_selector_frame, text="USD", fg_color="#3B82F6", hover_color="#2563EB",
                                           width=100, height=38, font=("Arial", 14, "bold"),
                                           command=lambda: self.cambiar_moneda_unico("USD"))
        self.btn_usd_unico.pack(side="left", padx=15, pady=5)
        self.btn_bs_unico = ctk.CTkButton(btn_selector_frame, text="BS", fg_color="#1A2A4A", hover_color="#10B981",
                                          width=100, height=38, font=("Arial", 14, "bold"),
                                          command=lambda: self.cambiar_moneda_unico("BS"))
        self.btn_bs_unico.pack(side="left", padx=15, pady=5)

        # Paneles de monto
        self.panel_unico = ctk.CTkFrame(tab_normal, fg_color="#0A0F1F")
        monto_frame_unico = ctk.CTkFrame(self.panel_unico, fg_color="#1A2A4A", corner_radius=12)
        monto_frame_unico.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(monto_frame_unico, text="💵 Monto recibido:", font=("Arial", 13, "bold"), text_color="white").pack(side="left", padx=15)
        self.entry_monto_unico = ctk.CTkEntry(monto_frame_unico, width=200, fg_color="#0A0F1F", border_color="#3B82F6", font=("Arial", 16))
        self.entry_monto_unico.pack(side="right", padx=15, pady=10)
        self.entry_monto_unico.bind("<KeyRelease>", lambda e: self.calcular_vuelto_unico(total_usd, tasa))

        self.panel_mixto = ctk.CTkFrame(tab_normal, fg_color="#0A0F1F")
        mixto_usd_frame = ctk.CTkFrame(self.panel_mixto, fg_color="#1A2A4A", corner_radius=12)
        mixto_usd_frame.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(mixto_usd_frame, text="💵 Monto recibido en USD:", font=("Arial", 13, "bold"), text_color="#3B82F6").pack(side="left", padx=15)
        self.entry_monto_mixto_usd = ctk.CTkEntry(mixto_usd_frame, width=200, fg_color="#0A0F1F", border_color="#3B82F6", font=("Arial", 14))
        self.entry_monto_mixto_usd.pack(side="right", padx=15, pady=10)
        self.entry_monto_mixto_usd.bind("<KeyRelease>", lambda e: self.calcular_vuelto_mixto(total_usd, tasa))
        mixto_bs_frame = ctk.CTkFrame(self.panel_mixto, fg_color="#1A2A4A", corner_radius=12)
        mixto_bs_frame.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(mixto_bs_frame, text="💵 Monto recibido en BS:", font=("Arial", 13, "bold"), text_color="#10B981").pack(side="left", padx=15)
        self.entry_monto_mixto_bs = ctk.CTkEntry(mixto_bs_frame, width=200, fg_color="#0A0F1F", border_color="#3B82F6", font=("Arial", 14))
        self.entry_monto_mixto_bs.pack(side="right", padx=15, pady=10)
        self.entry_monto_mixto_bs.bind("<KeyRelease>", lambda e: self.calcular_vuelto_mixto(total_usd, tasa))

        # Métodos de pago
        ctk.CTkLabel(tab_normal, text="💳 MÉTODO DE PAGO", font=("Arial", 14, "bold"), text_color="white").pack(pady=(15, 5))
        metodos_grid = ctk.CTkFrame(tab_normal, fg_color="transparent")
        metodos_grid.pack(pady=5, padx=20)
        metodos = [
            ("💵 Efectivo", "efectivo"),
            ("💵 Divisa", "divisa"),
            ("💳 Punto", "punto"),
            ("📱 Pago Móvil", "pago_movil"),
            ("🏦 Biopago", "biopago"),
            ("💲 Otros", "otros")
        ]
        self.metodo_seleccionado = None
        for idx, (texto, key) in enumerate(metodos):
            row = idx // 3
            col = idx % 3
            frame = ctk.CTkFrame(metodos_grid, fg_color="#1A2A4A", corner_radius=8)
            frame.grid(row=row, column=col, padx=5, pady=5, sticky="ew")
            metodos_grid.grid_columnconfigure(0, weight=1)
            metodos_grid.grid_columnconfigure(1, weight=1)
            metodos_grid.grid_columnconfigure(2, weight=1)
            btn = ctk.CTkButton(frame, text=texto, fg_color="#0A0F1F", hover_color="#3B82F6",
                                font=("Arial", 12), height=35, corner_radius=6,
                                command=lambda k=key, t=texto: self.seleccionar_metodo_pago(k, t))
            btn.pack(fill="x", padx=5, pady=5)

        self.label_metodo = ctk.CTkLabel(tab_normal, text="", font=("Arial", 12), text_color="#FBBF24")
        self.label_metodo.pack(pady=5)

        self.ref_frame = ctk.CTkFrame(tab_normal, fg_color="#1A2A4A", corner_radius=10)
        ctk.CTkLabel(self.ref_frame, text="📱 Referencia de Pago Móvil:", font=("Arial", 12), text_color="#AAAAAA").pack(pady=(8, 0))
        self.entry_referencia = ctk.CTkEntry(self.ref_frame, width=350, placeholder_text="Ingrese número de referencia...",
                                             fg_color="#0A0F1F", border_color="#3B82F6", height=35)
        self.entry_referencia.pack(pady=5, padx=10)

        vuelto_frame = ctk.CTkFrame(tab_normal, fg_color="#1A2A4A", corner_radius=12)
        vuelto_frame.pack(fill="x", padx=20, pady=15)
        ctk.CTkLabel(vuelto_frame, text="💰 VUELTO", font=("Arial", 14, "bold"), text_color="#FBBF24").pack(pady=(8, 5))
        self.label_vuelto_usd = ctk.CTkLabel(vuelto_frame, text="Vuelto USD: $0.00", font=("Arial", 16, "bold"), text_color="#10B981")
        self.label_vuelto_usd.pack(pady=3)
        self.label_vuelto_bs = ctk.CTkLabel(vuelto_frame, text="Vuelto Bs: Bs 0.00", font=("Arial", 16, "bold"), text_color="#10B981")
        self.label_vuelto_bs.pack(pady=3)

        ctk.CTkButton(tab_normal, text="✅ CONFIRMAR PAGO", fg_color="#10B981", hover_color="#059669",
                      font=("Arial", 18, "bold"), height=50,
                      command=lambda: self.finalizar_venta_normal(total_usd, tasa)).pack(pady=20, padx=30, fill="x")

        # TAB FIADO (sin cambios)
        ctk.CTkLabel(tab_fiado, text=f"💰 TOTAL A FIAR: ${total_usd:.2f}", font=("Arial", 22, "bold"), text_color="#FBBF24").pack(pady=15)
        datos_frame = ctk.CTkFrame(tab_fiado, fg_color="#1A2A4A", corner_radius=12)
        datos_frame.pack(pady=10, padx=20, fill="x")
        ctk.CTkLabel(datos_frame, text="🔍 Cédula del cliente:", font=("Arial", 12), text_color="white").pack(pady=(10, 0))
        self.cedula_entry = ctk.CTkEntry(datos_frame, width=250, placeholder_text="Ingrese cédula...",
                                         fg_color="#0A0F1F", border_color="#3B82F6", height=35)
        self.cedula_entry.pack(pady=5)
        self.cedula_entry.bind("<KeyRelease>", self.buscar_cliente_fiado)
        ctk.CTkLabel(datos_frame, text="📝 Nombre completo:", font=("Arial", 12), text_color="white").pack(pady=(10, 0))
        self.nombre_fiado = ctk.CTkEntry(datos_frame, width=250, fg_color="#0A0F1F", border_color="#3B82F6", height=35)
        self.nombre_fiado.pack(pady=5)
        self.label_deuda = ctk.CTkLabel(datos_frame, text="💰 Deuda pendiente: $0.00", font=("Arial", 13), text_color="#FF5555")
        self.label_deuda.pack(pady=5)
        self.label_deuda_total = ctk.CTkLabel(datos_frame, text=f"💰 Nueva deuda total: ${total_usd:.2f}", font=("Arial", 13, "bold"), text_color="#FBBF24")
        self.label_deuda_total.pack(pady=5)
        self.cliente_id = None
        self.deuda_actual = 0
        ctk.CTkButton(tab_fiado, text="✅ CONFIRMAR FIADO", fg_color="#F59E0B", hover_color="#D97706",
                      font=("Arial", 16, "bold"), height=45,
                      command=lambda: self.finalizar_fiado(total_usd)).pack(pady=20, padx=30, fill="x")

        ctk.CTkButton(self.win_pago, text="❌ Cancelar", fg_color="#DC2626", hover_color="#B91C1C", height=40,
                      command=self.cerrar_ventana_pago).pack(pady=(0, 15), padx=30, fill="x")

        self.toggle_pago_mixto()
        self.cambiar_moneda_unico("USD")

    # -----------------------------------------------------------------------
    # Métodos auxiliares de pago (sin cambios en su lógica)
    # -----------------------------------------------------------------------
    def cerrar_ventana_pago(self):
        if hasattr(self, 'win_pago') and self.win_pago.winfo_exists():
            self.win_pago.grab_release()
            self.win_pago.destroy()

    def toggle_pago_mixto(self):
        if self.pago_mixto.get():
            self.panel_selector.pack_forget()
            self.panel_unico.pack_forget()
            self.panel_mixto.pack(fill="x", padx=20, pady=5)
        else:
            self.panel_selector.pack(fill="x", padx=20, pady=5)
            self.panel_mixto.pack_forget()
            self.panel_unico.pack(fill="x", padx=20, pady=5)

    def cambiar_moneda_unico(self, moneda):
        self.moneda_unica = moneda
        if moneda == "USD":
            self.btn_usd_unico.configure(fg_color="#3B82F6")
            self.btn_bs_unico.configure(fg_color="#1A2A4A")
            self.entry_monto_unico.configure(placeholder_text="Ej: 25.00")
        else:
            self.btn_usd_unico.configure(fg_color="#1A2A4A")
            self.btn_bs_unico.configure(fg_color="#10B981")
            self.entry_monto_unico.configure(placeholder_text="Ej: 12000.00")

    def calcular_vuelto_unico(self, total_usd, tasa):
        try:
            monto = float(self.entry_monto_unico.get() or "0")
        except:
            monto = 0
        if self.moneda_unica == "USD":
            monto_usd = monto
            monto_bs = 0
        else:
            monto_usd = monto / tasa if tasa > 0 else 0
            monto_bs = monto
        vuelto_usd = monto_usd - total_usd
        vuelto_bs = vuelto_usd * tasa if vuelto_usd > 0 else 0
        self.monto_usd_recibido = monto_usd
        self.monto_bs_recibido = monto_bs
        if vuelto_usd >= 0:
            self.label_vuelto_usd.configure(text=f"💰 Vuelto USD: ${vuelto_usd:.2f}", text_color="#10B981")
            self.label_vuelto_bs.configure(text=f"💰 Vuelto Bs: Bs {vuelto_bs:,.2f}", text_color="#10B981")
        else:
            self.label_vuelto_usd.configure(text=f"⚠️ Faltante USD: ${abs(vuelto_usd):.2f}", text_color="#FF5555")
            self.label_vuelto_bs.configure(text=f"⚠️ Faltante Bs: Bs {abs(vuelto_bs):,.2f}", text_color="#FF5555")

    def calcular_vuelto_mixto(self, total_usd, tasa):
        try:
            monto_usd = float(self.entry_monto_mixto_usd.get() or "0")
        except:
            monto_usd = 0
        try:
            monto_bs = float(self.entry_monto_mixto_bs.get() or "0")
        except:
            monto_bs = 0
        monto_bs_en_usd = monto_bs / tasa if tasa > 0 else 0
        total_recibido_usd = monto_usd + monto_bs_en_usd
        vuelto_usd = total_recibido_usd - total_usd
        vuelto_bs = vuelto_usd * tasa if vuelto_usd > 0 else 0
        self.monto_usd_recibido = monto_usd
        self.monto_bs_recibido = monto_bs
        if vuelto_usd >= 0:
            self.label_vuelto_usd.configure(text=f"💰 Vuelto USD: ${vuelto_usd:.2f}", text_color="#10B981")
            self.label_vuelto_bs.configure(text=f"💰 Vuelto Bs: Bs {vuelto_bs:,.2f}", text_color="#10B981")
        else:
            self.label_vuelto_usd.configure(text=f"⚠️ Faltante USD: ${abs(vuelto_usd):.2f}", text_color="#FF5555")
            self.label_vuelto_bs.configure(text=f"⚠️ Faltante Bs: Bs {abs(vuelto_bs):,.2f}", text_color="#FF5555")

    def seleccionar_metodo_pago(self, key, texto):
        self.metodo_seleccionado = key
        self.label_metodo.configure(text=f"✅ Método seleccionado: {texto}")
        if key == "pago_movil":
            self.ref_frame.pack(fill="x", padx=20, pady=10)
        else:
            self.ref_frame.pack_forget()

    # =======================================================================
    # FINALIZAR VENTA (con copia del carrito para el ticket)
    # =======================================================================
    def finalizar_venta_normal(self, total_usd, tasa):
        if not self.metodo_seleccionado:
            messagebox.showerror("Error", "❌ Seleccione un método de pago")
            return
        if self.pago_mixto.get():
            total_pagado = self.monto_usd_recibido + (self.monto_bs_recibido / tasa if tasa > 0 else 0)
        else:
            total_pagado = self.monto_usd_recibido
        if total_pagado < total_usd - 0.01:
            messagebox.showerror("Error", f"❌ Pago insuficiente\n\nTotal: ${total_usd:.2f}\nPagado: ${total_pagado:.2f}")
            return

        nombre_metodo = {
            "efectivo": "Efectivo BS",
            "divisa": "Divisa",
            "punto": "Punto",
            "pago_movil": "Pago Móvil",
            "biopago": "Biopago",
            "otros": "Otros"
        }.get(self.metodo_seleccionado, self.metodo_seleccionado)
        self.metodo_guardado = nombre_metodo
        self.referencia_guardada = self.entry_referencia.get() if self.metodo_seleccionado == "pago_movil" else ""

        # Registrar venta en la base de datos (descontar stock)
        for item in self.carrito:
            actualizar_stock(item["nombre"], item["cantidad"])
        registrar_venta(self.carrito, total_usd, self.metodo_guardado, self.referencia_guardada)

        # Guardar copia del carrito para el ticket y limpiar
        self.ultimo_carrito = self.carrito.copy()
        self.carrito = []
        self.actualizar_carrito_visual()

        if hasattr(self, 'win_pago') and self.win_pago.winfo_exists():
            self.win_pago.grab_release()
            self.win_pago.destroy()

        self.ventana_venta_exitosa()

    def finalizar_fiado(self, total_usd):
        cedula = self.cedula_entry.get().strip()
        nombre = self.nombre_fiado.get().strip()
        if not cedula or not nombre:
            messagebox.showerror("Error", "❌ Cédula y nombre son obligatorios")
            return
        morosos = obtener_morosos()
        cliente_existente = None
        for m in morosos:
            if m.get("telefono", "") == cedula:
                cliente_existente = m
                break
        if cliente_existente:
            nueva_deuda = cliente_existente["total"] + total_usd
            actualizar_fiado(cliente_existente["id"], nueva_deuda)
            messagebox.showinfo("Fiado registrado", f"💰 Deuda actualizada: ${nueva_deuda:.2f}")
        else:
            registrar_fiado(nombre, cedula, total_usd)
            messagebox.showinfo("Fiado registrado", f"💰 Nuevo fiado registrado: ${total_usd:.2f}")

        self.metodo_guardado = "FIADO"
        self.referencia_guardada = f"Cliente: {nombre} - Cédula: {cedula}"
        self.monto_usd_recibido = 0
        self.monto_bs_recibido = 0

        for item in self.carrito:
            actualizar_stock(item["nombre"], item["cantidad"])
        registrar_venta(self.carrito, total_usd, f"FIADO - {nombre}", cedula)

        self.ultimo_carrito = self.carrito.copy()
        self.carrito = []
        self.actualizar_carrito_visual()

        if hasattr(self, 'win_pago') and self.win_pago.winfo_exists():
            self.win_pago.grab_release()
            self.win_pago.destroy()

        self.ventana_venta_exitosa()

    def buscar_cliente_fiado(self, event=None):
        cedula = self.cedula_entry.get().strip()
        total_usd = sum(item["precio"] * item["cantidad"] for item in self.carrito)
        if not cedula:
            self.cliente_id = None
            self.deuda_actual = 0
            self.label_deuda.configure(text="💰 Deuda pendiente: $0.00")
            self.label_deuda_total.configure(text=f"💰 Nueva deuda total: ${total_usd:.2f}")
            return
        morosos = obtener_morosos()
        for m in morosos:
            if m.get("telefono", "") == cedula:
                self.cliente_id = m["id"]
                self.deuda_actual = m["total"]
                self.nombre_fiado.delete(0, ctk.END)
                self.nombre_fiado.insert(0, m["nombre"])
                self.label_deuda.configure(text=f"⚠️ Deuda pendiente: ${self.deuda_actual:.2f}", text_color="#FF5555")
                self.label_deuda_total.configure(text=f"💰 Nueva deuda total: ${self.deuda_actual + total_usd:.2f}", text_color="#FBBF24")
                return
        self.cliente_id = None
        self.deuda_actual = 0
        self.label_deuda.configure(text="✅ Cliente nuevo - Sin deuda", text_color="#10B981")
        self.label_deuda_total.configure(text=f"💰 Nueva deuda total: ${total_usd:.2f}", text_color="#FBBF24")

    # =======================================================================
    # TICKET - FACTURA MEJORADA (usa ultimo_carrito)
    # =======================================================================
    def ventana_venta_exitosa(self):
        self.win_ok = ctk.CTkToplevel(self)
        self.win_ok.title("Venta exitosa")
        self.win_ok.geometry("400x300")
        self.win_ok.configure(fg_color="#112240")
        self.win_ok.grab_set()
        ctk.CTkLabel(self.win_ok, text="✅ VENTA EXITOSA", font=("Arial", 24, "bold"), text_color="#10B981").pack(pady=20)
        ctk.CTkButton(self.win_ok, text="🖨️ IMPRIMIR TICKET", fg_color="#3B82F6", hover_color="#2563EB",
                      font=("Arial", 16, "bold"), height=40,
                      command=self.imprimir_ticket).pack(pady=10, fill="x", padx=40)
        ctk.CTkButton(self.win_ok, text="📱 ENVIAR POR WHATSAPP", fg_color="#25D366", hover_color="#128C7E",
                      font=("Arial", 16, "bold"), height=40,
                      command=self.enviar_whatsapp).pack(pady=10, fill="x", padx=40)
        ctk.CTkButton(self.win_ok, text="❌ CERRAR", fg_color="#444444", hover_color="#222222",
                      font=("Arial", 16, "bold"), height=40,
                      command=self.win_ok.destroy).pack(pady=10, fill="x", padx=40)

    def generar_ticket_texto(self):
        fecha = datetime.now().strftime("%d/%m/%Y")
        hora = datetime.now().strftime("%I:%M %p")
        lineas = []
        lineas.append(f"{' ' * 10}{self.config['nombre_negocio']}")
        lineas.append(f"{' ' * 12}RIF: {self.config['rif']}")
        lineas.append(f"Teléfono: {self.config['telefono']}")
        lineas.append(f"Dirección: {self.config['direccion']}")
        lineas.append("=" * 44)
        lineas.append(f"Fecha: {fecha}        Hora: {hora}")
        lineas.append("=" * 44)
        lineas.append(f"{'CANT':<5} {'DESCRIPCIÓN':<24} {'PRECIO':>7} {'TOTAL':>8}")
        lineas.append("-" * 44)

        tasa = float(self.entry_tasa.get())
        total_usd = 0

        # Usar la copia guardada del último carrito
        for item in self.ultimo_carrito:
            nombre = item["nombre"]
            cantidad = item["cantidad"]
            precio = item["precio"]
            subtotal = precio * cantidad
            total_usd += subtotal
            nombre_corto = nombre[:24] if len(nombre) <= 24 else nombre[:21] + "..."
            lineas.append(f"{cantidad:<5.0f} {nombre_corto:<24} ${precio:>6.2f} ${subtotal:>7.2f}")

        total_bs = total_usd * tasa
        lineas.append("-" * 44)
        lineas.append(f"{'SUBTOTAL USD:':>34} ${total_usd:>8.2f}")
        lineas.append(f"{'TASA Bs/USD:':>34} {tasa:>8.2f}")
        lineas.append(f"{'SUBTOTAL Bs:':>34} Bs{total_bs:>9.2f}")
        lineas.append("-" * 44)

        if hasattr(self, 'metodo_guardado') and self.metodo_guardado:
            lineas.append(f"{'FORMA DE PAGO:':<20} {self.metodo_guardado}")
            if self.metodo_seleccionado == "pago_movil" and self.referencia_guardada:
                lineas.append(f"{'REFERENCIA:':<20} {self.referencia_guardada}")

        monto_bs_en_usd = self.monto_bs_recibido / tasa if tasa > 0 else 0
        total_recibido = self.monto_usd_recibido + monto_bs_en_usd
        vuelto_usd = total_recibido - total_usd

        if self.moneda_unica == "USD" or self.pago_mixto.get():
            if self.monto_usd_recibido > 0:
                lineas.append(f"{'MONTO RECIBIDO USD:':<20} ${self.monto_usd_recibido:>8.2f}")
        else:
            if self.monto_bs_recibido > 0:
                lineas.append(f"{'MONTO RECIBIDO Bs:':<20} Bs{self.monto_bs_recibido:>9.2f}")

        if vuelto_usd > 0.01:
            vuelto_bs = vuelto_usd * tasa
            lineas.append(f"{'VUELTO USD:':<20} ${vuelto_usd:>8.2f}")
            lineas.append(f"{'VUELTO Bs:':<20} Bs{vuelto_bs:>9.2f}")

        lineas.append("=" * 44)
        lineas.append(f"{' ' * 12}¡Gracias por su compra!")
        lineas.append(f"{' ' * 10}Síguenos en @{self.config['nombre_negocio'].replace(' ', '')}")
        return "\n".join(lineas)

    def imprimir_ticket(self):
        ticket = self.generar_ticket_texto()
        with open("ticket.txt", "w", encoding="utf-8") as f:
            f.write(ticket)
        if platform.system() == "Windows":
            os.startfile("ticket.txt", "print")
        self.win_ok.destroy()

    def enviar_whatsapp(self):
        ticket = self.generar_ticket_texto()
        mensaje = ticket.replace("\n", "%0A")
        webbrowser.open(f"https://wa.me/?text={mensaje}")
        self.win_ok.destroy()

    # =======================================================================
    # LIMPIEZA AL DESTRUIR LA PANTALLA (EVITA ERRORES DE SCROLL)
    # =======================================================================
    def destroy(self):
        try:
            self.canvas.unbind_all("<Up>")
            self.canvas.unbind_all("<Down>")
            self.canvas.unbind_all("<MouseWheel>")
        except:
            pass
        super().destroy()