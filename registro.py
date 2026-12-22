"""Libro local de operaciones ya efectuadas. Sin conexiones externas."""
import fcntl
import json
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, localcontext

import privacidad

ARCHIVO = "cartera.enc"


def cantidad(texto):
    s = str(texto).strip().replace(",", ".")
    if not re.fullmatch(r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)", s):
        raise ValueError("Usa números sin separadores de miles.")
    try:
        n = Decimal(s)
    except InvalidOperation:
        raise ValueError("Número no válido.") from None
    if n <= 0 or n.adjusted() > 20 or n.as_tuple().exponent < -18:
        raise ValueError("Usa un número positivo de hasta 18 decimales.")
    return format(n, "f")


def cargar():
    datos = json.loads(privacidad.leer(ARCHIVO), parse_float=str)
    if "version" not in datos:
        return {"version": 2, "inicial": datos, "movimientos": []}
    if datos["version"] != 2:
        raise ValueError("Versión de cartera desconocida.")
    return datos


def movimiento(tipo, fecha, par, unidades, precio):
    par = par.strip().upper()
    if not re.fullmatch(r"[A-Z0-9]{1,24}USDT", par):
        raise ValueError("Introduce el símbolo completo terminado en USDT.")
    try:
        dia = date.fromisoformat(fecha.strip())
    except ValueError:
        raise ValueError("Usa una fecha válida en formato AAAA-MM-DD.") from None
    if dia > date.today():
        raise ValueError("La fecha no puede ser futura.")
    if tipo not in ("Compra", "Venta"):
        raise ValueError("Tipo de registro no válido.")
    return dict(tipo=tipo, fecha=dia.isoformat(), par=par, unidades=cantidad(unidades),
                precio=cantidad(precio))


def saldos(libro):
    # Se conserva el registro inicial. Las correcciones se recalculan desde él.
    with localcontext() as ctx:
        ctx.prec = 60
        cartera = {
            par: [dict(cantidad=Decimal(str(l["cantidad"])),
                       precio_compra=Decimal(str(l["precio_compra"]))) for l in lotes]
            for par, lotes in libro["inicial"].items()
        }
        for m in sorted(libro["movimientos"], key=lambda m: m["fecha"]):
            par, n = m["par"], Decimal(m["unidades"])
            if m["tipo"] == "Compra":
                cartera.setdefault(par, []).append(dict(cantidad=n, precio_compra=Decimal(m["precio"])))
                continue
            lotes = cartera.get(par, [])
            total = sum(l["cantidad"] for l in lotes)
            if n > total:
                raise ValueError(f"Saldo insuficiente de {par} el {m['fecha']}. Disponible: {total:f}")
            if n == total:
                del cartera[par]
                continue
            resto = total - n
            for l in lotes[:-1]:
                l["cantidad"] = l["cantidad"] * (total - n) / total
                resto -= l["cantidad"]
            lotes[-1]["cantidad"] = resto
        return cartera


def cartera_actual():
    return {par: [{k: float(v) for k, v in lote.items()} for lote in lotes]
            for par, lotes in saldos(cargar()).items()}


def guardar_cambio(anterior, nuevo):
    saldos(nuevo)
    ruta = privacidad.PRIVADO
    with (ruta / "registro.lock").open("a") as bloqueo:
        fcntl.flock(bloqueo, fcntl.LOCK_EX)
        if cargar() != anterior:
            raise ValueError("La cartera cambió en otra ventana. Vuelve a abrir el administrador.")
        copia = ruta / "respaldos"
        copia.mkdir(mode=0o700, exist_ok=True)
        nombre = datetime.now().strftime("%Y%m%d-%H%M%S-%f.enc")
        original = (ruta / ARCHIVO).read_bytes()
        privacidad.guardar(copia / nombre, original)
        if (copia / nombre).read_bytes() != original:
            raise OSError("No se pudo verificar el respaldo.")
        privacidad.escribir(ARCHIVO, json.dumps(nuevo, allow_nan=False).encode())
