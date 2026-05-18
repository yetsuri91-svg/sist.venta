import customtkinter as ctk
from tkinter import messagebox
from database import (
    obtener_tablas, contar_registros, vaciar_tabla, reiniciar_base_datos,
    obtener_password_admin, guardar_password_admin
)

class PantallaAdminBD(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="#0A0F1F")
        
        ctk.CTkLabel(
            self, text="ADMINISTRACIÓN DE BASE DE DATOS",
            font=("Arial", 24, "bold"), text_color="white"
        ).pack(pady=20)

        # Frame scrollable para las tablas
        self.frame_tablas = ctk.CTkScrollableFrame(self, fg_color="#112240", corner_radius=12)
        self.frame_tablas.pack(fill="both", expand=True, padx=20, pady=20)

        self.cargar_tablas()

        # Botón reiniciar todo (rojo)
        ctk.CTkButton(
            self, text="⚠️ REINICIAR BASE DE DATOS (PÉRDIDA TOTAL)",
            fg_color="#C62828", hover_color="#8E0000",
            font=("Arial", 14, "bold"), command=self.reiniciar_todo
        ).pack(pady=10)

        # Botón cambiar contraseña
        ctk.CTkButton(
            self, text="🔑 Cambiar contraseña de administrador",
            fg_color="#3B82F6", hover_color="#2563EB",
            font=("Arial", 14), command=self.cambiar_password
        ).pack(pady=10)

    # ------------------------------------------------------------
    def cargar_tablas(self):
        for w in self.frame_tablas.winfo_children():
            w.destroy()

        tablas = obtener_tablas()
        for tabla in tablas:
            count = contar_registros(tabla)
            frame = ctk.CTkFrame(self.frame_tablas, fg_color="#1A2A4A", corner_radius=8)
            frame.pack(fill="x", pady=5, padx=5)

            ctk.CTkLabel(frame, text=f"{tabla}", font=("Arial", 14, "bold"),
                         text_color="#3B82F6", width=150).pack(side="left", padx=10)
            ctk.CTkLabel(frame, text=f"Registros: {count}", font=("Arial", 12),
                         text_color="white", width=100).pack(side="left", padx=10)

            ctk.CTkButton(frame, text="🔍 Ver datos", fg_color="#1565C0", hover_color="#0D47A1",
                          command=lambda t=tabla: self.ver_datos(t)).pack(side="right", padx=5)
            if count > 0:
                ctk.CTkButton(frame, text="🗑️ Vaciar tabla", fg_color="#DC2626", hover_color="#B91C1C",
                              command=lambda t=tabla: self.vaciar_tabla_conf(t)).pack(side="right", padx=5)

    # ------------------------------------------------------------
    def vaciar_tabla_conf(self, tabla):
        if messagebox.askyesno("Confirmar", f"¿Vaciar la tabla '{tabla}'? Se perderán todos los datos."):
            vaciar_tabla(tabla)
            self.cargar_tablas()
            messagebox.showinfo("Completado", f"Tabla '{tabla}' vaciada.")

    # ------------------------------------------------------------
    def reiniciar_todo(self):
        if messagebox.askyesno("⚠️ PELIGRO", "Esto eliminará TODOS los datos del sistema (productos, ventas, fiados, etc.). ¿Está absolutamente seguro?", icon='warning'):
            reiniciar_base_datos()
            self.cargar_tablas()
            messagebox.showinfo("Reiniciado", "La base de datos ha sido reiniciada por completo.")

    # ------------------------------------------------------------
    def ver_datos(self, tabla):
        import sqlite3
        ventana = ctk.CTkToplevel(self)
        ventana.title(f"Datos de {tabla}")
        ventana.geometry("800x500")
        ventana.configure(fg_color="#0A0F1F")
        ventana.grab_set()

        conn = sqlite3.connect("pos.db")
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM {tabla} LIMIT 100")
        filas = cursor.fetchall()
        conn.close()

        if not filas:
            ctk.CTkLabel(ventana, text="No hay datos en esta tabla.", font=("Arial", 16), text_color="white").pack(pady=50)
            return

        scroll = ctk.CTkScrollableFrame(ventana, fg_color="#112240")
        scroll.pack(fill="both", expand=True, padx=10, pady=10)

        # Cabecera
        cabecera = ctk.CTkFrame(scroll, fg_color="#1A2A4A")
        cabecera.pack(fill="x", pady=2)
        columnas = list(filas[0].keys())
        for col in columnas:
            ctk.CTkLabel(cabecera, text=col, font=("Arial", 11, "bold"),
                         text_color="#FBBF24", width=120).pack(side="left", padx=5)

        for fila in filas:
            row_frame = ctk.CTkFrame(scroll, fg_color="#0A0F1F")
            row_frame.pack(fill="x", pady=1)
            for col in columnas:
                valor = fila[col]
                if isinstance(valor, float):
                    valor = f"{valor:.2f}"
                ctk.CTkLabel(row_frame, text=str(valor)[:30], font=("Arial", 10),
                             text_color="white", width=120).pack(side="left", padx=5)

    # ------------------------------------------------------------
    def cambiar_password(self):
        ventana = ctk.CTkToplevel(self)
        ventana.title("Cambiar contraseña")
        ventana.geometry("350x300")
        ventana.configure(fg_color="#0A0F1F")
        ventana.grab_set()
        ventana.resizable(False, False)

        ctk.CTkLabel(ventana, text="🔒 Cambiar contraseña de administrador", font=("Arial", 14, "bold"), text_color="white").pack(pady=15)
        
        ctk.CTkLabel(ventana, text="Contraseña actual:", text_color="white").pack()
        actual_entry = ctk.CTkEntry(ventana, width=200, show="*", fg_color="#0A0F1F", border_color="#3B82F6")
        actual_entry.pack(pady=5)

        ctk.CTkLabel(ventana, text="Nueva contraseña:", text_color="white").pack()
        nueva_entry = ctk.CTkEntry(ventana, width=200, show="*", fg_color="#0A0F1F", border_color="#3B82F6")
        nueva_entry.pack(pady=5)

        ctk.CTkLabel(ventana, text="Confirmar nueva contraseña:", text_color="white").pack()
        confirmar_entry = ctk.CTkEntry(ventana, width=200, show="*", fg_color="#0A0F1F", border_color="#3B82F6")
        confirmar_entry.pack(pady=5)

        def guardar():
            actual = actual_entry.get()
            nueva = nueva_entry.get()
            confirmar = confirmar_entry.get()
            if not actual or not nueva or not confirmar:
                messagebox.showerror("Error", "Todos los campos son obligatorios")
                return
            if actual != obtener_password_admin():
                messagebox.showerror("Error", "Contraseña actual incorrecta")
                return
            if nueva != confirmar:
                messagebox.showerror("Error", "Las nuevas contraseñas no coinciden")
                return
            if len(nueva) < 4:
                messagebox.showerror("Error", "La contraseña debe tener al menos 4 caracteres")
                return
            guardar_password_admin(nueva)
            messagebox.showinfo("Éxito", "Contraseña cambiada correctamente")
            ventana.destroy()

        ctk.CTkButton(ventana, text="Guardar", fg_color="#2E7D32", hover_color="#1B5E20", command=guardar).pack(pady=15)