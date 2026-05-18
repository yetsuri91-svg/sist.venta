import customtkinter as ctk
import json
import os
from datetime import datetime
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt


class PantallaInicio(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="#0F0F0F")

        ctk.CTkLabel(
            self,
            text="📈 PANEL PRINCIPAL — RESUMEN GENERAL",
            font=("Arial", 28, "bold"),
            text_color="white"
        ).pack(pady=20)

        self.frame_cards = ctk.CTkFrame(self, fg_color="#0F0F0F")
        self.frame_cards.pack(fill="x", padx=20)

        self.frame_grafica = ctk.CTkFrame(self, fg_color="#1A1A1A")
        self.frame_grafica.pack(fill="both", expand=True, padx=20, pady=20)

        self.cargar_datos()
        self.crear_cards()
        self.crear_grafica_progreso()

    # ============================
    # CARGAR DATOS
    # ============================
    def cargar_datos(self):
        hoy = datetime.now().strftime("%d/%m/%Y")
        mes_actual = datetime.now().strftime("%m/%Y")

        # VENTAS
        if os.path.exists("data/ventas.json"):
            with open("data/ventas.json", "r") as f:
                ventas = json.load(f)
        else:
            ventas = []

        self.ventas_dia = [v for v in ventas if v["fecha"] == hoy]
        self.ventas_mes = [v for v in ventas if mes_actual in v["fecha"]]

        self.total_dia = sum(v["total"] for v in self.ventas_dia)
        self.total_mes = sum(v["total"] for v in self.ventas_mes)

        # Ticket promedio
        self.ticket_promedio = (
            self.total_dia / len(self.ventas_dia) if self.ventas_dia else 0
        )

        # Producto más vendido
        conteo = {}
        for v in ventas:
            for p in v["productos"]:
                conteo[p["nombre"]] = conteo.get(p["nombre"], 0) + p["cantidad"]

        self.producto_top = max(conteo, key=conteo.get) if conteo else "N/A"

        # Categoría más vendida
        categorias = {}
        for v in ventas:
            for p in v["productos"]:
                cat = p.get("categoria", "Otros")
                categorias[cat] = categorias.get(cat, 0) + p["cantidad"]

        self.categoria_top = max(categorias, key=categorias.get) if categorias else "N/A"

        # Fiado
        if os.path.exists("data/morosos.json"):
            with open("data/morosos.json", "r") as f:
                morosos = json.load(f)
        else:
            morosos = []

        self.total_fiado = sum(m["total"] for m in morosos)

        # Clientes del día
        self.clientes_dia = len(self.ventas_dia)

    # ============================
    # TARJETAS (CARDS)
    # ============================
    def crear_cards(self):
        def card(titulo, valor, color):
            frame = ctk.CTkFrame(self.frame_cards, fg_color="#1A1A1A", corner_radius=10)
            frame.pack(side="left", expand=True, fill="both", padx=10, pady=10)

            ctk.CTkLabel(
                frame, text=titulo, font=("Arial", 16, "bold"), text_color="white"
            ).pack(pady=5)

            ctk.CTkLabel(
                frame, text=valor, font=("Arial", 24, "bold"), text_color=color
            ).pack(pady=5)

        card("Ventas del Día", f"${self.total_dia:.2f}", "#00E5FF")
        card("Ventas del Mes", f"${self.total_mes:.2f}", "#00E676")
        card("Ticket Promedio", f"${self.ticket_promedio:.2f}", "#FFD54F")
        card("Producto Top", self.producto_top, "#FF7043")
        card("Categoría Top", self.categoria_top, "#AB47BC")
        card("Fiado Pendiente", f"${self.total_fiado:.2f}", "#EF5350")
        card("Clientes Hoy", str(self.clientes_dia), "#29B6F6")

    # ============================
    # GRÁFICA DE PROGRESO MENSUAL
    # ============================
    def crear_grafica_progreso(self):
        for w in self.frame_grafica.winfo_children():
            w.destroy()

        meta_mensual = 500  # Puedes cambiarlo
        progreso = self.total_mes

        fig, ax = plt.subplots(figsize=(8, 3))
        fig.patch.set_facecolor("#1A1A1A")
        ax.set_facecolor("#1A1A1A")

        ax.barh(["Meta Mensual"], [meta_mensual], color="#424242")
        ax.barh(["Meta Mensual"], [progreso], color="#1E88E5")

        ax.set_title("Progreso de Ventas del Mes", color="white")
        ax.tick_params(colors="white")

        canvas = FigureCanvasTkAgg(fig, master=self.frame_grafica)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
