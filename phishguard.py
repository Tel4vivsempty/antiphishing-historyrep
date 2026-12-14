import argparse
import hashlib
import json
from pathlib import Path
from collections import Counter

VERSION = "0.1.0"

CAMPOS = {
    "utc", "red_declarada", "metodo",
    "host", "duracion", "resultado"
}

def analizar(raw, esperado):
    huella = hashlib.sha256(raw).hexdigest()

    if huella != esperado:
        raise ValueError("INTEGRIDAD_FALLIDA")

    registros = []
    huellas = set()

    for linea in raw.splitlines():
        r = json.loads(linea)

        if not isinstance(r, dict) or not CAMPOS <= r.keys():
            raise ValueError("REGISTRO_INVALIDO")

        for campo in ("metodo", "host", "red_declarada"):
            if not isinstance(r[campo], str):
                raise ValueError("CAMPO_INVALIDO")

        canon = json.dumps(
            r, sort_keys=True,
            separators=(",", ":")
        )

        huellas.add(hashlib.sha256(canon.encode()).hexdigest())
        registros.append(r)

    metodos = Counter(r["metodo"] for r in registros)

    return {
        "ecosistema": "TEL4VIVsempty",
        "herramienta": "PHISHGUARD",
        "version": VERSION,
        "sha256": huella,
        "integridad": "OK",
        "registros": len(registros),
        "registros_unicos": len(huellas),
        "duplicados": len(registros)-len(huellas),
        "metodos": dict(metodos),
        "destinos": len({r["host"] for r in registros}),
        "redes_declaradas": len({
            r["red_declarada"] for r in registros
        }),
        "causalidad": "NO_DETERMINADA",
        "revision_humana": True,
        "accion_automatica": False,
        "publicacion": False
    }

def main():
    p = argparse.ArgumentParser(
        description="TEL4VIVsempty | PHISHGUARD"
    )
    p.add_argument("--version", action="version", version=VERSION)
    p.add_argument("archivo", type=Path)
    p.add_argument("--sha256", required=True)
    args = p.parse_args()

    try:
        resultado = analizar(
            args.archivo.read_bytes(),
            args.sha256.lower()
        )
    except (ValueError, OSError) as error:
        p.exit(1, f"ERROR: {error}\n")

    print(json.dumps(resultado, indent=2))

if __name__ == "__main__":
    main()
