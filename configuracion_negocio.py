import customtkinter as ctk
from PIL import Image
from customtkinter import CTkImage
import json
import os
import shutil

RUTA_CONFIG = "config/config.json"
RUTA_LOGO = "config/logo.png"

class ConfiguracionNegocio(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="#0A0F1F")
        self.master = master  # guardamos referencia a la ventana principal

        self.config = self.cargar_config()

        ctk.CTkLabel(
            self,
            text="CONFIGURACIÓN DEL NEGOCIO",
            font=("Arial", 24, "bold"),
            text_color="white"
        ).pack(pady=20)

        # Frame principal con scroll (por si la ventana es pequeña)
        scroll_frame = ctk.CTkScrollableFrame(self, fg_color="#112240", corner_radius=12)
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Nombre
        ctk.CTkLabel(scroll_frame, text="Nombre del negocio:", font=("Arial", 14), text_color="white").pack(pady=(10,0))
        self.entry_nombre = ctk.CTkEntry(scroll_frame, width=300, fg_color="#0A0F1F", border_color="#3B82F6")
        self.entry_nombre.pack(pady=5)
        self.entry_nombre.insert(0, self.config.get("nombre_negocio", ""))

        # RIF
        ctk.CTkLabel(scroll_frame, text="RIF (opcional):", font=("Arial", 14), text_color="white").pack(pady=(10,0))
        self.entry_rif = ctk.CTkEntry(scroll_frame, width=300, fg_color="#0A0F1F", border_color="#3B82F6")
        self.entry_rif.pack(pady=5)
        self.entry_rif.insert(0, self.config.get("rif", ""))

        # Teléfono
        ctk.CTkLabel(scroll_frame, text="Teléfono (opcional):", font=("Arial", 14), text_color="white").pack(pady=(10,0))
        self.entry_telefono = ctk.CTkEntry(scroll_frame, width=300, fg_color="#0A0F1F", border_color="#3B82F6")
        self.entry_telefono.pack(pady=5)
        self.entry_telefono.insert(0, self.config.get("telefono", ""))

        # Logo
        ctk.CTkLabel(scroll_frame, text="Logo del negocio (opcional)", font=("Arial", 16, "bold"), text_color="white").pack(pady=10)
        self.label_preview = ctk.CTkLabel(scroll_frame, text="")
        self.label_preview.pack(pady=5)
        self.cargar_preview_logo()

        ctk.CTkButton(
            scroll_frame,
            text="Subir Logo",
            fg_color="#3B82F6",
            hover_color="#2563EB",
            corner_radius=8,
            command=self.subir_logo
        ).pack(pady=10)

        # Guardar
        ctk.CTkButton(
            scroll_frame,
            text="GUARDAR CONFIGURACIÓN",
            fg_color="#2E7D32",
            hover_color="#1B5E20",
            font=("Arial", 14, "bold"),
            corner_radius=8,
            command=self.guardar_config
        ).pack(pady=20)

    # --------------------------------------------------------------
    def cargar_config(self):
        if not os.path.exists("config"):
            os.makedirs("config")
        if not os.path.exists(RUTA_CONFIG):
            config_default = {
                "nombre_negocio": "BODEGA",
                "rif": "",
                "telefono": "",
                "ruta_logo": ""
            }
            with open(RUTA_CONFIG, "w") as f:
                json.dump(config_default, f, indent=4)
            return config_default
        with open(RUTA_CONFIG, "r") as f:
            return json.load(f)

    def cargar_preview_logo(self):
        ruta = self.config.get("ruta_logo", "")
        if ruta and os.path.exists(ruta):
            img = Image.open(ruta)
            self.preview_img = CTkImage(light_image=img, size=(120, 120))
            self.label_preview.configure(image=self.preview_img, text="")
        else:
            self.label_preview.configure(text="(Sin logo)", text_color="white")

    def subir_logo(self):
        ruta = ctk.filedialog.askopenfilename(filetypes=[("Imágenes", "*.png *.jpg *.jpeg")])
        if not ruta:
            return
        shutil.copy(ruta, RUTA_LOGO)
        self.config["ruta_logo"] = RUTA_LOGO
        self.cargar_preview_logo()

    def guardar_config(self):
        self.config["nombre_negocio"] = self.entry_nombre.get()
        self.config["rif"] = self.entry_rif.get()
        self.config["telefono"] = self.entry_telefono.get()
        with open(RUTA_CONFIG, "w") as f:
            json.dump(self.config, f, indent=4)
        # Notificar al panel lateral que debe actualizarse
        if hasattr(self.master, 'refresh_panel'):
            self.master.refresh_panel()
        from tkinter import messagebox
        messagebox.showinfo("Configuración", "Datos guardados correctamente")