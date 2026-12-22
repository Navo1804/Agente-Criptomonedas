"""Paquete binario para el visor local de informes."""
import json
import math
import secrets

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


def _estadisticas(fila):
    campos = {"precio": "precio_actual", "coste": "invertido",
              "resultado": "ganancia_usd", "porcentaje": "ganancia_pct"}
    valores = {}
    for nombre, columna in campos.items():
        valor = getattr(fila, columna, None)
        if valor is not None and math.isfinite(float(valor)):
            valores[nombre] = float(valor)
    return valores


def generar_dashboard(historial, resumen, clave, faltantes=(), *, resultados=None):
    if len(clave) < 16:
        raise ValueError("Contraseña demasiado corta")
    registros = []
    activos = []
    for fila in historial.itertuples():
        if fila.ticker == "TOTAL":
            registros.append({
                "fecha": fila.fecha.isoformat(timespec="minutes"),
                "valor": round(float(fila.valor_actual), 2),
                "estadisticas": _estadisticas(fila),
                "activos": sorted(activos, key=lambda par: -par[1]),
            })
            activos = []
        else:
            activos.append([fila.ticker, float(fila.valor_actual), _estadisticas(fila)])
    if not registros or activos:
        raise ValueError("Historial incompleto")
    # Los lotes y comentarios solo corresponden al informe recién generado.
    for nombre, _, ficha in registros[-1]["activos"]:
        if resultados and nombre in resultados:
            par = resultados[nombre]
            ficha.update(
                cantidad=float(par["estado"]["cantidad"]),
                promedio=float(par["estado"]["precio_compra"]),
                lotes=[[float(x["cantidad"]), float(x["precio_compra"])]
                       for x in par["posicion"]["lotes"]],
                comentario=par.get("respuesta_gemini") or "",
            )
    datos = json.dumps(dict(registros=registros, resumen=resumen, faltantes=list(faltantes)),
                       allow_nan=False, ensure_ascii=False).encode()
    sal, nonce = secrets.token_bytes(16), secrets.token_bytes(12)
    llave = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=sal,
                      iterations=600_000).derive(clave.encode())
    paquete = sal + nonce + AESGCM(llave).encrypt(nonce, datos, None)
    return b"PORT01" + paquete
