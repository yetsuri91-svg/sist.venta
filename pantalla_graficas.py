import customtkinter as ctk
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from database import (
    obtener_ventas_dia,
    obtener_ventas_mes,
    obtener_morosos,
    obtener_top_productos,
    obtener_ventas_por_hora
)


class PantallaGraficas(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="#0A0F1F")  # Mismo fondo azul oscuro

        # Título
        ctk.CTkLabel(
            self,
            text="Dashboard de Ventas",
            font=("Arial", 26, "bold"),
            text_color="white"
        ).grid(row=0, column=0, columnspan=2, pady=(15, 10), sticky="w", padx=20)

        # Filtros
        self.frame_filtros = ctk.CTkFrame(self, fg_color="#112240", corner_radius=12)
        self.frame_filtros.grid(row=1, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 10))
        self.frame_filtros.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(
            self.frame_filtros,
            text="Período:",
            font=("Arial", 14),
            text_color="white"
        ).grid(row=0, column=0, padx=10, pady=10, sticky="w")

        self.periodo_var = ctk.StringVar(value="Hoy")
        self.combo_periodo = ctk.CTkOptionMenu(
            self.frame_filtros,
            values=["Hoy", "Este mes"],
            variable=self.periodo_var,
            command=self.on_periodo_cambiado,
            fg_color="#0A0F1F",
            button_color="#3B82F6",
            dropdown_fg_color="#112240",
            dropdown_hover_color="#1A2A4A"
        )
        self.combo_periodo.grid(row=0, column=1, padx=10, pady=10, sticky="w")

        self.btn_actualizar = ctk.CTkButton(
            self.frame_filtros,
            text="Actualizar",
            fg_color="#2D2D2D",
            hover_color="#3D3D3D",
            command=self.actualizar_dashboard
        )
        self.btn_actualizar.grid(row=0, column=2, padx=10, pady=10, sticky="e")

        # Frames de gráficas
        self.frame_metricas = ctk.CTkFrame(self, fg_color="#0A0F1F")
        self.frame_metricas.grid(row=2, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 10))
        self.frame_metricas.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.frame_barras = ctk.CTkFrame(self, fg_color="#0A0F1F")
        self.frame_barras.grid(row=3, column=0, sticky="nsew", padx=(20, 10), pady=10)

        self.frame_dona = ctk.CTkFrame(self, fg_color="#0A0F1F")
        self.frame_dona.grid(row=3, column=1, sticky="nsew", padx=(10, 20), pady=10)

        self.frame_gauss = ctk.CTkFrame(self, fg_color="#0A0F1F")
        self.frame_gauss.grid(row=4, column=0, columnspan=2, sticky="nsew", padx=20, pady=(0, 20))

        self.grid_rowconfigure(3, weight=1)
        self.grid_rowconfigure(4, weight=1)
        self.grid_columnconfigure((0, 1), weight=1)

        # Variables para temporizador
        self.timer_id = None

        # Cargar datos iniciales
        self.actualizar_dashboard()

    # =========================================================================
    # MÉTODOS DE ACTUALIZACIÓN AUTOMÁTICA
    # =========================================================================

    def on_periodo_cambiado(self, _=None):
        """Al cambiar el período, reiniciamos el temporizador y actualizamos."""
        self.detener_actualizacion_automatica()
        self.actualizar_dashboard()
        self.iniciar_actualizacion_automatica()

    def iniciar_actualizacion_automatica(self):
        """Inicia el ciclo de actualización periódica según el período."""
        # Si ya hay un timer, lo cancelamos antes
        self.detener_actualizacion_automatica()
        # Definir intervalo: 30s para Hoy, 5min para Este mes
        if self.periodo_var.get() == "Hoy":
            intervalo_ms = 30000   # 30 segundos
        else:
            intervalo_ms = 300000  # 5 minutos
        self.timer_id = self.after(intervalo_ms, self._refresh_callback)

    def detener_actualizacion_automatica(self):
        if self.timer_id:
            self.after_cancel(self.timer_id)
            self.timer_id = None

    def _refresh_callback(self):
        """Callback que refresca y programa la siguiente actualización."""
        # Solo refrescar si la pantalla sigue existiendo y visible
        if self.winfo_exists():
            self.actualizar_dashboard()
            # Volver a programar
            self.iniciar_actualizacion_automatica()

    # =========================================================================
    # CARGA DE DATOS Y ACTUALIZACIÓN DE GRÁFICAS
    # =========================================================================

    def actualizar_dashboard(self):
        """Carga datos y redibuja todas las gráficas."""
        self.cargar_datos()
        self.mostrar_metricas()
        self.generar_grafica_metodos()
        self.generar_grafica_dona()
        self.generar_grafica_gauss()

    def cargar_datos(self):
        hoy = datetime.now()
        periodo = self.periodo_var.get()

        if periodo == "Hoy":
            fecha_str = hoy.strftime("%d/%m/%Y")
            self.fecha_inicio = fecha_str
            self.fecha_fin = fecha_str
            ventas = obtener_ventas_dia(fecha_str)
        else:
            mes = hoy.month
            anio = hoy.year
            self.fecha_inicio = f"01/{mes:02d}/{anio}"
            self.fecha_fin = f"31/{mes:02d}/{anio}"
            ventas = obtener_ventas_mes(mes, anio)

        self.ventas = ventas

        # Mapeo de métodos de pago (normalizados como aparecen en pantalla_ventas)
        mapeo = {
            "efectivo": "Efectivo BS",
            "divisa": "Divisa",
            "punto": "Punto",
            "pago_movil": "Pago Móvil",
            "biopago": "Biopago",
            "otros": "Otros"
        }
        # Diccionario con todos los métodos que queremos mostrar
        metodos_base = ["Efectivo BS", "Divisa", "Punto", "Pago Móvil", "Biopago", "Otros"]
        self.totales_por_metodo = {m: 0 for m in metodos_base}

        for v in ventas:
            metodo_raw = v.get("metodo_pago", "Otros")
            # Buscar en mapeo o dejar como está
            metodo_std = mapeo.get(metodo_raw.lower(), metodo_raw)
            if metodo_std in self.totales_por_metodo:
                self.totales_por_metodo[metodo_std] += v["total"]
            else:
                # Si no está en la lista, lo agregamos como "Otros"
                self.totales_por_metodo["Otros"] += v["total"]

        # Fiado del período
        morosos = obtener_morosos()
        self.total_faltante = 0
        for m in morosos:
            try:
                f = datetime.strptime(m["fecha"], "%d/%m/%Y")
                fi = datetime.strptime(self.fecha_inicio, "%d/%m/%Y")
                ff = datetime.strptime(self.fecha_fin, "%d/%m/%Y")
                if fi <= f <= ff:
                    self.total_faltante += m["total"]
            except:
                continue
        if self.total_faltante > 0:
            self.totales_por_metodo["Fiado"] = self.total_faltante

        # Métricas generales
        self.total_vendido = sum(v["total"] for v in ventas) if ventas else 0
        self.cantidad_ventas = len(ventas)
        self.ticket_promedio = self.total_vendido / self.cantidad_ventas if self.cantidad_ventas > 0 else 0

        self.top_productos = obtener_top_productos(self.fecha_inicio, self.fecha_fin)
        self.ventas_por_hora = obtener_ventas_por_hora(self.fecha_inicio, self.fecha_fin)

    def mostrar_metricas(self):
        for w in self.frame_metricas.winfo_children():
            w.destroy()

        def tarjeta(col, titulo, valor, color):
            card = ctk.CTkFrame(self.frame_metricas, fg_color="#112240", corner_radius=14)
            card.grid(row=0, column=col, padx=8, pady=8, sticky="nsew")

            ctk.CTkLabel(card, text=titulo, font=("Arial", 12), text_color="#B0B0B0").pack(
                pady=(8, 0), anchor="w", padx=10
            )
            ctk.CTkLabel(card, text=valor, font=("Arial", 18, "bold"), text_color=color).pack(
                pady=(4, 10), anchor="w", padx=10
            )

        tarjeta(0, "Total vendido", f"${self.total_vendido:.2f}", "#3B82F6")
        tarjeta(1, "Ventas realizadas", f"{self.cantidad_ventas}", "#06B6D4")
        tarjeta(2, "Ticket promedio", f"${self.ticket_promedio:.2f}", "#8B5CF6")
        tarjeta(3, "Fiado (período)", f"${self.total_faltante:.2f}", "#10B981")

    def generar_grafica_metodos(self):
        for w in self.frame_barras.winfo_children():
            w.destroy()

        if not self.totales_por_metodo:
            return

        card = ctk.CTkFrame(self.frame_barras, fg_color="#112240", corner_radius=14)
        card.pack(fill="both", expand=True)

        metodos = list(self.totales_por_metodo.keys())
        valores = [self.totales_por_metodo[m] for m in metodos]

        fig, ax = plt.subplots(figsize=(6, 3))
        fig.patch.set_facecolor("#112240")
        ax.set_facecolor("#112240")

        x = range(len(metodos))
        ax.bar(x, valores, color="#3B82F6", width=0.4, edgecolor="none")

        ax.set_xticks(x)
        ax.set_xticklabels(metodos, color="white", rotation=15, ha="right", fontsize=9)

        ax.set_title("Métodos de pago", color="white", fontsize=13)
        ax.tick_params(axis="y", colors="white")

        for spine in ax.spines.values():
            spine.set_color("#444444")

        plt.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=card)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

    def generar_grafica_dona(self):
        for w in self.frame_dona.winfo_children():
            w.destroy()

        if not self.top_productos:
            return

        card = ctk.CTkFrame(self.frame_dona, fg_color="#112240", corner_radius=14)
        card.pack(fill="both", expand=True)

        nombres = [p[0] for p in self.top_productos[:5]]
        valores = [p[1] for p in self.top_productos[:5]]

        fig, ax = plt.subplots(figsize=(5, 3))
        fig.patch.set_facecolor("#112240")
        ax.set_facecolor("#112240")

        colores = ["#3B82F6", "#06B6D4", "#8B5CF6", "#10B981", "#FDE68A"]

        wedges, _ = ax.pie(
            valores,
            colors=colores,
            startangle=140,
            wedgeprops=dict(width=0.45, edgecolor="#00000000")
        )

        ax.set_title("Top productos vendidos", color="white", fontsize=13)

        ax.legend(
            wedges,
            nombres,
            loc="center left",
            bbox_to_anchor=(1.05, 0.5),
            fontsize=9,
            labelcolor="white",
            frameon=False
        )

        plt.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=card)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

    def generar_grafica_gauss(self):
        for w in self.frame_gauss.winfo_children():
            w.destroy()

        if not self.ventas_por_hora:
            return

        card = ctk.CTkFrame(self.frame_gauss, fg_color="#112240", corner_radius=14)
        card.pack(fill="both", expand=True)

        horas = sorted([int(h) for h in self.ventas_por_hora.keys()])
        valores = [float(self.ventas_por_hora[h]) for h in horas]

        fig, ax = plt.subplots(figsize=(8, 3))
        fig.patch.set_facecolor("#112240")
        ax.set_facecolor("#112240")

        color_gauss = "#06B6D4"

        ax.plot(horas, valores, color=color_gauss, linewidth=3, marker='o')
        ax.fill_between(horas, valores, color=color_gauss, alpha=0.15)

        ax.set_title("Flujo de ventas (Gauss)", color="white", fontsize=13)
        ax.set_xlabel("Hora", color="white")
        ax.set_ylabel("Monto USD", color="white")

        ax.tick_params(axis="x", colors="white")
        ax.tick_params(axis="y", colors="white")

        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#444444")
        ax.spines["bottom"].set_color("#444444")

        plt.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=card)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

    # =========================================================================
    # LIMPIEZA
    # =========================================================================

    def destroy(self):
        self.detener_actualizacion_automatica()
        super().destroy()