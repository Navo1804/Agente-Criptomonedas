import json
import unittest

import pandas as pd
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from hashlib import pbkdf2_hmac

from dashboard import generar_dashboard


def ejemplo():
    filas = [
        (fecha, ticker, valor)
        for fecha, total in [('2026-10-10', 900), ('2026-12-12', 1000), ('2026-12-19', 1200)]
        for ticker, valor in [('PRUEBA_A', total*.6), ('PRUEBA_B', total*.4), ('TOTAL', total)]
    ]
    df = pd.DataFrame(filas, columns=['fecha', 'ticker', 'valor_actual'])
    df.fecha = pd.to_datetime(df.fecha)
    df['precio_actual'] = df.valor_actual / 10
    df['invertido'] = 500.
    df['ganancia_usd'] = df.valor_actual - df.invertido
    df['ganancia_pct'] = df.ganancia_usd / 5
    resultados = {'PRUEBA_A': {
        'estado': {'cantidad': 10, 'precio_compra': 50},
        'posicion': {'lotes': [{'cantidad': 10, 'precio_compra': 50}]},
        'respuesta_gemini': 'Comentario privado <b>texto</b>',
    }}
    return generar_dashboard(df, 'Ejemplo privado <b>texto</b>', 'demo-01234567890', ['PRUEBA_C'], resultados=resultados)


class InformeTest(unittest.TestCase):
    def test_privacidad(self):
        archivo = ejemplo()
        self.assertNotIn(b'PRUEBA_', archivo)
        self.assertNotIn(b'Ejemplo privado', archivo)
        self.assertNotIn(b'demo-01234567890', archivo)
        self.assertNotEqual(archivo, ejemplo())
        self.assertTrue(archivo.startswith(b'PORT01'))
        paquete = archivo[6:]

        def abrir(clave):
            key = pbkdf2_hmac('sha256', clave, paquete[:16], 600000)
            return json.loads(AESGCM(key).decrypt(paquete[16:28], paquete[28:], None))

        with self.assertRaises(InvalidTag):
            abrir(b'incorrecta')
        resultado = abrir(b'demo-01234567890')
        self.assertEqual(len(resultado['registros']), 3)
        self.assertEqual(resultado['registros'][-1]['valor'], 1200)
        self.assertEqual(resultado['faltantes'], ['PRUEBA_C'])

        primero, _, ultimo = resultado['registros']
        self.assertNotIn('lotes', primero['activos'][0][2])
        ficha = ultimo['activos'][0][2]
        self.assertEqual(ficha['precio'], 72)
        self.assertEqual(ficha['lotes'], [[10, 50]])
        self.assertEqual(ficha['porcentaje'], 44)
        self.assertNotIn(b'Comentario privado', archivo)
