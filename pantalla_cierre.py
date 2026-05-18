import customtkinter as ctk
from datetime import datetime
from tkinter import messagebox
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

from database import (
    obtener_ventas_dia,
    obtener_ventas_mes,
    obtener_morosos,
    guardar_cierre,
    obtener_tasa,
    obtener_productos_vendidos,
    obtener_pagos_movil,
    obtener_fiados_con_deuda,
    obtener_nuevos_fiados
)


class PantallaCierre(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="#0A0F1F")

        ctk.CTkLabel(
            self,
            text="CIERRE DE CAJA - RESUMEN DEL DÍA",
            font=("Arial", 26, "bold"),
            text_color="white"
        ).pack(pady=20)

        # Frame principal scrollable
        self.frame = ctk.CTkScrollableFrame(self, fg_color="#112240", corner_radius=12)
        self.frame.pack(pady=20, padx=20, fill="both", expand=True)

        # Botones
        botones_frame = ctk.CTkFrame(self, fg_color="transparent")
        botones_frame.pack(pady=10)

        ctk.CTkButton(
            botones_frame, text="🔄 Actualizar", fg_color="#3B82F6", hover_color="#2563EB",
            font=("Arial", 14, "bold"), command=self.refrescar
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            botones_frame, text="💾 Guardar Cierre", fg_color="#2E7D32", hover_color="#1B5E20",
            font=("Arial", 14, "bold"), command=self.guardar_cierre_dia
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            botones_frame, text="📄 Exportar PDF", fg_color="#1565C0", hover_color="#0D47A1",
            font=("Arial", 14, "bold"), command=self.exportar_pdf_diario
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            botones_frame, text="📆 Reporte Mensual", fg_color="#8B5CF6", hover_color="#6D28D9",
            font=("Arial", 14, "bold"), command=self.abrir_reporte_mensual
        ).pack(side="left", padx=10)

        self.refrescar()

    # ============================================================
    # CARGAR DATOS DEL DÍA
    # ============================================================
    def cargar_datos(self):
        hoy = datetime.now().strftime("%d/%m/%Y")
        self.fecha_cierre = hoy
        self.tasa = obtener_tasa()

        ventas = obtener_ventas_dia(hoy)
        self.ventas = ventas

        # Agrupar por método de pago
        self.pagos = {}
        for v in ventas:
            metodo = v.get("metodo_pago", "Otros")
            if "Efectivo" in metodo:
                metodo_std = "Efectivo BS"
            elif metodo == "Divisa":
                metodo_std = "Divisa"
            elif metodo == "Punto":
                metodo_std = "Punto"
            elif metodo == "Pago Móvil":
                metodo_std = "Pago Móvil"
            elif metodo == "Biopago":
                metodo_std = "Biopago"
            else:
                metodo_std = "Otros"
            self.pagos[metodo_std] = self.pagos.get(metodo_std, 0) + v["total"]

        # Productos vendidos
        self.productos = obtener_productos_vendidos(hoy, hoy)

        # Pagos móviles con referencia
        self.pagos_movil = obtener_pagos_movil(hoy, hoy)

        # Fiados del día (nuevos)
        self.nuevos_fiados = obtener_nuevos_fiados(hoy)
        # Total fiado del día (suma de los nuevos fiados)
        self.fiado_dia = sum(f["total"] for f in self.nuevos_fiados)

        # Total vendido USD y Bs
        self.total_vendido_usd = sum(v["total"] for v in ventas)
        self.total_vendido_bs = self.total_vendido_usd * self.tasa

    # ============================================================
    # MOSTRAR RESUMEN DIARIO
    # ============================================================
    def mostrar_resumen(self):
        for w in self.frame.winfo_children():
            w.destroy()

        # Encabezado
        encabezado = ctk.CTkFrame(self.frame, fg_color="#1A2A4A", corner_radius=10)
        encabezado.pack(fill="x", pady=5, padx=5)

        ctk.CTkLabel(encabezado, text=f"Fecha: {self.fecha_cierre}", font=("Arial", 16, "bold"), text_color="#FBBF24").pack(pady=10)
        ctk.CTkLabel(encabezado, text=f"Tasa del día: {self.tasa:.2f} Bs/USD", font=("Arial", 14), text_color="white").pack(pady=5)

        # Totales generales
        total_frame = ctk.CTkFrame(self.frame, fg_color="#1A2A4A", corner_radius=10)
        total_frame.pack(fill="x", pady=10, padx=5)

        ctk.CTkLabel(total_frame, text="📊 TOTAL VENDIDO", font=("Arial", 16, "bold"), text_color="#3B82F6").pack(pady=(10, 5))
        ctk.CTkLabel(total_frame, text=f"USD: ${self.total_vendido_usd:.2f}", font=("Arial", 20, "bold"), text_color="#10B981").pack()
        ctk.CTkLabel(total_frame, text=f"Bs: {self.total_vendido_bs:,.2f}", font=("Arial", 20, "bold"), text_color="#10B981").pack(pady=(0, 10))

        # Productos vendidos
        productos_frame = ctk.CTkFrame(self.frame, fg_color="#1A2A4A", corner_radius=10)
        productos_frame.pack(fill="x", pady=10, padx=5)

        ctk.CTkLabel(productos_frame, text="📦 PRODUCTOS VENDIDOS", font=("Arial", 16, "bold"), text_color="#FBBF24").pack(pady=10)

        if self.productos:
            # Cabecera
            cab = ctk.CTkFrame(productos_frame, fg_color="#0A0F1F")
            cab.pack(fill="x", padx=10, pady=5)
            ctk.CTkLabel(cab, text="Producto", font=("Arial", 12, "bold"), text_color="#3B82F6", width=200).pack(side="left", padx=5)
            ctk.CTkLabel(cab, text="Cantidad", font=("Arial", 12, "bold"), text_color="#3B82F6", width=80).pack(side="left", padx=5)
            ctk.CTkLabel(cab, text="Total USD", font=("Arial", 12, "bold"), text_color="#3B82F6", width=80).pack(side="left", padx=5)
            ctk.CTkLabel(cab, text="Total Bs", font=("Arial", 12, "bold"), text_color="#3B82F6", width=100).pack(side="left", padx=5)

            for p in self.productos:
                fila = ctk.CTkFrame(productos_frame, fg_color="#0A0F1F")
                fila.pack(fill="x", padx=10, pady=2)
                ctk.CTkLabel(fila, text=p["producto"][:25], font=("Arial", 11), text_color="white", width=200).pack(side="left", padx=5)
                ctk.CTkLabel(fila, text=f"{p['cantidad']:.0f}", font=("Arial", 11), text_color="white", width=80).pack(side="left", padx=5)
                ctk.CTkLabel(fila, text=f"${p['total_usd']:.2f}", font=("Arial", 11), text_color="#10B981", width=80).pack(side="left", padx=5)
                ctk.CTkLabel(fila, text=f"Bs {p['total_usd'] * self.tasa:,.2f}", font=("Arial", 11), text_color="#10B981", width=100).pack(side="left", padx=5)
        else:
            ctk.CTkLabel(productos_frame, text="No hay productos vendidos hoy.", font=("Arial", 12), text_color="#AAAAAA").pack(pady=10)

        # Desglose por método de pago
        detalle_frame = ctk.CTkFrame(self.frame, fg_color="#1A2A4A", corner_radius=10)
        detalle_frame.pack(fill="x", pady=10, padx=5)

        ctk.CTkLabel(detalle_frame, text="💳 DESGLOSE POR MÉTODO DE PAGO", font=("Arial", 16, "bold"), text_color="#FBBF24").pack(pady=10)

        orden_metodos = ["Efectivo BS", "Divisa", "Punto", "Pago Móvil", "Biopago", "Otros"]
        for metodo in orden_metodos:
            monto_usd = self.pagos.get(metodo, 0)
            if monto_usd == 0:
                continue
            fila = ctk.CTkFrame(detalle_frame, fg_color="#0A0F1F", corner_radius=8)
            fila.pack(fill="x", padx=10, pady=5)
            ctk.CTkLabel(fila, text=metodo, font=("Arial", 14, "bold"), text_color="#3B82F6", width=120).pack(side="left", padx=10)
            ctk.CTkLabel(fila, text=f"${monto_usd:.2f} USD", font=("Arial", 14), text_color="white").pack(side="left", padx=20)
            ctk.CTkLabel(fila, text=f"Bs {monto_usd * self.tasa:,.2f}", font=("Arial", 14), text_color="white").pack(side="right", padx=10)

        # Detalle de pagos móviles (referencias)
        if self.pagos_movil:
            pm_frame = ctk.CTkFrame(detalle_frame, fg_color="#0A0F1F", corner_radius=8)
            pm_frame.pack(fill="x", padx=10, pady=10)
            ctk.CTkLabel(pm_frame, text="📱 Referencias de Pago Móvil:", font=("Arial", 12, "bold"), text_color="#FBBF24").pack(anchor="w", padx=10, pady=5)
            for pm in self.pagos_movil:
                ctk.CTkLabel(pm_frame, text=f"Ref: {pm['referencia_pago']}  -  ${pm['total']:.2f} USD", font=("Arial", 11), text_color="white").pack(anchor="w", padx=20, pady=2)

        # Fiados
        fiado_frame = ctk.CTkFrame(self.frame, fg_color="#1A2A4A", corner_radius=10)
        fiado_frame.pack(fill="x", pady=10, padx=5)

        ctk.CTkLabel(fiado_frame, text="📋 FIADOS DEL DÍA", font=("Arial", 16, "bold"), text_color="#FF5555").pack(pady=10)
        if self.nuevos_fiados:
            for f in self.nuevos_fiados:
                fila = ctk.CTkFrame(fiado_frame, fg_color="#0A0F1F")
                fila.pack(fill="x", padx=10, pady=3)
                ctk.CTkLabel(fila, text=f"{f['nombre']} ({f['telefono']})", font=("Arial", 12), text_color="white", width=200).pack(side="left", padx=5)
                ctk.CTkLabel(fila, text=f"Deuda: ${f['total']:.2f} USD", font=("Arial", 12), text_color="#FF5555").pack(side="left", padx=10)
        else:
            ctk.CTkLabel(fiado_frame, text="No se registraron nuevos fiados hoy.", font=("Arial", 12), text_color="#AAAAAA").pack(pady=10)

        # Deuda total acumulada (todos los fiados)
        todos_fiados = obtener_fiados_con_deuda()
        if todos_fiados:
            total_deuda = sum(f["total"] for f in todos_fiados)
            ctk.CTkLabel(fiado_frame, text=f"💰 DEUDA TOTAL ACUMULADA: ${total_deuda:.2f} USD", font=("Arial", 14, "bold"), text_color="#FF5555").pack(pady=10)

    # ============================================================
    # REFRESCAR
    # ============================================================
    def refrescar(self):
        self.cargar_datos()
        self.mostrar_resumen()

    # ============================================================
    # GUARDAR CIERRE EN BD
    # ============================================================
    def guardar_cierre_dia(self):
        efectivo = self.pagos.get("Efectivo BS", 0)
        pago_movil = self.pagos.get("Pago Móvil", 0)
        otros = sum(v for k, v in self.pagos.items() if k not in ["Efectivo BS", "Pago Móvil"])
        divisas = otros

        guardar_cierre(
            total_vendido=self.total_vendido_usd,
            efectivo=efectivo,
            pago_movil=pago_movil,
            divisas=divisas,
            fiado=self.fiado_dia,
            fecha=self.fecha_cierre
        )
        messagebox.showinfo("Cierre guardado", "El cierre de caja se ha guardado correctamente.")

    # ============================================================
    # EXPORTAR PDF DIARIO
    # ============================================================
    def exportar_pdf_diario(self):
        filename = f"cierre_{self.fecha_cierre.replace('/', '_')}.pdf"
        c = canvas.Canvas(filename, pagesize=letter)
        width, height = letter
        y = height - 50

        c.setFont("Helvetica-Bold", 18)
        c.drawString(50, y, "CIERRE DE CAJA")
        y -= 30
        c.setFont("Helvetica", 12)
        c.drawString(50, y, f"Fecha: {self.fecha_cierre}")
        y -= 20
        c.drawString(50, y, f"Tasa Bs/USD: {self.tasa:.2f}")
        y -= 30

        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y, "TOTAL VENDIDO")
        y -= 20
        c.setFont("Helvetica", 12)
        c.drawString(50, y, f"USD: ${self.total_vendido_usd:.2f}")
        y -= 18
        c.drawString(50, y, f"Bs: {self.total_vendido_bs:,.2f}")
        y -= 30

        # Productos
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y, "PRODUCTOS VENDIDOS")
        y -= 20
        c.setFont("Helvetica", 10)
        for p in self.productos:
            c.drawString(60, y, f"{p['producto'][:30]}: {p['cantidad']:.0f} u - ${p['total_usd']:.2f} USD (Bs {p['total_usd'] * self.tasa:,.2f})")
            y -= 15
            if y < 50:
                c.showPage()
                y = height - 50
        y -= 15

        # Métodos de pago
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y, "MÉTODOS DE PAGO")
        y -= 20
        c.setFont("Helvetica", 12)
        for metodo, monto in self.pagos.items():
            c.drawString(60, y, f"{metodo}: ${monto:.2f} USD   (Bs {monto * self.tasa:,.2f})")
            y -= 18

        if self.pagos_movil:
            c.setFont("Helvetica-Bold", 12)
            c.drawString(50, y, "Referencias Pago Móvil:")
            y -= 15
            c.setFont("Helvetica", 10)
            for pm in self.pagos_movil:
                c.drawString(60, y, f"Ref: {pm['referencia_pago']} - ${pm['total']:.2f} USD")
                y -= 15

        # Fiados
        c.setFont("Helvetica-Bold", 14)
        y -= 20
        c.drawString(50, y, "FIADOS DEL DÍA")
        y -= 20
        c.setFont("Helvetica", 12)
        for f in self.nuevos_fiados:
            c.drawString(60, y, f"{f['nombre']} ({f['telefono']}) - Deuda: ${f['total']:.2f} USD")
            y -= 18

        c.save()
        messagebox.showinfo("Exportado", f"PDF guardado como {filename}")
        try:
            os.startfile(filename)
        except:
            pass

    # ============================================================
    # REPORTE MENSUAL (similar, con productos, pagos, fiados)
    # ============================================================
    def abrir_reporte_mensual(self):
        ventana = ctk.CTkToplevel(self)
        ventana.title("Reporte Mensual")
        ventana.geometry("700x650")
        ventana.configure(fg_color="#0A0F1F")
        ventana.grab_set()
        ventana.resizable(True, True)

        frame_selector = ctk.CTkFrame(ventana, fg_color="#112240", corner_radius=12)
        frame_selector.pack(pady=15, padx=20, fill="x")

        ctk.CTkLabel(frame_selector, text="Seleccione mes y año:", font=("Arial", 14, "bold"), text_color="white").pack(pady=10)
        meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
                 "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
        combo_mes = ctk.CTkComboBox(frame_selector, values=meses, width=150, fg_color="#0A0F1F", border_color="#3B82F6")
        combo_mes.set(meses[datetime.now().month - 1])
        combo_mes.pack(side="left", padx=10, pady=10)

        año_actual = datetime.now().year
        años = [str(año_actual - 1), str(año_actual), str(año_actual + 1)]
        combo_año = ctk.CTkComboBox(frame_selector, values=años, width=100, fg_color="#0A0F1F", border_color="#3B82F6")
        combo_año.set(str(año_actual))
        combo_año.pack(side="left", padx=10, pady=10)

        frame_reporte = ctk.CTkScrollableFrame(ventana, fg_color="#112240", corner_radius=12)
        frame_reporte.pack(fill="both", expand=True, padx=20, pady=10)

        def cargar_reporte():
            for w in frame_reporte.winfo_children():
                w.destroy()

            mes_num = meses.index(combo_mes.get()) + 1
            año = int(combo_año.get())
            fecha_inicio = f"01/{mes_num:02d}/{año}"
            fecha_fin = f"31/{mes_num:02d}/{año}"

            ventas_mes = obtener_ventas_mes(mes_num, año)
            tasa_mes = obtener_tasa()
            total_usd = sum(v["total"] for v in ventas_mes)
            total_bs = total_usd * tasa_mes

            # Productos vendidos en el mes
            productos_mes = obtener_productos_vendidos(fecha_inicio, fecha_fin)

            # Pagos móviles
            pagos_movil_mes = obtener_pagos_movil(fecha_inicio, fecha_fin)

            # Agrupar métodos de pago
            pagos = {}
            for v in ventas_mes:
                metodo = v.get("metodo_pago", "Otros")
                if "Efectivo" in metodo:
                    m_std = "Efectivo BS"
                elif metodo == "Divisa":
                    m_std = "Divisa"
                elif metodo == "Punto":
                    m_std = "Punto"
                elif metodo == "Pago Móvil":
                    m_std = "Pago Móvil"
                elif metodo == "Biopago":
                    m_std = "Biopago"
                else:
                    m_std = "Otros"
                pagos[m_std] = pagos.get(m_std, 0) + v["total"]

            # Fiados nuevos en el mes
            nuevos_fiados_mes = []
            morosos = obtener_morosos()
            for m in morosos:
                try:
                    f = datetime.strptime(m["fecha"], "%d/%m/%Y")
                    if f.month == mes_num and f.year == año:
                        nuevos_fiados_mes.append(m)
                except:
                    pass

            # Deuda total acumulada (hasta hoy)
            deuda_total = sum(f["total"] for f in obtener_fiados_con_deuda())

            # Mostrar en el frame
            ctk.CTkLabel(frame_reporte, text=f"📊 REPORTE MENSUAL - {combo_mes.get()} {año}", font=("Arial", 20, "bold"), text_color="#FBBF24").pack(pady=10)
            ctk.CTkLabel(frame_reporte, text=f"TOTAL VENDIDO: ${total_usd:.2f} USD", font=("Arial", 18, "bold"), text_color="#3B82F6").pack()
            ctk.CTkLabel(frame_reporte, text=f"Bs {total_bs:,.2f}", font=("Arial", 14), text_color="#10B981").pack(pady=5)

            # Productos
            if productos_mes:
                ctk.CTkLabel(frame_reporte, text="📦 PRODUCTOS VENDIDOS", font=("Arial", 16, "bold"), text_color="#FBBF24").pack(pady=10)
                cab = ctk.CTkFrame(frame_reporte, fg_color="#0A0F1F")
                cab.pack(fill="x", padx=10)
                ctk.CTkLabel(cab, text="Producto", font=("Arial", 12, "bold"), text_color="#3B82F6", width=200).pack(side="left", padx=5)
                ctk.CTkLabel(cab, text="Cantidad", font=("Arial", 12, "bold"), text_color="#3B82F6", width=80).pack(side="left", padx=5)
                ctk.CTkLabel(cab, text="Total USD", font=("Arial", 12, "bold"), text_color="#3B82F6", width=80).pack(side="left", padx=5)
                ctk.CTkLabel(cab, text="Total Bs", font=("Arial", 12, "bold"), text_color="#3B82F6", width=100).pack(side="left", padx=5)

                for p in productos_mes:
                    fila = ctk.CTkFrame(frame_reporte, fg_color="#0A0F1F")
                    fila.pack(fill="x", padx=10, pady=2)
                    ctk.CTkLabel(fila, text=p["producto"][:25], font=("Arial", 11), text_color="white", width=200).pack(side="left", padx=5)
                    ctk.CTkLabel(fila, text=f"{p['cantidad']:.0f}", font=("Arial", 11), text_color="white", width=80).pack(side="left", padx=5)
                    ctk.CTkLabel(fila, text=f"${p['total_usd']:.2f}", font=("Arial", 11), text_color="#10B981", width=80).pack(side="left", padx=5)
                    ctk.CTkLabel(fila, text=f"Bs {p['total_usd'] * tasa_mes:,.2f}", font=("Arial", 11), text_color="#10B981", width=100).pack(side="left", padx=5)

            # Métodos de pago
            ctk.CTkLabel(frame_reporte, text="💳 MÉTODOS DE PAGO", font=("Arial", 16, "bold"), text_color="#FBBF24").pack(pady=10)
            for metodo, monto in pagos.items():
                if monto == 0:
                    continue
                fila = ctk.CTkFrame(frame_reporte, fg_color="#0A0F1F")
                fila.pack(fill="x", padx=10, pady=3)
                ctk.CTkLabel(fila, text=metodo, font=("Arial", 13, "bold"), text_color="#3B82F6", width=120).pack(side="left", padx=10)
                ctk.CTkLabel(fila, text=f"${monto:.2f} USD", font=("Arial", 13), text_color="white").pack(side="left", padx=20)
                ctk.CTkLabel(fila, text=f"Bs {monto * tasa_mes:,.2f}", font=("Arial", 13), text_color="white").pack(side="right", padx=10)

            if pagos_movil_mes:
                pm_frame = ctk.CTkFrame(frame_reporte, fg_color="#0A0F1F")
                pm_frame.pack(fill="x", padx=10, pady=10)
                ctk.CTkLabel(pm_frame, text="📱 Referencias Pago Móvil:", font=("Arial", 12, "bold"), text_color="#FBBF24").pack(anchor="w", padx=10)
                for pm in pagos_movil_mes:
                    ctk.CTkLabel(pm_frame, text=f"Ref: {pm['referencia_pago']}  -  ${pm['total']:.2f} USD", font=("Arial", 11), text_color="white").pack(anchor="w", padx=20, pady=2)

            # Fiados
            ctk.CTkLabel(frame_reporte, text="📋 FIADOS DEL MES", font=("Arial", 16, "bold"), text_color="#FF5555").pack(pady=10)
            if nuevos_fiados_mes:
                for f in nuevos_fiados_mes:
                    fila = ctk.CTkFrame(frame_reporte, fg_color="#0A0F1F")
                    fila.pack(fill="x", padx=10, pady=3)
                    ctk.CTkLabel(fila, text=f"{f['nombre']} ({f['telefono']})", font=("Arial", 12), text_color="white", width=200).pack(side="left", padx=5)
                    ctk.CTkLabel(fila, text=f"Deuda: ${f['total']:.2f} USD", font=("Arial", 12), text_color="#FF5555").pack(side="left", padx=10)
            else:
                ctk.CTkLabel(frame_reporte, text="No se registraron fiados en este mes.", font=("Arial", 12), text_color="#AAAAAA").pack(pady=5)

            ctk.CTkLabel(frame_reporte, text=f"💰 DEUDA TOTAL ACUMULADA (global): ${deuda_total:.2f} USD", font=("Arial", 14, "bold"), text_color="#FF5555").pack(pady=10)

            # Botón exportar PDF del reporte mensual
            def exportar_pdf_mensual():
                filename = f"reporte_{combo_mes.get()}_{año}.pdf"
                c = canvas.Canvas(filename, pagesize=letter)
                w, h = letter
                y = h - 50
                c.setFont("Helvetica-Bold", 18)
                c.drawString(50, y, f"REPORTE MENSUAL - {combo_mes.get()} {año}")
                y -= 30
                c.setFont("Helvetica", 12)
                c.drawString(50, y, f"Total vendido: ${total_usd:.2f} USD  (Bs {total_bs:,.2f})")
                y -= 30
                c.setFont("Helvetica-Bold", 14)
                c.drawString(50, y, "Productos vendidos:")
                y -= 20
                c.setFont("Helvetica", 10)
                for p in productos_mes:
                    c.drawString(60, y, f"{p['producto'][:30]}: {p['cantidad']:.0f} u - ${p['total_usd']:.2f} USD (Bs {p['total_usd'] * tasa_mes:,.2f})")
                    y -= 15
                y -= 15
                c.setFont("Helvetica-Bold", 14)
                c.drawString(50, y, "Métodos de pago:")
                y -= 20
                c.setFont("Helvetica", 12)
                for metodo, monto in pagos.items():
                    c.drawString(60, y, f"{metodo}: ${monto:.2f} USD   (Bs {monto * tasa_mes:,.2f})")
                    y -= 18
                if pagos_movil_mes:
                    c.setFont("Helvetica-Bold", 12)
                    c.drawString(50, y, "Referencias Pago Móvil:")
                    y -= 15
                    c.setFont("Helvetica", 10)
                    for pm in pagos_movil_mes:
                        c.drawString(60, y, f"Ref: {pm['referencia_pago']} - ${pm['total']:.2f} USD")
                        y -= 15
                y -= 15
                c.setFont("Helvetica-Bold", 14)
                c.drawString(50, y, "Fiados del mes:")
                y -= 20
                c.setFont("Helvetica", 12)
                for f in nuevos_fiados_mes:
                    c.drawString(60, y, f"{f['nombre']} ({f['telefono']}) - ${f['total']:.2f} USD")
                    y -= 18
                c.save()
                messagebox.showinfo("Exportado", f"PDF guardado como {filename}")
                try:
                    os.startfile(filename)
                except:
                    pass

            ctk.CTkButton(frame_reporte, text="📄 Exportar PDF", fg_color="#1565C0", hover_color="#0D47A1",
                          font=("Arial", 12), command=exportar_pdf_mensual).pack(pady=15)

        ctk.CTkButton(ventana, text="📊 Cargar Reporte", fg_color="#3B82F6", hover_color="#2563EB",
                      font=("Arial", 14, "bold"), command=cargar_reporte).pack(pady=15)
        cargar_reporte()

    # ============================================================
    # DESTRUIR
    # ============================================================
    def destroy(self):
        super().destroy()