import hashlib
import os
import sys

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

def generar_llave(hwid, clave_secreta):
    """Genera la llave de activación a partir del HWID."""
    return hashlib.sha256((hwid + clave_secreta).encode()).hexdigest()[:20]

def validar_llave(hwid, llave_ingresada, clave_secreta):
    """Verifica si la llave ingresada es correcta para el HWID."""
    llave_esperada = generar_llave(hwid, clave_secreta)
    return llave_ingresada == llave_esperada

def guardar_licencia(hwid):
    """Guarda el HWID en el archivo de licencia."""
    with open("licencia.key", "w") as f:
        f.write(hwid)

def licencia_existe():
    """Verifica si ya existe un archivo de licencia."""
    return os.path.exists("licencia.key")

def leer_licencia():
    """Lee el HWID almacenado en la licencia."""
    if not licencia_existe():
        return None
    with open("licencia.key", "r") as f:
        return f.read().strip()