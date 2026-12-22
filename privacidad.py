import io
import os
import secrets
import tempfile
from pathlib import Path

from cryptography.fernet import Fernet
from pypdf import PdfReader, PdfWriter

PRIVADO = Path(__file__).resolve().parent / "privado"


def guardar(ruta, datos):
    with tempfile.NamedTemporaryFile(dir=ruta.parent, delete=False) as f:
        f.write(datos)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, ruta)


def caja():
    return Fernet((PRIVADO / "clave.local").read_bytes())


def leer(nombre):
    return caja().decrypt((PRIVADO / nombre).read_bytes())


def escribir(nombre, datos):
    guardar(PRIVADO / nombre, caja().encrypt(datos))


def proteger(pdf):
    clave = (PRIVADO / "clave-pdf.txt").read_text().strip()
    if len(clave) < 16:
        raise ValueError("Falta una contraseña segura para el PDF")
    salida = io.BytesIO()
    pdf.seek(0)
    writer = PdfWriter(clone_from=PdfReader(pdf))
    writer.encrypt(clave, secrets.token_urlsafe(32), algorithm="AES-256")
    writer.write(salida)
    reader = PdfReader(salida)
    if not reader.is_encrypted or reader.decrypt("") or not reader.decrypt(clave) or not reader.pages:
        raise ValueError("No se pudo verificar el cifrado")
    return salida.getvalue()
