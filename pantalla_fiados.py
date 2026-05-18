import customtkinter as ctk
from tkinter import messagebox

from database import obtener_morosos, actualizar_fiado, eliminar_fiado


class PantallaFiados(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="#0A0F1F")  # Fondo azul oscuro

        # Título
        ctk.CTkLabel(
            self,
            text="FIADOS / MOROSOS",
            font=("Arial", 26, "bold"),
            text_color="white"
        ).pack(pady=20)

        # Frame contenedor principal (scrollable)
        self.frame_lista = ctk.CTkScrollableFrame(self, fg_color="#112240", corner_radius=12)
        self.frame_lista.pack(fill="both", expand=True, padx=20, pady=10)

        # Botón actualizar (azul)
        ctk.CTkButton(
            self,
            text="🔄 Actualizar",
            fg_color="#3B82F6",
            hover_color="#2563EB",
            font=("Arial", 14, "bold"),
            corner_radius=8,
            command=self.cargar_morosos
        ).pack(pady=10)

        self.cargar_morosos()

    # ============================================================
    # CARGAR MOROSOS DESDE SQLITE
    # ============================================================
    def cargar_morosos(self):
        for w in self.frame_lista.winfo_children():
            w.destroy()

        morosos = obtener_morosos()

        if not morosos:
            ctk.CTkLabel(
                self.frame_lista,
                text="✅ No hay fiados registrados.",
                font=("Arial", 16),
                text_color="#10B981"
            ).pack(pady=20)
            return

        for m in morosos:
            self.crear_fila_moroso(m)

    # ============================================================
    # CREAR FILA DE MOROSO
    # ============================================================
    def crear_fila_moroso(self, moroso):
        fila = ctk.CTkFrame(self.frame_lista, fg_color="#1A2A4A", corner_radius=8)
        fila.pack(fill="x", pady=5, padx=5)

        texto = (
            f"{moroso['nombre']} | {moroso['telefono']} | "
            f"Deuda: ${moroso['total']:.2f} | Fecha: {moroso['fecha']}"
        )

        ctk.CTkLabel(
            fila,
            text=texto,
            font=("Arial", 14),
            text_color="white"
        ).pack(side="left", padx=10)

        # Botón ABONAR / PAGAR (verde)
        ctk.CTkButton(
            fila,
            text="💰 ABONAR / PAGAR",
            width=130,
            fg_color="#2E7D32",
            hover_color="#1B5E20",
            font=("Arial", 12, "bold"),
            corner_radius=6,
            command=lambda m=moroso: self.ventana_abono(m)
        ).pack(side="right", padx=5)

        # Botón ELIMINAR (rojo)
        ctk.CTkButton(
            fila,
            text="❌ ELIMINAR",
            width=90,
            fg_color="#C62828",
            hover_color="#8E0000",
            font=("Arial", 12, "bold"),
            corner_radius=6,
            command=lambda m=moroso: self.eliminar_moroso_confirmar(m)
        ).pack(side="right", padx=5)

    # ============================================================
    # VENTANA DE ABONO / PAGO (con estilo azul)
    # ============================================================
    def ventana_abono(self, moroso):
        ventana = ctk.CTkToplevel(self)
        ventana.title("Abonar / Pagar Fiado")
        ventana.geometry("360x300")
        ventana.configure(fg_color="#0A0F1F")
        ventana.grab_set()
        ventana.resizable(False, False)

        ctk.CTkLabel(
            ventana,
            text=f"Cliente: {moroso['nombre']}",
            font=("Arial", 16, "bold"),
            text_color="white"
        ).pack(pady=15)

        ctk.CTkLabel(
            ventana,
            text=f"Deuda actual: ${moroso['total']:.2f}",
            font=("Arial", 14),
            text_color="#FBBF24"
        ).pack(pady=5)

        ctk.CTkLabel(
            ventana,
            text="Monto a abonar:",
            font=("Arial", 14),
            text_color="white"
        ).pack(pady=10)

        entry_monto = ctk.CTkEntry(
            ventana,
            width=180,
            placeholder_text="Ej: 5.00",
            fg_color="#0A0F1F",
            border_color="#3B82F6"
        )
        entry_monto.pack(pady=5)

        def abonar():
            try:
                monto = float(entry_monto.get())
            except:
                messagebox.showerror("Error", "Monto inválido")
                return

            if monto <= 0:
                messagebox.showwarning("Advertencia", "Ingrese un monto mayor a cero")
                return

            nueva_deuda = moroso["total"] - monto

            if nueva_deuda <= 0:
                nueva_deuda = 0.0
                actualizar_fiado(moroso["id"], nueva_deuda)
                eliminar_fiado(moroso["id"])
                messagebox.showinfo("Fiado pagado", "Deuda liquidada completamente")
            else:
                actualizar_fiado(moroso["id"], nueva_deuda)
                messagebox.showinfo("Abono registrado", f"Nuevo saldo: ${nueva_deuda:.2f}")

            ventana.destroy()
            self.cargar_morosos()

        ctk.CTkButton(
            ventana,
            text="✅ Confirmar",
            fg_color="#10B981",
            hover_color="#059669",
            font=("Arial", 14, "bold"),
            width=120,
            command=abonar
        ).pack(pady=20)

    # ============================================================
    # ELIMINAR MOROSO CON CONFIRMACIÓN
    # ============================================================
    def eliminar_moroso_confirmar(self, moroso):
        ventana = ctk.CTkToplevel(self)
        ventana.title("Confirmar eliminación")
        ventana.geometry("340x180")
        ventana.configure(fg_color="#0A0F1F")
        ventana.grab_set()
        ventana.resizable(False, False)

        ctk.CTkLabel(
            ventana,
            text=f"¿Eliminar a {moroso['nombre']}?",
            font=("Arial", 16),
            text_color="white"
        ).pack(pady=20)

        def confirmar():
            eliminar_fiado(moroso["id"])
            ventana.destroy()
            self.cargar_morosos()
            messagebox.showinfo("Eliminado", "Registro eliminado")

        ctk.CTkButton(
            ventana,
            text="✅ Sí, eliminar",
            fg_color="#C62828",
            hover_color="#8E0000",
            font=("Arial", 13, "bold"),
            command=confirmar
        ).pack(pady=5)

        ctk.CTkButton(
            ventana,
            text="❌ Cancelar",
            fg_color="#3B82F6",
            hover_color="#2563EB",
            font=("Arial", 13, "bold"),
            command=ventana.destroy
        ).pack(pady=5)