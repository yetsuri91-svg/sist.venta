import customtkinter as ctk
from PIL import Image
import os
import json
from tkinter import messagebox

from pantalla_graficas import PantallaGraficas
from pantalla_fiados import PantallaFiados
from pantalla_cierre import PantallaCierre
from configuracion_negocio import ConfiguracionNegocio
from pantalla_inventario import PantallaInventario
from pantalla_ventas import PantallaVentas
from pantalla_admin_bd import PantallaAdminBD
from database import obtener_password_admin   # <--- NUEVO IMPORT


class PanelLateral(ctk.CTkFrame):
    def __init__(self, master, cambiar_contenido_callback):
        super().__init__(master, fg_color="#0A0F1F", width=280, corner_radius=0)
        self.cambiar_contenido_callback = cambiar_contenido_callback
        self.pack_propagate(False)
        self.configure(width=280)
        self.construir_ui()

    def construir_ui(self):
        for widget in self.winfo_children():
            widget.destroy()

        self.config = self.cargar_configuracion()

        # ========== FRAME SUPERIOR (LOGO + DATOS) ==========
        top_frame = ctk.CTkFrame(self, fg_color="#112240", corner_radius=12)
        top_frame.pack(pady=(15, 10), padx=10, fill="x")

        ruta_logo = self.config.get("ruta_logo", "")
        if os.path.exists(ruta_logo):
            try:
                logo_img = ctk.CTkImage(Image.open(ruta_logo), size=(80, 80))
                ctk.CTkLabel(top_frame, image=logo_img, text="").pack(pady=(10, 5))
            except:
                ctk.CTkLabel(top_frame, text="🏪", font=("Arial", 40, "bold"), text_color="#3B82F6").pack(pady=(10, 5))
        else:
            ctk.CTkLabel(top_frame, text="🏪", font=("Arial", 40, "bold"), text_color="#3B82F6").pack(pady=(10, 5))

        nombre_texto = self.config.get("nombre_negocio", "MI NEGOCIO")
        ctk.CTkLabel(top_frame, text=nombre_texto, font=("Arial", 16, "bold"), text_color="white").pack(pady=(0, 5))
        rif_texto = f"RIF: {self.config.get('rif', 'J-12345678-0')}"
        ctk.CTkLabel(top_frame, text=rif_texto, font=("Arial", 11), text_color="#AAAAAA").pack()
        telefono_texto = f"Tel: {self.config.get('telefono', '000-0000000')}"
        ctk.CTkLabel(top_frame, text=telefono_texto, font=("Arial", 11), text_color="#AAAAAA").pack(pady=(0, 10))

        # ========== MENÚ PRINCIPAL ==========
        ctk.CTkLabel(self, text="MENÚ PRINCIPAL", font=("Arial", 14, "bold"), text_color="#FBBF24").pack(pady=(10, 5), padx=10, anchor="w")

        botones = [
            ("📊 Dashboard de ventas", PantallaGraficas),
            ("📦 Inventario", PantallaInventario),
            ("🛒 Ventas", PantallaVentas),
            ("📋 Fiados / Morosos", PantallaFiados),
            ("💰 Cierre de caja", PantallaCierre),
            ("⚙️ Configuración negocio", ConfiguracionNegocio),
        ]

        for texto, pantalla in botones:
            ctk.CTkButton(
                self,
                text=texto,
                fg_color="#1A2A4A",
                hover_color="#3B82F6",
                anchor="w",
                font=("Arial", 13),
                corner_radius=8,
                command=lambda p=pantalla: self.cambiar_contenido_callback(p)
            ).pack(fill="x", padx=10, pady=5)

        # Botón Administrar BD (con contraseña dinámica)
        ctk.CTkButton(
            self,
            text="🗄️ Administrar BD",
            fg_color="#1A2A4A",
            hover_color="#3B82F6",
            anchor="w",
            font=("Arial", 13),
            corner_radius=8,
            command=self.abrir_admin_con_password
        ).pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(self, text="POS v2.0", font=("Arial", 10), text_color="#555555").pack(side="bottom", pady=10)

    # ------------------------------------------------------------
    def abrir_admin_con_password(self):
        password_window = ctk.CTkToplevel(self)
        password_window.title("Acceso restringido")
        password_window.geometry("350x200")
        password_window.configure(fg_color="#0A0F1F")
        password_window.grab_set()
        password_window.resizable(False, False)

        ctk.CTkLabel(password_window, text="🔒 Acceso solo para el dueño", font=("Arial", 16, "bold"), text_color="white").pack(pady=20)
        ctk.CTkLabel(password_window, text="Contraseña:", font=("Arial", 14), text_color="white").pack()
        entrada = ctk.CTkEntry(password_window, width=200, show="*", fg_color="#0A0F1F", border_color="#3B82F6")
        entrada.pack(pady=10)
        entrada.focus()

        def verificar():
            # Comparar con la contraseña almacenada en la BD
            if entrada.get() == obtener_password_admin():
                password_window.destroy()
                self.cambiar_contenido_callback(PantallaAdminBD)
            else:
                messagebox.showerror("Acceso denegado", "Contraseña incorrecta")

        ctk.CTkButton(password_window, text="Entrar", fg_color="#3B82F6", hover_color="#2563EB", command=verificar).pack(pady=10)
        password_window.bind("<Return>", lambda e: verificar())

    # ------------------------------------------------------------
    def cargar_configuracion(self):
        ruta_config = "config/config.json"
        config_default = {
            "nombre_negocio": "MI NEGOCIO",
            "rif": "J-12345678-0",
            "telefono": "0412-1234567",
            "direccion": "Av. Principal, Local 1",
            "ruta_logo": ""
        }
        if os.path.exists(ruta_config):
            try:
                with open(ruta_config, "r") as f:
                    config = json.load(f)
                    for k, v in config_default.items():
                        if k not in config:
                            config[k] = v
                    return config
            except:
                return config_default
        return config_default

    def refresh(self):
        self.construir_ui()