import unittest
import hashlib
import json
from phishguard import analizar

def huella(raw):
    return hashlib.sha256(raw).hexdigest()

class TestPhishguard(unittest.TestCase):

    def setUp(self):
        self.raw = json.dumps({
            "utc": "2026-12-14T05:00:00+00:00",
            "red_declarada": "sintetica",
            "metodo": "DNS",
            "host": "example.org",
            "duracion": 0.1,
            "resultado": {"estado": "OK"}
        }).encode()

    def test_integridad(self):
        r = analizar(self.raw, huella(self.raw))
        self.assertEqual(r["integridad"], "OK")

    def test_alteracion(self):
        with self.assertRaises(ValueError):
            analizar(self.raw+b"x", huella(self.raw))

    def test_duplicados(self):
        raw = self.raw+b"\n"+self.raw
        r = analizar(raw, huella(raw))
        self.assertEqual(r["duplicados"], 1)

    def test_esquema_invalido(self):
        raw = b"{}"
        with self.assertRaises(ValueError):
            analizar(raw, huella(raw))

    def test_politica(self):
        r = analizar(self.raw, huella(self.raw))
        self.assertFalse(r["publicacion"])
        self.assertFalse(r["accion_automatica"])
        self.assertTrue(r["revision_humana"])

    def test_no_atribucion(self):
        r = analizar(self.raw, huella(self.raw))
        self.assertEqual(
            r["causalidad"], "NO_DETERMINADA"
        )

if __name__ == "__main__":
    unittest.main()
