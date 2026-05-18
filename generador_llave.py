import customtkinter as ctk
from activacion_utils import generar_llave

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

CLAVE_SECRETA = "MiClaveSecreta2025"  # Debe ser la misma que en activar_cliente.py

class GeneradorLlave(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Generador de Llaves de Activación - POS")
        self.geometry("500x300")
        self.configure(fg_color="#0A0F1F")
        self.resizable(False, False)

        frame = ctk.CTkFrame(self, fg_color="#112240", corner_radius=12)
        frame.pack(pady=20, padx=20, fill="both", expand=True)

        ctk.CTkLabel(frame, text="🔑 Generar Llave de Activación", font=("Arial", 20, "bold"), text_color="#FBBF24").pack(pady=15)

        ctk.CTkLabel(frame, text="HWID del cliente:", font=("Arial", 12), text_color="white").pack(anchor="w", padx=20)
        self.hwid_entry = ctk.CTkEntry(frame, width=400, placeholder_text="Pegue el HWID aquí", fg_color="#0A0F1F", border_color="#3B82F6")
        self.hwid_entry.pack(pady=5, padx=20)

        ctk.CTkButton(frame, text="🔧 Generar Llave", fg_color="#3B82F6", hover_color="#2563EB", command=self.generar).pack(pady=10)

        ctk.CTkLabel(frame, text="Llave de activación generada:", font=("Arial", 12), text_color="white").pack(anchor="w", padx=20)
        self.llave_entry = ctk.CTkEntry(frame, width=400, fg_color="#0A0F1F", border_color="#3B82F6")
        self.llave_entry.configure(state="readonly")
        self.llave_entry.pack(pady=5, padx=20)

        ctk.CTkButton(frame, text="📋 Copiar Llave", fg_color="#2E7D32", hover_color="#1B5E20", command=self.copiar_llave).pack(pady=10)

    def generar(self):
        hwid = self.hwid_entry.get().strip()
        if not hwid:
            messagebox.showerror("Error", "Debe ingresar un HWID.")
            return
        llave = generar_llave(hwid, CLAVE_SECRETA)
        self.llave_entry.configure(state="normal")
        self.llave_entry.delete(0, ctk.END)
        self.llave_entry.insert(0, llave)
        self.llave_entry.configure(state="readonly")
        messagebox.showinfo("Listo", "Llave generada correctamente.")

    def copiar_llave(self):
        llave = self.llave_entry.get()
        if not llave:
            messagebox.showwarning("Advertencia", "No hay llave para copiar.")
            return
        self.clipboard_clear()
        self.clipboard_append(llave)
        messagebox.showinfo("Copiado", "Llave copiada al portapapeles.")

if __name__ == "__main__":
    app = GeneradorLlave()
    app.mainloop()