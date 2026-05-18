import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image
import os
import shutil

from database import (
    obtener_inventario,
    insertar_producto,
    actualizar_producto,
    eliminar_producto,
    obtener_categorias
)

# =======================================================================
# PANTALLA DE INVENTARIO - CON ESTILO AZUL OSCURO, ESCÁNER Y SWITCH PACA/UNIDAD
# =======================================================================

class PantallaInventario(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="#0A0F1F")

        # Título
        ctk.CTkLabel(
            self,
            text="INVENTARIO",
            font=("Arial", 26, "bold"),
            text_color="white"
        ).pack(pady=20)

        # ============================
        # BARRA SUPERIOR: BUSCADOR + ESCÁNER + FILTRO
        # ============================
        top_frame = ctk.CTkFrame(self, fg_color="#112240", corner_radius=10)
        top_frame.pack(fill="x", padx=20, pady=(0, 10))

        # Buscador por nombre
        ctk.CTkLabel(top_frame, text="🔍 Buscar:", text_color="white", font=("Arial", 12)).pack(side="left", padx=10)
        self.entry_buscar = ctk.CTkEntry(
            top_frame, 
            placeholder_text="Nombre...",
            fg_color="#0A0F1F",
            border_color="#3B82F6",
            width=180
        )
        self.entry_buscar.pack(side="left", padx=5, pady=8)
        self.entry_buscar.bind("<KeyRelease>", lambda e: self.mostrar_inventario())

        # Escáner de código de barras
        ctk.CTkLabel(top_frame, text="📷 Escáner:", text_color="white", font=("Arial", 12)).pack(side="left", padx=10)
        self.entry_codigo = ctk.CTkEntry(
            top_frame,
            placeholder_text="Código de barras...",
            fg_color="#0A0F1F",
            border_color="#3B82F6",
            width=150
        )
        self.entry_codigo.pack(side="left", padx=5, pady=8)
        self.entry_codigo.bind("<Return>", self.buscar_por_codigo)

        # Botón limpiar búsqueda
        ctk.CTkButton(
            top_frame,
            text="✖ Limpiar",
            fg_color="#DC2626",
            hover_color="#B91C1C",
            width=80,
            command=self.limpiar_busqueda
        ).pack(side="left", padx=10)

        # Filtro por categoría (a la derecha)
        categorias = ["Todas"] + obtener_categorias()
        self.combo_categoria = ctk.CTkComboBox(
            top_frame,
            values=categorias,
            fg_color="#0A0F1F",
            border_color="#3B82F6",
            button_color="#3B82F6",
            width=150
        )
        self.combo_categoria.set("Todas")
        self.combo_categoria.pack(side="right", padx=10)
        self.combo_categoria.bind("<<ComboboxSelected>>", lambda e: self.mostrar_inventario())

        # ============================
        # FRAME PRINCIPAL (lista scrollable)
        # ============================
        self.frame = ctk.CTkScrollableFrame(self, fg_color="#112240", corner_radius=10)
        self.frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Botón agregar producto
        ctk.CTkButton(
            self,
            text="+ Agregar Producto",
            fg_color="#2E7D32",
            hover_color="#1B5E20",
            font=("Arial", 14, "bold"),
            corner_radius=8,
            command=self.ventana_agregar
        ).pack(pady=10)

        self.mostrar_inventario()

    # ============================================================
    # ESCÁNER: BUSCAR POR CÓDIGO DE BARRAS
    # ============================================================
    def buscar_por_codigo(self, event=None):
        codigo = self.entry_codigo.get().strip()
        if not codigo:
            return
        # Limpiar buscador de nombre para que no interfiera
        self.entry_buscar.delete(0, ctk.END)
        # Mostrar productos cuyo código coincida exactamente o contenga
        inventario = obtener_inventario()
        resultados = [p for p in inventario if codigo in p.get("codigo_barra", "")]
        if resultados:
            self.productos_filtrados = resultados
        else:
            self.productos_filtrados = []
            messagebox.showinfo("Sin resultados", f"No se encontró producto con código {codigo}")
        self.mostrar_inventario(resultados)
        self.entry_codigo.delete(0, ctk.END)

    def limpiar_busqueda(self):
        self.entry_buscar.delete(0, ctk.END)
        self.entry_codigo.delete(0, ctk.END)
        self.combo_categoria.set("Todas")
        self.mostrar_inventario()

    # ============================================================
    # MOSTRAR INVENTARIO (con soporte para filtrado)
    # ============================================================
    def mostrar_inventario(self, lista_filtrada=None):
        for w in self.frame.winfo_children():
            w.destroy()

        if lista_filtrada is not None:
            inventario = lista_filtrada
        else:
            inventario = obtener_inventario()

        # Filtro por buscador (nombre)
        texto = self.entry_buscar.get().lower()
        if texto:
            inventario = [p for p in inventario if texto in p["nombre"].lower()]

        # Filtro por categoría
        cat = self.combo_categoria.get()
        if cat != "Todas":
            inventario = [p for p in inventario if p["categoria"] == cat]

        for p in inventario:
            fila = ctk.CTkFrame(self.frame, fg_color="#1A2A4A", corner_radius=8)
            fila.pack(fill="x", pady=5, padx=5)

            # Imagen
            ruta_img = f"imagenes/{p['nombre']}.png"
            if os.path.exists(ruta_img):
                img = ctk.CTkImage(Image.open(ruta_img), size=(50, 50))
            else:
                img = ctk.CTkImage(Image.new("RGB", (50, 50), "#2A3A5A"), size=(50, 50))

            lbl_img = ctk.CTkLabel(fila, image=img, text="")
            lbl_img.pack(side="left", padx=10)

            # Alerta stock bajo
            alerta = ""
            color_stock = "white"
            if p["stock"] < 5:
                alerta = " ⚠ STOCK BAJO"
                color_stock = "#FF5555"

            texto_label = f"{p['nombre']} | {p['categoria']} | {p['stock']} {p['unidad_medida']} | ${p['precio']}{alerta}"
            ctk.CTkLabel(
                fila,
                text=texto_label,
                font=("Arial", 14),
                text_color=color_stock
            ).pack(side="left", padx=10, expand=True, fill="x")

            btn_editar = ctk.CTkButton(
                fila,
                text="Editar",
                fg_color="#1565C0",
                hover_color="#0D47A1",
                width=80,
                command=lambda prod=p: self.ventana_editar(prod)
            )
            btn_editar.pack(side="right", padx=5)

            btn_eliminar = ctk.CTkButton(
                fila,
                text="Eliminar",
                fg_color="#C62828",
                hover_color="#8E0000",
                width=80,
                command=lambda prod=p: self.eliminar_producto(prod)
            )
            btn_eliminar.pack(side="right", padx=5)

    # ============================================================
    # ELIMINAR PRODUCTO
    # ============================================================
    def eliminar_producto(self, producto):
        if messagebox.askyesno("Confirmar", f"¿Eliminar {producto['nombre']}?"):
            eliminar_producto(producto["id"])
            self.mostrar_inventario()

    # ============================================================
    # VENTANA PARA AGREGAR PRODUCTO (CON SWITCH PACA/UNIDAD)
    # ============================================================
    def ventana_agregar(self):
        ventana = ctk.CTkToplevel(self)
        ventana.title("Agregar Producto")
        ventana.geometry("480x650")
        ventana.configure(fg_color="#0A0F1F")
        ventana.grab_set()
        ventana.resizable(False, False)

        scroll_frame = ctk.CTkScrollableFrame(ventana, fg_color="#112240", corner_radius=10)
        scroll_frame.pack(fill="both", expand=True, padx=15, pady=15)

        entradas = {}

        # Nombre
        ctk.CTkLabel(scroll_frame, text="Nombre", font=("Arial", 14), text_color="white").pack(pady=(10, 0))
        entrada_nombre = ctk.CTkEntry(scroll_frame, fg_color="#0A0F1F", border_color="#3B82F6")
        entrada_nombre.pack(pady=5, padx=10, fill="x")
        entradas["nombre"] = entrada_nombre

        # Precio
        ctk.CTkLabel(scroll_frame, text="Precio (USD)", font=("Arial", 14), text_color="white").pack(pady=(10, 0))
        entrada_precio = ctk.CTkEntry(scroll_frame, fg_color="#0A0F1F", border_color="#3B82F6")
        entrada_precio.pack(pady=5, padx=10, fill="x")
        entradas["precio"] = entrada_precio

        # Categoría
        ctk.CTkLabel(scroll_frame, text="Categoría", font=("Arial", 14), text_color="white").pack(pady=(10, 0))
        entrada_categoria = ctk.CTkEntry(scroll_frame, fg_color="#0A0F1F", border_color="#3B82F6")
        entrada_categoria.pack(pady=5, padx=10, fill="x")
        entradas["categoria"] = entrada_categoria

        # Unidad de medida
        ctk.CTkLabel(scroll_frame, text="Unidad (kg, unidad, litro)", font=("Arial", 14), text_color="white").pack(pady=(10, 0))
        entrada_unidad = ctk.CTkEntry(scroll_frame, fg_color="#0A0F1F", border_color="#3B82F6")
        entrada_unidad.pack(pady=5, padx=10, fill="x")
        entradas["unidad"] = entrada_unidad

        # Código de barras
        ctk.CTkLabel(scroll_frame, text="Código de Barra (opcional)", font=("Arial", 14), text_color="white").pack(pady=(10, 0))
        entrada_codigo = ctk.CTkEntry(scroll_frame, fg_color="#0A0F1F", border_color="#3B82F6")
        entrada_codigo.pack(pady=5, padx=10, fill="x")
        entradas["codigo"] = entrada_codigo

        # ============================================================
        # SWITCH PARA SELECCIONAR MODO: UNIDAD (stock normal) o PACA
        # ============================================================
        modo_frame = ctk.CTkFrame(scroll_frame, fg_color="#1A2A4A", corner_radius=8)
        modo_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(modo_frame, text="Tipo de ingreso:", font=("Arial", 14), text_color="white").pack(side="left", padx=10)
        self.modo_paca = ctk.BooleanVar(value=False)
        switch_modo = ctk.CTkSwitch(
            modo_frame,
            text="Paca",
            variable=self.modo_paca,
            command=lambda: self.toggle_modo_paca(scroll_frame, entradas),
            font=("Arial", 12),
            text_color="#FBBF24",
            progress_color="#3B82F6"
        )
        switch_modo.pack(side="right", padx=10)
        # Por defecto modo Unidad: mostrar stock normal
        self.toggle_modo_paca(scroll_frame, entradas, inicial=True)

        # Campo para imagen
        self.ruta_imagen = None

        def seleccionar_imagen():
            ruta = filedialog.askopenfilename(filetypes=[("Imágenes", "*.png *.jpg *.jpeg")])
            if ruta:
                self.ruta_imagen = ruta
                label_img.configure(text="Imagen seleccionada ✔", text_color="#10B981")

        ctk.CTkButton(
            scroll_frame,
            text="Seleccionar Imagen (Opcional)",
            fg_color="#455A64",
            hover_color="#263238",
            command=seleccionar_imagen,
            corner_radius=8
        ).pack(pady=10)

        label_img = ctk.CTkLabel(scroll_frame, text="Sin imagen", text_color="#AAAAAA")
        label_img.pack()

        # Botón guardar
        def guardar():
            nombre = entradas["nombre"].get().strip()
            if not nombre:
                messagebox.showerror("Error", "El nombre es obligatorio")
                return
            try:
                precio = float(entradas["precio"].get())
            except:
                messagebox.showerror("Error", "Precio inválido")
                return
            categoria = entradas["categoria"].get().strip()
            unidad = entradas["unidad"].get().strip()
            codigo = entradas["codigo"].get().strip()

            if self.modo_paca.get():
                # Modo paca: calcular stock total
                try:
                    pacas = int(self.entry_pacas.get())
                    unidades_paca = int(self.entry_unidades_paca.get())
                    stock = pacas * unidades_paca
                except:
                    messagebox.showerror("Error", "Cantidad de pacas o unidades por paca inválidas")
                    return
            else:
                # Modo unidad: stock normal
                try:
                    stock = float(self.entry_stock_normal.get())
                except:
                    messagebox.showerror("Error", "Stock inválido")
                    return

            insertar_producto(nombre, precio, stock, categoria, unidad, codigo)

            if self.ruta_imagen:
                if not os.path.exists("imagenes"):
                    os.makedirs("imagenes")
                shutil.copy(self.ruta_imagen, f"imagenes/{nombre}.png")

            ventana.destroy()
            self.mostrar_inventario()

        btn_guardar = ctk.CTkButton(
            scroll_frame,
            text="GUARDAR PRODUCTO",
            fg_color="#2E7D32",
            hover_color="#1B5E20",
            font=("Arial", 14, "bold"),
            corner_radius=8,
            command=guardar
        )
        btn_guardar.pack(pady=20)

    def toggle_modo_paca(self, scroll_frame, entradas, inicial=False):
        """Muestra u oculta los campos de pacas según el estado del switch"""
        if inicial:
            # Crear campos la primera vez
            self.entry_stock_normal = ctk.CTkEntry(scroll_frame, fg_color="#0A0F1F", border_color="#3B82F6")
            self.entry_pacas = ctk.CTkEntry(scroll_frame, fg_color="#0A0F1F", border_color="#3B82F6")
            self.entry_unidades_paca = ctk.CTkEntry(scroll_frame, fg_color="#0A0F1F", border_color="#3B82F6")
            # Etiquetas
            self.label_stock_normal = ctk.CTkLabel(scroll_frame, text="Stock (unidades)", font=("Arial", 14), text_color="white")
            self.label_pacas = ctk.CTkLabel(scroll_frame, text="Cantidad de pacas", font=("Arial", 14), text_color="white")
            self.label_unidades_paca = ctk.CTkLabel(scroll_frame, text="Unidades por paca", font=("Arial", 14), text_color="white")

        if self.modo_paca.get():
            # Modo Paca: ocultar stock normal, mostrar campos de pacas
            self.label_stock_normal.pack_forget()
            self.entry_stock_normal.pack_forget()
            self.label_pacas.pack(pady=(10,0))
            self.entry_pacas.pack(pady=5, padx=10, fill="x")
            self.label_unidades_paca.pack(pady=(10,0))
            self.entry_unidades_paca.pack(pady=5, padx=10, fill="x")
        else:
            # Modo Unidad: ocultar pacas, mostrar stock normal
            self.label_pacas.pack_forget()
            self.entry_pacas.pack_forget()
            self.label_unidades_paca.pack_forget()
            self.entry_unidades_paca.pack_forget()
            self.label_stock_normal.pack(pady=(10,0))
            self.entry_stock_normal.pack(pady=5, padx=10, fill="x")

    # ============================================================
    # VENTANA PARA EDITAR PRODUCTO (mantiene estilo)
    # ============================================================
    def ventana_editar(self, producto):
        ventana = ctk.CTkToplevel(self)
        ventana.title("Editar Producto")
        ventana.geometry("450x600")
        ventana.configure(fg_color="#0A0F1F")
        ventana.grab_set()
        ventana.resizable(False, False)

        scroll_frame = ctk.CTkScrollableFrame(ventana, fg_color="#112240", corner_radius=10)
        scroll_frame.pack(fill="both", expand=True, padx=15, pady=15)

        entradas = {}

        campos = [
            ("Nombre", "nombre", producto["nombre"]),
            ("Precio", "precio", producto["precio"]),
            ("Stock", "stock", producto["stock"]),
            ("Categoría", "categoria", producto["categoria"]),
            ("Unidad", "unidad", producto["unidad_medida"]),
            ("Código de Barra", "codigo", producto["codigo_barra"])
        ]

        for texto, key, valor in campos:
            ctk.CTkLabel(scroll_frame, text=texto, font=("Arial", 14), text_color="white").pack(pady=(10, 0))
            entrada = ctk.CTkEntry(
                scroll_frame,
                fg_color="#0A0F1F",
                border_color="#3B82F6",
                text_color="white"
            )
            entrada.insert(0, str(valor))
            entrada.pack(pady=5, padx=10, fill="x")
            entradas[key] = entrada

        def guardar_cambios():
            actualizar_producto(
                producto["id"],
                entradas["nombre"].get(),
                float(entradas["precio"].get()),
                float(entradas["stock"].get()),
                entradas["categoria"].get(),
                entradas["unidad"].get(),
                entradas["codigo"].get()
            )
            ventana.destroy()
            self.mostrar_inventario()

        ctk.CTkButton(
            scroll_frame,
            text="GUARDAR CAMBIOS",
            fg_color="#1565C0",
            hover_color="#0D47A1",
            font=("Arial", 14, "bold"),
            corner_radius=8,
            command=guardar_cambios
        ).pack(pady=20)