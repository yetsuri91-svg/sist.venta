import sqlite3
from datetime import datetime

# ============================================================
# CREAR TODAS LAS TABLAS
# ============================================================
def crear_tablas():
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()

    # Inventario
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inventario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT UNIQUE,
            precio REAL,
            stock REAL,
            categoria TEXT,
            unidad_medida TEXT,
            codigo_barra TEXT
        )
    """)

    # Ventas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT,
            hora TEXT,
            metodo_pago TEXT,
            total REAL,
            referencia_pago TEXT,
            metodo_pago_detalle TEXT
        )
    """)

    # Detalle de ventas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ventas_detalle (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            venta_id INTEGER,
            producto TEXT,
            cantidad REAL,
            precio REAL
        )
    """)

    # Fiados
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fiados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT,
            telefono TEXT,
            total REAL,
            fecha TEXT,
            nota TEXT
        )
    """)

    # Cierres de caja
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cierres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT,
            total_vendido REAL,
            efectivo REAL,
            pago_movil REAL,
            divisas REAL,
            fiado REAL
        )
    """)

    # CONFIGURACIÓN (TASA DEL DÍA)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS configuracion (
            clave TEXT PRIMARY KEY,
            valor TEXT
        )
    """)

    # Crear tasa si no existe
    cursor.execute("""
        INSERT OR IGNORE INTO configuracion (clave, valor)
        VALUES ('tasa', '0')
    """)

    # Crear teléfono del negocio si no existe
    cursor.execute("""
        INSERT OR IGNORE INTO configuracion (clave, valor)
        VALUES ('telefono_negocio', '')
    """)

    conn.commit()
    conn.close()


# ============================================================
# ACTUALIZAR TABLAS EXISTENTES
# ============================================================
def actualizar_tablas():
    """Agrega columnas nuevas si no existen"""
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()
    
    # Agregar columna referencia_pago a ventas si no existe
    try:
        cursor.execute("ALTER TABLE ventas ADD COLUMN referencia_pago TEXT")
    except:
        pass
    
    # Agregar columna metodo_pago_detalle a ventas
    try:
        cursor.execute("ALTER TABLE ventas ADD COLUMN metodo_pago_detalle TEXT")
    except:
        pass
    
    # Agregar columna nota a fiados
    try:
        cursor.execute("ALTER TABLE fiados ADD COLUMN nota TEXT")
    except:
        pass
    
    conn.commit()
    conn.close()


# ============================================================
# CONFIGURACIÓN (TASA DEL DÍA)
# ============================================================
def obtener_tasa():
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()

    cursor.execute("SELECT valor FROM configuracion WHERE clave = 'tasa'")
    valor = cursor.fetchone()

    conn.close()
    return float(valor[0]) if valor else 0


def guardar_tasa(nueva_tasa):
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE configuracion
        SET valor = ?
        WHERE clave = 'tasa'
    """, (str(nueva_tasa),))

    conn.commit()
    conn.close()


def obtener_telefono_negocio():
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()

    cursor.execute("SELECT valor FROM configuracion WHERE clave = 'telefono_negocio'")
    valor = cursor.fetchone()

    conn.close()
    return valor[0] if valor else ""


def guardar_telefono_negocio(telefono):
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE configuracion
        SET valor = ?
        WHERE clave = 'telefono_negocio'
    """, (telefono,))

    conn.commit()
    conn.close()


# ============================================================
# INVENTARIO
# ============================================================
def insertar_producto(nombre, precio, stock, categoria, unidad, codigo):
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO inventario (nombre, precio, stock, categoria, unidad_medida, codigo_barra)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (nombre, precio, stock, categoria, unidad, codigo))

    conn.commit()
    conn.close()


def obtener_inventario():
    conn = sqlite3.connect("pos.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, nombre, precio, stock, categoria, unidad_medida, codigo_barra
        FROM inventario
        ORDER BY nombre ASC
    """)

    datos = cursor.fetchall()
    conn.close()

    return [dict(row) for row in datos]


def actualizar_stock(nombre, cantidad):
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE inventario
        SET stock = stock - ?
        WHERE nombre = ?
    """, (cantidad, nombre))

    conn.commit()
    conn.close()


def actualizar_producto(id_producto, nombre, precio, stock, categoria, unidad, codigo):
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE inventario
        SET nombre = ?, precio = ?, stock = ?, categoria = ?, unidad_medida = ?, codigo_barra = ?
        WHERE id = ?
    """, (nombre, precio, stock, categoria, unidad, codigo, id_producto))

    conn.commit()
    conn.close()


def eliminar_producto(id_producto):
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM inventario WHERE id = ?", (id_producto,))

    conn.commit()
    conn.close()


def obtener_categorias():
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()

    cursor.execute("SELECT DISTINCT categoria FROM inventario ORDER BY categoria ASC")
    datos = cursor.fetchall()

    conn.close()
    return [c[0] for c in datos if c[0] is not None]


def buscar_producto_por_codigo(codigo):
    conn = sqlite3.connect("pos.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM inventario WHERE codigo_barra = ?", (codigo,))
    datos = cursor.fetchone()

    conn.close()
    return dict(datos) if datos else None


def obtener_stock_producto(nombre):
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()
    cursor.execute("SELECT stock FROM inventario WHERE nombre = ?", (nombre,))
    resultado = cursor.fetchone()
    conn.close()
    return resultado[0] if resultado else 0


# ============================================================
# VENTAS
# ============================================================
def registrar_venta(carrito, total, metodo, referencia=""):
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()

    fecha = datetime.now().strftime("%d/%m/%Y")
    hora = datetime.now().strftime("%H:%M")

    cursor.execute("""
        INSERT INTO ventas (fecha, hora, metodo_pago, total, referencia_pago)
        VALUES (?, ?, ?, ?, ?)
    """, (fecha, hora, metodo, total, referencia))

    venta_id = cursor.lastrowid

    for item in carrito:
        cursor.execute("""
            INSERT INTO ventas_detalle (venta_id, producto, cantidad, precio)
            VALUES (?, ?, ?, ?)
        """, (
            venta_id,
            item["nombre"],
            item["cantidad"],
            item["precio"]
        ))

        cursor.execute("""
            UPDATE inventario
            SET stock = stock - ?
            WHERE nombre = ?
        """, (item["cantidad"], item["nombre"]))

    conn.commit()
    conn.close()


def obtener_ventas_dia(fecha):
    conn = sqlite3.connect("pos.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, fecha, hora, metodo_pago, total, referencia_pago
        FROM ventas
        WHERE fecha = ?
        ORDER BY id DESC
    """, (fecha,))

    datos = cursor.fetchall()
    conn.close()

    return [dict(row) for row in datos]


def obtener_ventas_mes(mes, anio):
    conn = sqlite3.connect("pos.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    fecha_inicio = f"01/{mes:02d}/{anio}"
    fecha_fin = f"31/{mes:02d}/{anio}"

    cursor.execute("""
        SELECT id, fecha, hora, metodo_pago, total, referencia_pago
        FROM ventas
        WHERE fecha BETWEEN ? AND ?
        ORDER BY id DESC
    """, (fecha_inicio, fecha_fin))

    datos = cursor.fetchall()
    conn.close()

    return [dict(row) for row in datos]


def obtener_ventas_rango(fecha_inicio, fecha_fin):
    conn = sqlite3.connect("pos.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, fecha, hora, metodo_pago, total, referencia_pago
        FROM ventas
        WHERE fecha BETWEEN ? AND ?
        ORDER BY id DESC
    """, (fecha_inicio, fecha_fin))

    datos = cursor.fetchall()
    conn.close()

    return [dict(row) for row in datos]


def obtener_top_productos(fecha_inicio, fecha_fin):
    conn = sqlite3.connect("pos.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT producto, SUM(cantidad) AS total, SUM(cantidad * precio) AS monto
        FROM ventas_detalle
        JOIN ventas ON ventas_detalle.venta_id = ventas.id
        WHERE ventas.fecha BETWEEN ? AND ?
        GROUP BY producto
        ORDER BY total DESC
        LIMIT 5
    """, (fecha_inicio, fecha_fin))

    datos = cursor.fetchall()
    conn.close()

    return [(row["producto"], row["total"], row["monto"]) for row in datos]


def obtener_ventas_por_hora(fecha_inicio, fecha_fin):
    conn = sqlite3.connect("pos.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT hora, SUM(total) AS total, COUNT(*) AS cantidad
        FROM ventas
        WHERE fecha BETWEEN ? AND ?
        GROUP BY hora
        ORDER BY hora ASC
    """, (fecha_inicio, fecha_fin))

    datos = cursor.fetchall()
    conn.close()

    horas = {}
    for row in datos:
        try:
            hora_str = row["hora"]
            if ":" in hora_str:
                h = int(hora_str.split(":")[0])
            else:
                h = int(hora_str)
            horas[h] = row["total"]
        except:
            pass

    return horas


# ============================================================
# NUEVAS FUNCIONES PARA CIERRE DE CAJA
# ============================================================
def obtener_productos_vendidos(fecha_inicio, fecha_fin):
    conn = sqlite3.connect("pos.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("""
        SELECT producto, SUM(cantidad) AS cantidad, SUM(cantidad * precio) AS total_usd
        FROM ventas_detalle
        JOIN ventas ON ventas_detalle.venta_id = ventas.id
        WHERE ventas.fecha BETWEEN ? AND ?
        GROUP BY producto
        ORDER BY cantidad DESC
    """, (fecha_inicio, fecha_fin))
    datos = cursor.fetchall()
    conn.close()
    return [dict(row) for row in datos]


def obtener_pagos_movil(fecha_inicio, fecha_fin):
    conn = sqlite3.connect("pos.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("""
        SELECT referencia_pago, total
        FROM ventas
        WHERE metodo_pago = 'Pago Móvil'
        AND fecha BETWEEN ? AND ?
        AND referencia_pago IS NOT NULL
        AND referencia_pago != ''
    """, (fecha_inicio, fecha_fin))
    datos = cursor.fetchall()
    conn.close()
    return [dict(row) for row in datos]


def obtener_fiados_con_deuda():
    conn = sqlite3.connect("pos.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre, telefono, total, fecha FROM fiados WHERE total > 0 ORDER BY total DESC")
    datos = cursor.fetchall()
    conn.close()
    return [dict(row) for row in datos]


def obtener_nuevos_fiados(fecha):
    conn = sqlite3.connect("pos.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre, telefono, total FROM fiados WHERE fecha = ?", (fecha,))
    datos = cursor.fetchall()
    conn.close()
    return [dict(row) for row in datos]


# ============================================================
# FIADOS / MOROSOS (funciones existentes)
# ============================================================
def registrar_fiado(nombre, telefono, total, nota=""):
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()

    fecha = datetime.now().strftime("%d/%m/%Y")

    cursor.execute("""
        INSERT INTO fiados (nombre, telefono, total, fecha, nota)
        VALUES (?, ?, ?, ?, ?)
    """, (nombre, telefono, total, fecha, nota))

    conn.commit()
    conn.close()


def obtener_morosos():
    conn = sqlite3.connect("pos.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM fiados ORDER BY total DESC, fecha DESC")
    datos = cursor.fetchall()
    conn.close()
    return [dict(row) for row in datos]


def obtener_morosos_por_telefono(telefono):
    conn = sqlite3.connect("pos.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM fiados WHERE telefono = ?", (telefono,))
    datos = cursor.fetchone()
    conn.close()
    return dict(datos) if datos else None


def buscar_cliente_fiado(cedula):
    conn = sqlite3.connect("pos.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM fiados WHERE telefono = ? OR nombre LIKE ?", (cedula, f"%{cedula}%"))
    datos = cursor.fetchone()
    
    conn.close()
    return dict(datos) if datos else None


def actualizar_fiado(id_fiado, nuevo_total):
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE fiados
        SET total = ?
        WHERE id = ?
    """, (nuevo_total, id_fiado))

    conn.commit()
    conn.close()


def eliminar_fiado(id_fiado):
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM fiados WHERE id = ?", (id_fiado,))

    conn.commit()
    conn.close()


# ============================================================
# CIERRE DE CAJA
# ============================================================
def guardar_cierre(total_vendido, efectivo, pago_movil, divisas, fiado, fecha):
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO cierres (fecha, total_vendido, efectivo, pago_movil, divisas, fiado)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (fecha, total_vendido, efectivo, pago_movil, divisas, fiado))

    conn.commit()
    conn.close()


def obtener_cierre_dia(fecha):
    conn = sqlite3.connect("pos.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM cierres WHERE fecha = ?", (fecha,))
    datos = cursor.fetchone()
    conn.close()
    return dict(datos) if datos else None


def obtener_todos_cierres():
    conn = sqlite3.connect("pos.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM cierres ORDER BY fecha DESC")
    datos = cursor.fetchall()
    conn.close()
    return [dict(row) for row in datos]


# ============================================================
# ESTADÍSTICAS Y REPORTES
# ============================================================
def obtener_estadisticas_dia(fecha):
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()

    cursor.execute("SELECT SUM(total) FROM ventas WHERE fecha = ?", (fecha,))
    total_ventas = cursor.fetchone()[0] or 0

    cursor.execute("SELECT COUNT(*) FROM ventas WHERE fecha = ?", (fecha,))
    cantidad_ventas = cursor.fetchone()[0] or 0

    cursor.execute("SELECT metodo_pago, SUM(total) FROM ventas WHERE fecha = ? GROUP BY metodo_pago", (fecha,))
    por_metodo = cursor.fetchall()
    conn.close()

    return {
        "total": total_ventas,
        "cantidad": cantidad_ventas,
        "por_metodo": dict(por_metodo)
    }


def obtener_balance_general():
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()

    cursor.execute("SELECT SUM(total) FROM ventas")
    total_ventas = cursor.fetchone()[0] or 0

    cursor.execute("SELECT SUM(total) FROM fiados")
    total_fiados = cursor.fetchone()[0] or 0

    conn.close()

    return {
        "total_ventas": total_ventas,
        "total_fiados": total_fiados,
        "balance": total_ventas - total_fiados
    }


# ============================================================
# RESPALDO Y RESTAURACIÓN
# ============================================================
def respaldar_base_datos(ruta_destino):
    import shutil
    try:
        shutil.copy2("pos.db", ruta_destino)
        return True
    except:
        return False


def limpiar_base_datos():
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()
    
    cursor.execute("DROP TABLE IF EXISTS inventario")
    cursor.execute("DROP TABLE IF EXISTS ventas")
    cursor.execute("DROP TABLE IF EXISTS ventas_detalle")
    cursor.execute("DROP TABLE IF EXISTS fiados")
    cursor.execute("DROP TABLE IF EXISTS cierres")
    cursor.execute("DROP TABLE IF EXISTS configuracion")
    
    conn.commit()
    conn.close()
    
    crear_tablas()
    actualizar_tablas()

# ============================================================
# ADMINISTRACIÓN DE BASE DE DATOS
# ============================================================
def obtener_tablas():
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
    tablas = [row[0] for row in cursor.fetchall()]
    conn.close()
    return tablas

def contar_registros(tabla):
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()
    try:
        cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
        count = cursor.fetchone()[0]
    except:
        count = 0
    conn.close()
    return count

def vaciar_tabla(tabla):
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()
    try:
        cursor.execute(f"DELETE FROM {tabla}")
        conn.commit()
    except:
        pass
    conn.close()

def reiniciar_base_datos():
    """Elimina todas las tablas y las vuelve a crear (peligroso)"""
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()
    # Obtener todas las tablas
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
    tablas = [row[0] for row in cursor.fetchall()]
    for tabla in tablas:
        cursor.execute(f"DROP TABLE IF EXISTS {tabla}")
    conn.commit()
    conn.close()
    # Recrear estructuras
    crear_tablas()
    actualizar_tablas()


    # ============================================================
# ADMINISTRACIÓN DE CONTRASEÑA DEL ADMINISTRADOR
# ============================================================
def obtener_password_admin():
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()
    cursor.execute("SELECT valor FROM configuracion WHERE clave = 'admin_password'")
    resultado = cursor.fetchone()
    conn.close()
    if resultado:
        return resultado[0]
    else:
        # Si no existe, la creamos con valor por defecto
        conn = sqlite3.connect("pos.db")
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO configuracion (clave, valor) VALUES (?, ?)", ('admin_password', 'admin123'))
        conn.commit()
        conn.close()
        return 'admin123'

def guardar_password_admin(nueva_password):
    conn = sqlite3.connect("pos.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE configuracion SET valor = ? WHERE clave = 'admin_password'", (nueva_password,))
    if cursor.rowcount == 0:
        cursor.execute("INSERT INTO configuracion (clave, valor) VALUES (?, ?)", ('admin_password', nueva_password))
    conn.commit()
    conn.close()


# ============================================================
# INICIALIZAR SISTEMA
# ============================================================
def inicializar_sistema():
    crear_tablas()
    actualizar_tablas()


inicializar_sistema()