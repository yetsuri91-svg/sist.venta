import customtkinter as ctk
from tkinter import messagebox, simpledialog
import hashlib
import os
import sys

# ===================================================================
# FUNCIONES DE ACTIVACIÓN (HWID, validación, diálogo)
# ===================================================================

def obtener_hwid():
    """Genera un identificador único de hardware (HWID)."""
    try:
        import wmi
        c = wmi.WMI()
        bios_serial = c.Win32_BIOS()[0].SerialNumber
        disk_serial = c.Win32_DiskDrive()[0].SerialNumber
        import netifaces
        interfaces = netifaces.interfaces()
        mac = ""
        for iface in interfaces:
            if netifaces.AF_LINK in netifaces.ifaddresses(iface):
                mac = netifaces.ifaddresses(iface)[netifaces.AF_LINK][0]['addr']
                break
        combined = bios_serial + disk_serial + mac
        return hashlib.md5(combined.encode()).hexdigest()
    except:
        import uuid
        computername = os.getenv('COMPUTERNAME', '')
        node = str(uuid.getnode())
        combined = computername + node
        return hashlib.md5(combined.encode()).hexdigest()

def licencia_activa():
    """Verifica si ya existe un archivo de licencia válido."""
    archivo = "licencia.key"
    if not os.path.exists(archivo):
        return False
    try:
        with open(archivo, "r") as f:
            hwid_guardado = f.read().strip()
        return hwid_guardado == obtener_hwid()
    except:
        return False

def guardar_licencia():
    """Guarda el HWID actual como licencia."""
    with open("licencia.key", "w") as f:
        f.write(obtener_hwid())

def pedir_activacion():
    """Muestra una ventana modal para ingresar la llave de activación."""
    hwid = obtener_hwid()
    # Mostrar HWID al usuario
    messagebox.showinfo(
        "Activación necesaria",
        f"Este equipo no está activado.\n\n"
        f"ID del equipo (HWID): {hwid}\n\n"
        f"Por favor, contacte al proveedor y proporcione este ID.\n"
        f"El proveedor le devolverá una llave de activación."
    )
    llave = simpledialog.askstring(
        "Activación",
        "Ingrese la llave de activación que recibió del proveedor:"
    )
    if not llave:
        return False

    # Clave secreta (debe coincidir con la que usas en el generador)
    CLAVE_SECRETA = "MiClaveSecreta2025"
    llave_esperada = hashlib.sha256((hwid + CLAVE_SECRETA).encode()).hexdigest()[:20]
    if llave == llave_esperada:
        guardar_licencia()
        return True
    else:
        messagebox.showerror("Error", "Llave de activación incorrecta.")
        return False


# ===================================================================
# APLICACIÓN PRINCIPAL (POS)
# ===================================================================

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("POS - Dashboard")
        self.geometry("1280x720")

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.configure(fg_color="#0A0F1F")

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Panel lateral y contenido
        from panel_lateral import PanelLateral
        self.panel_lateral = PanelLateral(self, self.cambiar_contenido)
        self.panel_lateral.grid(row=0, column=0, sticky="nsw")

        self.frame_contenido = ctk.CTkFrame(self, fg_color="#0A0F1F")
        self.frame_contenido.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

        self.pantalla_actual = None
        self.cambiar_contenido_inicial()

    def cambiar_contenido_inicial(self):
        from pantalla_graficas import PantallaGraficas
        self.cambiar_contenido(PantallaGraficas)

    def cambiar_contenido(self, clase_pantalla):
        if self.pantalla_actual is not None:
            self.pantalla_actual.destroy()
        self.pantalla_actual = clase_pantalla(self.frame_contenido)
        self.pantalla_actual.pack(fill="both", expand=True)

    def refresh_panel(self):
        if hasattr(self, 'panel_lateral'):
            self.panel_lateral.refresh()


# ===================================================================
# PUNTO DE ENTRADA: VERIFICAR LICENCIA ANTES DE INICIAR
# ===================================================================

if __name__ == "__main__":
    # 1. Verificar si el sistema ya está activado
    if not licencia_activa():
        # 2. Si no, pedir activación (máximo 3 intentos)
        for intento in range(3):
            if pedir_activacion():
                break
            if intento == 2:
                sys.exit("Sistema no activado. Cerrando...")
        # 3. Si se activó, continuar
        # (La activación ya se guardó, podemos proceder)

    # 4. Asegurar que la base de datos esté lista
    from database import crear_tablas
    crear_tablas()

    # 5. Iniciar la aplicación
    app = App()
    app.mainloop()