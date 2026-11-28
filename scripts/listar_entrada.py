"""Lista los ficheros de entrada/ e identifica los ficheros clave.

Uso:
    python scripts/listar_entrada.py [carpeta]   (por defecto: entrada)

Reconoce enunciado, apuntes y documentacion sin distinguir mayúsculas ni tildes.
"""

import os
import sys
import unicodedata

CLAVES = {"enunciado": "ENUNCIADO", "apuntes": "APUNTES", "documentacion": "DOCUMENTACIÓN"}


def normalizar(texto):
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return sin_tildes.lower()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    carpeta = sys.argv[1] if len(sys.argv) > 1 else "entrada"
    if not os.path.isdir(carpeta):
        print(f"ERROR: no existe la carpeta '{carpeta}'")
        sys.exit(2)
    encontrados = {}
    filas = []
    for raiz, _, ficheros in os.walk(carpeta):
        for f in sorted(ficheros):
            if f == ".gitkeep":
                continue
            ruta = os.path.join(raiz, f).replace("\\", "/")
            base = normalizar(os.path.splitext(f)[0])
            rol = CLAVES.get(base, "APOYO")
            if rol != "APOYO":
                encontrados.setdefault(rol, []).append(ruta)
            filas.append((rol, ruta, os.path.getsize(os.path.join(raiz, f))))
    if not filas:
        print("entrada/ está vacía")
        return
    print("ROL            TAMAÑO     RUTA")
    for rol, ruta, tam in filas:
        print(f"{rol:<14} {tam:>9}  {ruta}")
    print()
    for rol in CLAVES.values():
        rutas = encontrados.get(rol)
        print(f"{rol}: {', '.join(rutas) if rutas else 'NO ENCONTRADO'}")


if __name__ == "__main__":
    main()
