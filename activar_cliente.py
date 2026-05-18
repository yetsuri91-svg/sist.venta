import customtkinter as ctk
from tkinter import messagebox
from activacion_utils import obtener_hwid, validar_llave, guardar_licencia, licencia_existe

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

CLAVE_SECRETA = "MiClaveSecreta2025"  # ¡Debe coincidir con la del generador!

class VentanaActivacion(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Activación del Sistema POS")
        self.geometry("500x350")
        self.configure(fg_color="#0A0F1F")
        self.resizable(False, False)

        # Si ya está activado, mostrar mensaje y salir
        if licencia_existe():
            messagebox.showinfo("Sistema activado", "Este equipo ya está activado.\nEl sistema funcionará normalmente.")
            self.destroy()
            return

        # HWID
        self.hwid = obtener_hwid()

        # Marco principal
        frame = ctk.CTkFrame(self, fg_color="#112240", corner_radius=12)
        frame.pack(pady=20, padx=20, fill="both", expand=True)

        ctk.CTkLabel(frame, text="🔒 Activación del Sistema", font=("Arial", 20, "bold"), text_color="#FBBF24").pack(pady=15)

        # Mostrar HWID
        ctk.CTkLabel(frame, text="ID único de este equipo (HWID):", font=("Arial", 12), text_color="white").pack(anchor="w", padx=20)
        self.hwid_entry = ctk.CTkEntry(frame, width=400, fg_color="#0A0F1F", border_color="#3B82F6")
        self.hwid_entry.insert(0, self.hwid)
        self.hwid_entry.configure(state="readonly")
        self.hwid_entry.pack(pady=5, padx=20)

        # Botón copiar HWID
        ctk.CTkButton(frame, text="📋 Copiar HWID", fg_color="#3B82F6", hover_color="#2563EB", command=self.copiar_hwid).pack(pady=5)

        ctk.CTkLabel(frame, text="Ingrese la llave de activación que recibió del proveedor:", font=("Arial", 12), text_color="white").pack(pady=(15, 5))
        self.llave_entry = ctk.CTkEntry(frame, width=400, placeholder_text="Llave de activación", fg_color="#0A0F1F", border_color="#3B82F6")
        self.llave_entry.pack(pady=5, padx=20)

        ctk.CTkButton(frame, text="✅ Activar", fg_color="#2E7D32", hover_color="#1B5E20", font=("Arial", 14, "bold"), command=self.activar).pack(pady=20)

    def copiar_hwid(self):
        self.clipboard_clear()
        self.clipboard_append(self.hwid)
        messagebox.showinfo("Copiado", "HWID copiado al portapapeles. Envíelo al proveedor para obtener la llave.")

    def activar(self):
        llave = self.llave_entry.get().strip()
        if not llave:
            messagebox.showerror("Error", "Debe ingresar la llave de activación.")
            return
        if validar_llave(self.hwid, llave, CLAVE_SECRETA):
            guardar_licencia(self.hwid)
            messagebox.showinfo("Activación exitosa", "El sistema ha sido activado correctamente. Reinicie el programa.")
            self.destroy()
        else:
            messagebox.showerror("Error", "Llave de activación incorrecta.")

if __name__ == "__main__":
    app = VentanaActivacion()
    app.mainloop()