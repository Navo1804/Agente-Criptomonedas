"""Interfaz de registro privado para macOS."""
import tkinter as tk
from datetime import date
from decimal import Decimal, localcontext
from tkinter import messagebox, ttk
from cryptography.fernet import InvalidToken

from registro import cargar, guardar_cambio, movimiento, saldos


def unidades(cartera, par):
    with localcontext() as ctx:
        ctx.prec = 60
        total = sum((l["cantidad"] for l in cartera.get(par, [])), Decimal(0))
        return format(total.normalize(), "f")


def iniciar():
    ventana = tk.Tk()
    ventana.title("Mi cartera · Registro local")
    ventana.minsize(730, 560)
    cuerpo = ttk.Frame(ventana, padding=20)
    cuerpo.pack(fill="both", expand=True)
    ttk.Label(cuerpo, text="Mi cartera", font=("Helvetica", 24, "bold")).pack(anchor="w")
    ttk.Label(cuerpo, text="Registra operaciones ya realizadas. Solo se modifica tu archivo local.").pack(anchor="w")
    panel = ttk.Frame(cuerpo, padding=(0, 18))
    panel.pack(fill="x")
    campos = []
    for i, titulo in enumerate(["Movimiento", "Fecha", "Par", "Unidades", "Precio unitario (USDT)"]):
        ttk.Label(panel, text=titulo).grid(row=0, column=i, sticky="w", padx=3)
        entrada = (ttk.Combobox(panel, width=11, state="readonly", values=["Compra", "Venta"]) if i==0
                   else ttk.Combobox(panel, width=14) if i==2 else ttk.Entry(panel, width=16))
        entrada.grid(row=1, column=i, padx=3, pady=5, sticky="ew")
        panel.columnconfigure(i, weight=1)
        campos.append(entrada)
    tipo, fecha, par, cantidad, precio = campos
    tipo.set("Venta")
    fecha.insert(0, date.today().isoformat())
    ttk.Label(panel, text="AAAA-MM-DD · Usa coma o punto decimal, sin separadores de miles.").grid(
        row=2, column=0, columnspan=5, sticky="w")
    botones = ttk.Frame(cuerpo)
    botones.pack(fill="x", pady=(0, 12))
    aviso = tk.StringVar()
    ttk.Label(cuerpo, textvariable=aviso).pack(anchor="w")
    tabs = ttk.Notebook(cuerpo)
    tabs.pack(fill="both", expand=True, pady=8)

    def tabla(titulo, columnas):
        marco = ttk.Frame(tabs)
        tabs.add(marco, text=titulo)
        vista = ttk.Treeview(marco, columns=columnas, show="headings", height=10)
        for col in columnas:
            vista.heading(col, text=col)
            vista.column(col, width=130, anchor="center")
        scroll = ttk.Scrollbar(marco, command=vista.yview)
        vista.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        vista.pack(fill="both", expand=True)
        return vista

    posiciones = tabla("Saldos", ("Par", "Unidades", "Lotes restantes"))
    registros = tabla("Movimientos", ("Fecha", "Tipo", "Par", "Unidades", "Precio USDT"))
    ttk.Label(cuerpo, text="Las ventas parciales reducen todos los lotes proporcionalmente. "
              "El efectivo de las ventas queda fuera del saldo.").pack(anchor="w")
    libro = cargar()

    def refrescar():
        cartera = saldos(libro)
        par["values"] = sorted(cartera)
        for vista in [posiciones, registros]:
            vista.delete(*vista.get_children())
        for nombre in sorted(cartera):
            posiciones.insert("", "end", values=(nombre, unidades(cartera,nombre), len(cartera[nombre])))
        for m in reversed(libro["movimientos"]):
            registros.insert("", "end", values=[m[k] for k in ("fecha","tipo","par","unidades","precio")])
        deshacer.configure(state="normal" if libro["movimientos"] else "disabled")
        aviso.set(f'{len(cartera)} posiciones · {len(libro["movimientos"])} movimientos desde la activación del registro')

    def revisar(quitar=False):
        nonlocal libro
        try:
            lista = libro["movimientos"].copy()
            if quitar:
                m = lista.pop()
            else:
                m = movimiento(*(c.get() for c in campos))
                if m in lista and not messagebox.askyesno("Posible duplicado",
                        "Ya hay un movimiento idéntico. ¿Son dos operaciones distintas?", default="no"):
                    return
                lista.append(m)
            nuevo = dict(libro, movimientos=lista)
            nombre = m["par"]
            antes = unidades(saldos(libro), nombre)
            despues = unidades(saldos(nuevo), nombre)
            titulo = "Deshacer último registro" if quitar else "Guardar registro"
            detalle = (f"{m['fecha']}  ·  {m['tipo']}  ·  {nombre}\n"
                       f"{m['unidades']} unidades a {m['precio']} USDT cada una\n\n"
                       f"Saldo anterior: {antes}\nNuevo saldo: {despues}\n\n"
                       "Se guardará una copia cifrada antes del cambio.")
            if not messagebox.askyesno(titulo, detalle, default="no"):
                return
            guardar_cambio(libro, nuevo)
            libro = nuevo
            refrescar()
            tabs.select(0)
            cantidad.delete(0,"end")
            precio.delete(0,"end")
            aviso.set(f"Guardado · {nombre} · {despues} unidades")
        except (ValueError, OSError, InvalidToken) as error:
            messagebox.showerror("Cambio no guardado", str(error) or "Verifica el archivo cifrado y su clave.")

    def elegir(evento):
        if posiciones.selection():
            par.set(posiciones.item(posiciones.selection()[0], "values")[0])
    posiciones.bind("<<TreeviewSelect>>", elegir)
    ttk.Button(botones, text="Revisar y guardar…", command=revisar).pack(side="left")
    deshacer = ttk.Button(botones, text="Deshacer último registro…", command=lambda: revisar(True))
    deshacer.pack(side="right")
    refrescar()
    ventana.mainloop()


if __name__ == "__main__":
    iniciar()
