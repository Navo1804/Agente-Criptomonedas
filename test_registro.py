import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from cryptography.fernet import Fernet

import privacidad
from registro import cargar, guardar_cambio, cartera_actual, movimiento, saldos


class RegistroTest(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.dir = Path(temporal.name)
        parche = patch.object(privacidad, "PRIVADO", self.dir)
        parche.start()
        self.addCleanup(parche.stop)
        (self.dir / 'clave.local').write_bytes(Fernet.generate_key())
        datos = {'TESTUSDT': [{'precio_compra': 2, 'cantidad': 1},
                              {'precio_compra': 5, 'cantidad': 2}]}
        privacidad.escribir('cartera.enc', json.dumps(datos).encode())
        self.libro = cargar()

    def mov(self, tipo, n, fecha='2025-01-02'):
        return movimiento(tipo,fecha,'testusdt',n,'2,15')

    def test_parcial_respaldo_y_deshacer(self):
        original = (self.dir/'cartera.enc').read_bytes()
        nuevo = dict(self.libro,movimientos=[self.mov('Venta','1,5')])
        guardar_cambio(self.libro,nuevo)
        self.assertEqual(next((self.dir/'respaldos').iterdir()).read_bytes(),original)
        self.assertEqual(cargar(),nuevo)
        self.assertEqual([l['cantidad'] for l in cartera_actual()['TESTUSDT']],[.5,1])
        with self.assertRaises(ValueError):
            guardar_cambio(self.libro,nuevo)
        guardar_cambio(nuevo,self.libro)
        self.assertEqual(cargar(),self.libro)

    def test_fechas_y_cierre(self):
        self.libro['movimientos']=[self.mov('Venta','4'), self.mov('Compra','1','2025-01-01')]
        self.assertEqual(saldos(self.libro),{})
        self.libro['movimientos'].append(self.mov('Compra','0.02'))
        self.assertEqual(len(saldos(self.libro)['TESTUSDT']),1)

    def test_limites(self):
        for invalido in ['-1','0','NaN','1,2.3']:
            with self.assertRaises(ValueError):
                self.mov('Venta',invalido)
        with self.assertRaises(ValueError):
            guardar_cambio(self.libro,dict(self.libro,movimientos=[self.mov('Venta','4')]))
        self.assertEqual(cargar(),self.libro)
