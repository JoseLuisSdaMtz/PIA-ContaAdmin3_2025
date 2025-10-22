# sistema_financiero_completo.py
import tkinter as tk
from tkinter import messagebox, scrolledtext
from datetime import datetime
import re
import os
import sys

# -----------------------------
# Config / Variables globales
# -----------------------------
ventas = 0.0
costo_porcentaje = 0.0
gastos_fijos = 0.0
gastos_variables_pct = 0.0

REPORTE_FILE = "reporte_estado_resultados.txt"

# -----------------------------
# Utilidades
# -----------------------------
def parse_percentage_input(value_str):
    """Convierte '15' a 0.15, '0.15' deja igual. Lanza ValueError si no es numérico."""
    s = str(value_str).strip()
    if s == "":
        raise ValueError("Cadena vacía")
    v = float(s)
    if abs(v) > 1 and abs(v) <= 10000:  # interpretamos como porcentaje entero
        return v / 100.0
    return v

def obtener_numero_resultado():
    """Devuelve siguiente número libre para archivos 'resultados X.txt'."""
    contador = 1
    while os.path.exists(f"resultados {contador}.txt"):
        contador += 1
    return contador

def guardar_en_txt_incremental(titulo, datos):
    """
    Guarda los datos en 'resultados N.txt' e inyecta registro también en REPORTE_FILE.
    Retorna el nombre del archivo creado.
    """
    numero = obtener_numero_resultado()
    nombre = f"resultados {numero}.txt"
    with open(nombre, "w", encoding="utf-8") as f:
        f.write(f"=== {titulo.upper()} ===\n")
        for k, v in datos.items():
            if isinstance(v, float):
                f.write(f"{k}: ${v:,.2f}\n")
            else:
                f.write(f"{k}: {v}\n")
        f.write(f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
        f.write("="*40 + "\n")

    # Append to main reporte file
    with open(REPORTE_FILE, "a", encoding="utf-8") as f:
        f.write(f"\n=== {titulo.upper()} ===\n")
        f.write(f"Archivo: {nombre}\n")
        for k, v in datos.items():
            if isinstance(v, float):
                f.write(f"{k}: ${v:,.2f}\n")
            else:
                f.write(f"{k}: {v}\n")
        f.write(f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
        f.write("-"*42 + "\n")

    return nombre

def extraer_utilidades_de_resultados_files():
    """
    Lee todos 'resultados N.txt' y extrae utilidades (si existen).
    Retorna dict {archivo: utilidad}.
    """
    utilidades = {}
    i = 1
    while os.path.exists(f"resultados {i}.txt"):
        nombre = f"resultados {i}.txt"
        try:
            with open(nombre, "r", encoding="utf-8") as f:
                text = f.read()
            m = re.search(r"Utilidad Operativa:\s*\$?([\d,]+(?:\.\d{1,2})?)", text)
            if m:
                util = float(m.group(1).replace(",", ""))
                utilidades[nombre] = util
        except Exception:
            pass
        i += 1
    return utilidades

def extraer_utilidades_de_reporte_principal():
    """Extrae todas las 'Utilidad Operativa' en REPORTE_FILE en orden de aparición."""
    if not os.path.exists(REPORTE_FILE):
        return []
    with open(REPORTE_FILE, "r", encoding="utf-8") as f:
        text = f.read()
    matches = re.findall(r"Utilidad Operativa:\s*\$?([\d,]+(?:\.\d{1,2})?)", text)
    nums = [float(m.replace(",", "")) for m in matches]
    return nums

# -----------------------------
# Lógica de cálculos / ventanas
# -----------------------------
def mostrar_estado_resultados_popup(parent):
    """Usa variables globales actuales para mostrar estado; permite guardar."""
    global ventas, costo_porcentaje, gastos_fijos, gastos_variables_pct
    if ventas == 0 and costo_porcentaje == 0 and gastos_fijos == 0 and gastos_variables_pct == 0:
        messagebox.showwarning("Advertencia", "No hay datos guardados. Capture datos primero.")
        return

    costo_ventas = ventas * costo_porcentaje
    utilidad_bruta = ventas - costo_ventas
    gastos_variables = ventas * gastos_variables_pct
    utilidad_operativa = utilidad_bruta - gastos_fijos - gastos_variables

    texto = (
        f"=== ESTADO DE RESULTADOS ===\n\n"
        f"Ventas Totales: ${ventas:,.2f}\n"
        f"Costo de Ventas ({costo_porcentaje*100:.2f}%): ${costo_ventas:,.2f}\n"
        f"------------------------------------------\n"
        f"Utilidad Bruta: ${utilidad_bruta:,.2f}\n"
        f"Gastos Fijos: ${gastos_fijos:,.2f}\n"
        f"Gastos Variables: ${gastos_variables:,.2f}\n"
        f"------------------------------------------\n"
        f"UTILIDAD OPERATIVA: ${utilidad_operativa:,.2f}\n"
    )

    win = tk.Toplevel(parent)
    win.title("Estado de Resultados")
    win.geometry("580x420")
    txt = scrolledtext.ScrolledText(win, width=70, height=18, wrap=tk.WORD)
    txt.insert(tk.END, texto)
    txt.config(state="disabled")
    txt.pack(padx=8, pady=8, fill=tk.BOTH, expand=True)

    def guardar():
        datos = {
            "Ventas Totales": ventas,
            "Costo de Ventas": costo_ventas,
            "Utilidad Bruta": utilidad_bruta,
            "Gastos Fijos": gastos_fijos,
            "Gastos Variables": gastos_variables,
            "Utilidad Operativa": utilidad_operativa
        }
        nombre = guardar_en_txt_incremental("Estado de Resultados", datos)
        messagebox.showinfo("Guardado", f"Guardado en {nombre}")

    btn_frame = tk.Frame(win)
    btn_frame.pack(pady=6)
    tk.Button(btn_frame, text="Guardar Resultado", command=guardar, bg="#b3e6b3", width=18).pack(side=tk.LEFT, padx=6)
    tk.Button(btn_frame, text="Cerrar", command=win.destroy, width=12).pack(side=tk.LEFT, padx=6)

def punto_equilibrio_popup(parent):
    """Ventana que permite usar datos guardados o ingresar valores locales para calcular punto de equilibrio."""
    win = tk.Toplevel(parent)
    win.title("Punto de Equilibrio")
    win.geometry("480x360")

    tk.Label(win, text="(Si deja vacío, se usan los datos guardados)", font=("Arial", 9)).pack(pady=4)

    frm = tk.Frame(win)
    frm.pack(pady=6)

    tk.Label(frm, text="Ventas Totales ($):").grid(row=0, column=0, sticky="e", padx=6, pady=4)
    e_ventas = tk.Entry(frm, width=14); e_ventas.grid(row=0, column=1)
    if ventas: e_ventas.insert(0, f"{ventas:.2f}")

    tk.Label(frm, text="Costo de Ventas (%):").grid(row=1, column=0, sticky="e", padx=6, pady=4)
    e_costo = tk.Entry(frm, width=14); e_costo.grid(row=1, column=1)
    if costo_porcentaje: e_costo.insert(0, f"{costo_porcentaje:.2f}")

    tk.Label(frm, text="Gastos Variables (%):").grid(row=2, column=0, sticky="e", padx=6, pady=4)
    e_gvar = tk.Entry(frm, width=14); e_gvar.grid(row=2, column=1)
    if gastos_variables_pct: e_gvar.insert(0, f"{gastos_variables_pct:.2f}")

    tk.Label(frm, text="Gastos Fijos ($):").grid(row=3, column=0, sticky="e", padx=6, pady=4)
    e_gf = tk.Entry(frm, width=14); e_gf.grid(row=3, column=1)
    if gastos_fijos: e_gf.insert(0, f"{gastos_fijos:.2f}")

    txt = scrolledtext.ScrolledText(win, width=60, height=8)
    txt.pack(padx=6, pady=8, fill=tk.BOTH, expand=True)

    def calcular_local():
        try:
            v_ventas = float(e_ventas.get()) if e_ventas.get().strip() != "" else ventas
            c_pct = parse_percentage_input(e_costo.get()) if e_costo.get().strip() != "" else costo_porcentaje
            gv_pct = parse_percentage_input(e_gvar.get()) if e_gvar.get().strip() != "" else gastos_variables_pct
            g_f = float(e_gf.get()) if e_gf.get().strip() != "" else gastos_fijos
        except ValueError:
            messagebox.showerror("Error", "Valores inválidos. Para porcentajes use 15 o 0.15.")
            return

        denom = 1 - (c_pct + gv_pct)
        if denom <= 0:
            txt.delete("1.0", tk.END)
            txt.insert(tk.END, "Error: (Costo % + Gastos variables %) >= 100%\nRevise los porcentajes.\n")
            return

        punto = g_f / denom
        txt.delete("1.0", tk.END)
        txt.insert(tk.END, f"Punto de Equilibrio: ${punto:,.2f}\n\n")
        txt.insert(tk.END, f"Datos usados:\nVentas: ${v_ventas:,.2f}\nCosto %: {c_pct*100:.2f}%\nGastos variables %: {gv_pct*100:.2f}%\nGastos fijos: ${g_f:,.2f}\n")

        def guardar_local():
            nombre = guardar_en_txt_incremental("Punto de Equilibrio", {"Punto de Equilibrio": punto})
            messagebox.showinfo("Guardado", f"Punto guardado en {nombre}")

        tk.Button(win, text="Guardar Punto", command=guardar_local, bg="#b3e6b3").pack(pady=6)

    tk.Button(win, text="Calcular", command=calcular_local, bg="#99ccff", width=14).pack(pady=6)
    tk.Button(win, text="Cerrar", command=win.destroy, width=12).pack()

def precio_con_utilidad_popup(parent):
    win = tk.Toplevel(parent)
    win.title("Precio con Utilidad")
    win.geometry("460x320")
    frm = tk.Frame(win); frm.pack(pady=8)

    tk.Label(frm, text="Costo Unitario ($):").grid(row=0, column=0, sticky="e", padx=6, pady=4)
    e_costo = tk.Entry(frm, width=14); e_costo.grid(row=0, column=1)

    tk.Label(frm, text="Utilidad Deseada (%):").grid(row=1, column=0, sticky="e", padx=6, pady=4)
    e_util = tk.Entry(frm, width=14); e_util.grid(row=1, column=1)

    txt = scrolledtext.ScrolledText(win, width=56, height=8)
    txt.pack(padx=8, pady=8, fill=tk.BOTH, expand=True)

    def calcular_local():
        try:
            cu = float(e_costo.get())
            ud = parse_percentage_input(e_util.get())
        except ValueError:
            messagebox.showerror("Error", "Valores inválidos. Ej: costo 20, utilidad 15 o 0.15")
            return
        if ud >= 1:
            messagebox.showerror("Error", "Utilidad debe ser menor al 100%")
            return
        precio = cu / (1 - ud)
        txt.delete("1.0", tk.END)
        txt.insert(tk.END, f"Precio de Venta con utilidad {ud*100:.2f}%: ${precio:,.2f}\n")

        def guardar_local():
            nombre = guardar_en_txt_incremental("Precio con Utilidad", {
                "Costo Unitario": cu,
                "Utilidad Deseada %": ud*100,
                "Precio con Utilidad": precio
            })
            messagebox.showinfo("Guardado", f"Guardado en {nombre}")

        tk.Button(win, text="Guardar Precio", command=guardar_local, bg="#b3e6b3").pack(pady=6)

    tk.Button(win, text="Calcular", command=calcular_local, bg="#c2d6d6", width=14).pack(pady=6)
    tk.Button(win, text="Cerrar", command=win.destroy, width=12).pack()

def precio_con_utilidad_isr_popup(parent):
    win = tk.Toplevel(parent)
    win.title("Precio con Utilidad después de ISR")
    win.geometry("480x360")
    frm = tk.Frame(win); frm.pack(pady=8)

    tk.Label(frm, text="Costo Unitario ($):").grid(row=0, column=0, sticky="e", padx=6, pady=4)
    e_costo = tk.Entry(frm, width=14); e_costo.grid(row=0, column=1)

    tk.Label(frm, text="Utilidad Deseada (%):").grid(row=1, column=0, sticky="e", padx=6, pady=4)
    e_util = tk.Entry(frm, width=14); e_util.grid(row=1, column=1)

    tk.Label(frm, text="Tasa ISR (%):").grid(row=2, column=0, sticky="e", padx=6, pady=4)
    e_isr = tk.Entry(frm, width=14); e_isr.grid(row=2, column=1)

    txt = scrolledtext.ScrolledText(win, width=60, height=8)
    txt.pack(padx=8, pady=8, fill=tk.BOTH, expand=True)

    def calcular_local():
        try:
            cu = float(e_costo.get())
            ud = parse_percentage_input(e_util.get())
            isr = parse_percentage_input(e_isr.get())
        except ValueError:
            messagebox.showerror("Error", "Valores inválidos. Ej: 20 15 30")
            return
        denom = 1 - (ud * (1 - isr))
        if denom <= 0:
            messagebox.showerror("Error", "Valores producen división inválida.")
            return
        precio = cu / denom
        txt.delete("1.0", tk.END)
        txt.insert(tk.END, f"Precio con utilidad {ud*100:.2f}% después de ISR {isr*100:.2f}%: ${precio:,.2f}\n")

        def guardar_local():
            nombre = guardar_en_txt_incremental("Precio con Utilidad después de ISR", {
                "Costo Unitario": cu,
                "Utilidad Deseada %": ud*100,
                "ISR %": isr*100,
                "Precio con Utilidad después de ISR": precio
            })
            messagebox.showinfo("Guardado", f"Guardado en {nombre}")

        tk.Button(win, text="Guardar Precio con ISR", command=guardar_local, bg="#b3e6b3").pack(pady=6)

    tk.Button(win, text="Calcular", command=calcular_local, bg="#c2d6d6", width=18).pack(pady=6)
    tk.Button(win, text="Cerrar", command=win.destroy, width=12).pack()

# -----------------------------
# Interfaz principal (scroll + campos)
# -----------------------------
def crear_interfaz_principal():
    global root
    global entry_ventas_main, entry_costo_main, entry_gfijos_main, entry_gvariables_main
    global entry_costo_unitario_main, entry_utilidad_main, entry_isr_main

    root = tk.Tk()
    root.title("Sistema Financiero - Estilo Clásico")
    root.geometry("820x760")
    root.configure(bg="#f0f0f0")

    # Canvas para scroll
    canvas = tk.Canvas(root, borderwidth=0, background="#f0f0f0")
    vsb = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=vsb.set)
    vsb.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    main_frame = tk.Frame(canvas, background="#f0f0f0")
    canvas.create_window((0,0), window=main_frame, anchor="nw")

    def on_config(event):
        canvas.configure(scrollregion=canvas.bbox("all"))
    main_frame.bind("<Configure>", on_config)

    # Título
    tk.Label(main_frame, text="SISTEMA FINANCIERO", font=("Arial", 16, "bold"),
             bg="#f0f0f0").pack(pady=12)

    # Datos Principales
    tk.Label(main_frame, text="DATOS PRINCIPALES", font=("Arial", 12, "bold"), bg="#f0f0f0").pack(pady=6)
    frame_datos = tk.Frame(main_frame, bg="#f0f0f0")
    frame_datos.pack(pady=6)

    tk.Label(frame_datos, text="Ventas Totales ($):", bg="#f0f0f0").grid(row=0, column=0, sticky="e", padx=6, pady=6)
    entry_ventas_main = tk.Entry(frame_datos, width=22); entry_ventas_main.grid(row=0, column=1, padx=6)

    tk.Label(frame_datos, text="Costo de Ventas (%):", bg="#f0f0f0").grid(row=1, column=0, sticky="e", padx=6, pady=6)
    entry_costo_main = tk.Entry(frame_datos, width=22); entry_costo_main.grid(row=1, column=1, padx=6)

    tk.Label(frame_datos, text="Gastos Fijos ($):", bg="#f0f0f0").grid(row=2, column=0, sticky="e", padx=6, pady=6)
    entry_gfijos_main = tk.Entry(frame_datos, width=22); entry_gfijos_main.grid(row=2, column=1, padx=6)

    tk.Label(frame_datos, text="Gastos Variables (%):", bg="#f0f0f0").grid(row=3, column=0, sticky="e", padx=6, pady=6)
    entry_gvariables_main = tk.Entry(frame_datos, width=22); entry_gvariables_main.grid(row=3, column=1, padx=6)

    # Campos adicionales para precios
    tk.Label(main_frame, text="CÁLCULOS DE PRECIO", font=("Arial", 12, "bold"), bg="#f0f0f0").pack(pady=8)
    frame_prices = tk.Frame(main_frame, bg="#f0f0f0"); frame_prices.pack(pady=4)

    tk.Label(frame_prices, text="Costo Unitario ($):", bg="#f0f0f0").grid(row=0, column=0, sticky="e", padx=6, pady=6)
    entry_costo_unitario_main = tk.Entry(frame_prices, width=20); entry_costo_unitario_main.grid(row=0, column=1, padx=6)

    tk.Label(frame_prices, text="Utilidad Deseada (%):", bg="#f0f0f0").grid(row=1, column=0, sticky="e", padx=6, pady=6)
    entry_utilidad_main = tk.Entry(frame_prices, width=20); entry_utilidad_main.grid(row=1, column=1, padx=6)

    tk.Label(frame_prices, text="Tasa ISR (%):", bg="#f0f0f0").grid(row=2, column=0, sticky="e", padx=6, pady=6)
    entry_isr_main = tk.Entry(frame_prices, width=20); entry_isr_main.grid(row=2, column=1, padx=6)

    # Botón Guardar datos en variables globales
    def guardar_principal():
        global ventas, costo_porcentaje, gastos_fijos, gastos_variables_pct
        try:
            ventas = float(entry_ventas_main.get())
            costo_porcentaje = parse_percentage_input(entry_costo_main.get())
            gastos_fijos = float(entry_gfijos_main.get())
            gastos_variables_pct = parse_percentage_input(entry_gvariables_main.get())
            messagebox.showinfo("Guardado", "Datos principales guardados correctamente.")
        except Exception as e:
            messagebox.showerror("Error", "Verifique que todos los campos estén correctamente llenos.\n" +
                                 "Para porcentajes use 15 o 0.15.\n" + str(e))

    tk.Button(main_frame, text="Guardar Datos Principales", command=guardar_principal, bg="#b3e6b3", width=28).pack(pady=10)

    # Operaciones (botones)
    frame_ops = tk.Frame(main_frame, bg="#f0f0f0"); frame_ops.pack(pady=8)
    tk.Button(frame_ops, text="Estado de Resultados (ventana)", command=lambda: mostrar_estado_resultados_popup(root),
              bg="#99ccff", width=28).grid(row=0, column=0, pady=6, padx=8)
    tk.Button(frame_ops, text="Punto de Equilibrio (ventana)", command=lambda: punto_equilibrio_popup(root),
              bg="#99ccff", width=28).grid(row=1, column=0, pady=6, padx=8)
    tk.Button(frame_ops, text="Precio con Utilidad (ventana)", command=lambda: precio_con_utilidad_popup(root),
              bg="#c2d6d6", width=28).grid(row=2, column=0, pady=6, padx=8)
    tk.Button(frame_ops, text="Precio con Utilidad + ISR (ventana)", command=lambda: precio_con_utilidad_isr_popup(root),
              bg="#c2d6d6", width=28).grid(row=3, column=0, pady=6, padx=8)

    # Acciones generales
    frame_acc = tk.Frame(main_frame, bg="#f0f0f0"); frame_acc.pack(pady=12)
    tk.Button(frame_acc, text="Guardar Estado Actual en .txt", command=lambda: guardar_estado_actual(root),
              bg="#b3e6b3", width=28).grid(row=0, column=0, pady=6, padx=8)
    tk.Button(frame_acc, text="Sumar utilidades de 'resultados N.txt'", command=lambda: sumar_utilidades_popup(root),
              bg="#a0d2e8", width=28).grid(row=1, column=0, pady=6, padx=8)
    tk.Button(frame_acc, text="Comparar utilidades en reporte principal", command=comparar_utilidades_popup,
              bg="#ffd27f", width=28).grid(row=2, column=0, pady=6, padx=8)
    tk.Button(frame_acc, text="Reiniciar TODOS los datos", command=reiniciar_todo, bg="#ff9999", width=28).grid(row=3, column=0, pady=8, padx=8)
    tk.Button(frame_acc, text="Salir", command=root.destroy, bg="#e6e6e6", width=28).grid(row=4, column=0, pady=6)

    # Notas + ayuda
    tk.Label(main_frame, text="Notas: Para porcentajes puedes ingresar 15 o 0.15 (ambos interpretados).",
             font=("Arial", 9), bg="#f0f0f0").pack(pady=10)
    tk.Label(main_frame, text=f"Archivo principal de reporte: {REPORTE_FILE}", font=("Arial", 9, "italic"), bg="#f0f0f0").pack(pady=4)

    # Rueda del mouse para scroll (cross-platform handle)
    def _on_mousewheel(event):
        if sys.platform == 'darwin':
            canvas.yview_scroll(int(-1 * (event.delta)), "units")
        else:
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
    canvas.bind_all("<MouseWheel>", _on_mousewheel)

    root.mainloop()

# -----------------------------
# Funciones auxiliares llamadas por botones
# -----------------------------
def guardar_estado_actual(parent):
    """Guarda estado actual (si hay) en archivo incremental."""
    global ventas, costo_porcentaje, gastos_fijos, gastos_variables_pct
    if ventas == 0 and costo_porcentaje == 0 and gastos_fijos == 0 and gastos_variables_pct == 0:
        messagebox.showwarning("Advertencia", "No hay datos guardados actualmente.")
        return
    costo_ventas = ventas * costo_porcentaje
    utilidad_bruta = ventas - costo_ventas
    gastos_variables = ventas * gastos_variables_pct
    utilidad_operativa = utilidad_bruta - gastos_fijos - gastos_variables

    datos = {
        "Ventas Totales": ventas,
        "Costo de Ventas": costo_ventas,
        "Utilidad Bruta": utilidad_bruta,
        "Gastos Fijos": gastos_fijos,
        "Gastos Variables": gastos_variables,
        "Utilidad Operativa": utilidad_operativa
    }
    nombre = guardar_en_txt_incremental("Estado de Resultados", datos)
    messagebox.showinfo("Guardado", f"Estado guardado en {nombre}")

def sumar_utilidades_popup(parent):
    """Ventana para sumar utilidades de archivos 'resultados N.txt'"""
    utilidades = extraer_utilidades_de_resultados_files()
    win = tk.Toplevel(parent)
    win.title("Sumar utilidades")
    win.geometry("640x520")

    tk.Label(win, text="Selecciona archivos 'resultados N.txt' para sumar (scroll):", font=("Arial", 12, "bold")).pack(pady=8)
    if not utilidades:
        tk.Label(win, text="No se encontraron archivos 'resultados N.txt'.").pack(pady=18)
        tk.Button(win, text="Cerrar", command=win.destroy).pack(pady=8)
        return

    frame_cb = tk.Frame(win); frame_cb.pack(fill=tk.BOTH, expand=True, padx=8, pady=6)
    canvas = tk.Canvas(frame_cb)
    vsb = tk.Scrollbar(frame_cb, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=vsb.set)
    vsb.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)
    inner = tk.Frame(canvas)
    canvas.create_window((0,0), window=inner, anchor="nw")
    def cfg(e): canvas.configure(scrollregion=canvas.bbox("all"))
    inner.bind("<Configure>", cfg)

    check_vars = {}
    for nombre, util in utilidades.items():
        var = tk.BooleanVar(value=True)
        check_vars[nombre] = var
        cb = tk.Checkbutton(inner, text=f"{nombre}: ${util:,.2f}", variable=var, anchor="w")
        cb.pack(fill="x", padx=8, pady=3)

    resultado_text = scrolledtext.ScrolledText(win, width=72, height=10)
    resultado_text.pack(padx=8, pady=8, fill=tk.BOTH, expand=True)

    def calcular():
        total = 0.0
        seleccionados = []
        for n, v in check_vars.items():
            if v.get():
                seleccionados.append(f"{n}: ${utilidades[n]:,.2f}")
                total += utilidades[n]
        resultado_text.delete("1.0", tk.END)
        resultado_text.insert(tk.END, "SELECCIONADOS:\n")
        resultado_text.insert(tk.END, "-"*48 + "\n")
        for s in seleccionados:
            resultado_text.insert(tk.END, s + "\n")
        resultado_text.insert(tk.END, "-"*48 + "\n")
        resultado_text.insert(tk.END, f"SUMA TOTAL: ${total:,.2f}\n")

        def guardar_suma_local():
            datos = {"Suma de Utilidades": total, "Archivos sumados": len(seleccionados)}
            nombre = guardar_en_txt_incremental("Suma de Utilidades", datos)
            messagebox.showinfo("Guardado", f"Suma guardada en {nombre}")

        tk.Button(win, text="Guardar Suma", command=guardar_suma_local, bg="#b3e6b3").pack(pady=6)

    frm_btn = tk.Frame(win); frm_btn.pack(pady=6)
    tk.Button(frm_btn, text="Calcular", command=calcular, bg="#99ccff", width=14).pack(side="left", padx=6)
    tk.Button(frm_btn, text="Cerrar", command=win.destroy, width=10).pack(side="left", padx=6)

def comparar_utilidades_popup():
    """Compara últimas utilidades del REPORTE_FILE, muestra tendencia."""
    util = extraer_utilidades_de_reporte_principal()
    win = tk.Toplevel(root)
    win.title("Comparar utilidades (reporte principal)")
    win.geometry("560x420")
    txt = scrolledtext.ScrolledText(win, width=68, height=18)
    txt.pack(padx=8, pady=8, fill=tk.BOTH, expand=True)

    if not util:
        txt.insert(tk.END, "No hay registros de 'Utilidad Operativa' en el archivo principal.\n")
        return

    txt.insert(tk.END, f"Registros encontrados: {len(util)}\n")
    txt.insert(tk.END, f"Suma total: ${sum(util):,.2f}\n")
    txt.insert(tk.END, f"Promedio: ${ (sum(util)/len(util)) :,.2f}\n\n")
    txt.insert(tk.END, f"Listado cronológico:\n")
    for i, u in enumerate(util, start=1):
        txt.insert(tk.END, f"{i}. ${u:,.2f}\n")

    if len(util) >= 2:
        last = util[-1]
        prev = util[-2]
        diff = last - prev
        pct = (diff / prev * 100) if prev != 0 else float('inf')
        trend = "AUMENTÓ 📈" if diff > 0 else ("DISMINUYÓ 📉" if diff < 0 else "SIN CAMBIO")
        txt.insert(tk.END, "\nÚltima comparación:\n")
        txt.insert(tk.END, f"Anterior: ${prev:,.2f}\nÚltima: ${last:,.2f}\nDiferencia: ${diff:,.2f} ({pct:.2f}%) -> {trend}\n")

def reiniciar_todo():
    """Reinicia variables y limpia campos principales."""
    global ventas, costo_porcentaje, gastos_fijos, gastos_variables_pct
    ventas = 0.0
    costo_porcentaje = 0.0
    gastos_fijos = 0.0
    gastos_variables_pct = 0.0
    try:
        entry_ventas_main.delete(0, tk.END)
        entry_costo_main.delete(0, tk.END)
        entry_gfijos_main.delete(0, tk.END)
        entry_gvariables_main.delete(0, tk.END)
        entry_costo_unitario_main.delete(0, tk.END)
        entry_utilidad_main.delete(0, tk.END)
        entry_isr_main.delete(0, tk.END)
    except Exception:
        pass
    messagebox.showinfo("Reiniciado", "Todos los datos se han reiniciado.")

# -----------------------------
# Main
# -----------------------------
if __name__ == "__main__":
    crear_interfaz_principal()
