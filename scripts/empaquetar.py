"""Comprime un módulo de Odoo en un .zip con la carpeta del módulo en la raíz.

Uso:
    python scripts/empaquetar.py resultado/mi_modulo resultado/Apellidos_Nombre_Modulo.zip

Excluye __pycache__, *.pyc y ficheros ocultos.
"""

import os
import sys
import zipfile


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 3 or not os.path.isdir(sys.argv[1]):
        print("Uso: python scripts/empaquetar.py <carpeta_del_modulo> <destino.zip>", file=sys.stderr)
        sys.exit(2)
    origen = os.path.normpath(sys.argv[1])
    destino = sys.argv[2] if sys.argv[2].endswith(".zip") else sys.argv[2] + ".zip"
    base = os.path.dirname(origen)
    n = 0
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        for raiz, dirs, ficheros in os.walk(origen):
            dirs[:] = [d for d in dirs if d != "__pycache__" and not d.startswith(".")]
            for f in ficheros:
                if f.endswith(".pyc") or f.startswith("."):
                    continue
                ruta = os.path.join(raiz, f)
                z.write(ruta, os.path.relpath(ruta, base))
                n += 1
    print(f"Creado {destino} con {n} fichero(s).")


if __name__ == "__main__":
    main()
