"""Validación estática de un módulo de Odoo (sin necesidad de tener Odoo instalado).

Uso:
    python scripts/validar_modulo.py resultado/mi_modulo --odoo 20

Comprueba:
- __manifest__.py: se puede leer, claves básicas, versión, ficheros de `data`/`demo` que existen.
- Python: todos los .py compilan; los módulos de models/ se importan en __init__.py.
- XML: todos se pueden parsear, raíz <odoo>, ids duplicados, refs internas que no existen,
  sintaxis antigua (`attrs`, `states`, `<tree>`).
- Seguridad: cabecera de ir.model.access.csv y una regla por cada modelo nuevo (_name).
- Ficheros XML/CSV que no aparecen en el manifiesto.

Sale con código 1 si hay ERRORES. Los AVISOS no hacen fallar.
"""

import ast
import csv
import os
import re
import sys
import xml.etree.ElementTree as ET

CABECERA_ACCESS = [
    "id", "name", "model_id:id", "group_id:id",
    "perm_read", "perm_write", "perm_create", "perm_unlink",
]
ATRIBUTOS_REF = ("ref", "action", "parent", "inherit_id", "groups", "menu", "model_id")


class Informe:
    def __init__(self):
        self.errores = []
        self.avisos = []
        self.ok = []

    def error(self, msg):
        self.errores.append(msg)

    def aviso(self, msg):
        self.avisos.append(msg)

    def bien(self, msg):
        self.ok.append(msg)


def rel(ruta, base):
    return os.path.relpath(ruta, base).replace("\\", "/")


def leer_manifiesto(mod, inf, odoo):
    ruta = os.path.join(mod, "__manifest__.py")
    if not os.path.isfile(ruta):
        inf.error("No existe __manifest__.py")
        return {}
    try:
        with open(ruta, encoding="utf-8") as f:
            man = ast.literal_eval(f.read())
    except (SyntaxError, ValueError) as e:
        inf.error(f"__manifest__.py no es un diccionario Python válido: {e}")
        return {}
    if not isinstance(man, dict):
        inf.error("__manifest__.py no contiene un diccionario")
        return {}

    for clave in ("name", "version", "depends", "data", "license"):
        if clave not in man:
            (inf.error if clave in ("name", "depends") else inf.aviso)(
                f"__manifest__.py: falta la clave '{clave}'"
            )
    version = str(man.get("version", ""))
    if odoo and version and not version.startswith(f"{odoo}.0."):
        inf.error(f"__manifest__.py: versión '{version}' no empieza por '{odoo}.0.' (Odoo {odoo})")
    if man.get("installable") is False:
        inf.error("__manifest__.py: installable = False")

    for clave in ("data", "demo"):
        for fichero in man.get(clave, []) or []:
            if not os.path.isfile(os.path.join(mod, fichero)):
                inf.error(f"__manifest__.py[{clave}]: no existe el fichero '{fichero}'")

    data = man.get("data", []) or []
    seg = [i for i, f in enumerate(data) if f.startswith("security/")]
    vistas = [i for i, f in enumerate(data) if f.startswith("views/")]
    if seg and vistas and min(vistas) < min(seg):
        inf.aviso("__manifest__.py: los ficheros de security/ deberían cargarse antes que las vistas")
    inf.bien(f"Manifiesto leído: {man.get('name')} {version}")
    return man


def revisar_python(mod, inf):
    modelos = {}  # _name -> fichero
    heredados = set()
    for raiz, _, ficheros in os.walk(mod):
        for f in ficheros:
            if not f.endswith(".py"):
                continue
            ruta = os.path.join(raiz, f)
            with open(ruta, encoding="utf-8") as fh:
                codigo = fh.read()
            try:
                arbol = ast.parse(codigo, filename=ruta)
            except SyntaxError as e:
                inf.error(f"{rel(ruta, mod)}:{e.lineno}: error de sintaxis Python: {e.msg}")
                continue
            for nodo in ast.walk(arbol):
                if isinstance(nodo, ast.ClassDef):
                    for asig in nodo.body:
                        if isinstance(asig, ast.Assign) and len(asig.targets) == 1:
                            nombre = getattr(asig.targets[0], "id", None)
                            if nombre == "_name" and isinstance(asig.value, ast.Constant):
                                modelos[asig.value.value] = rel(ruta, mod)
                            if nombre == "_inherit" and isinstance(asig.value, ast.Constant):
                                heredados.add(asig.value.value)
            if "attrs" in codigo and "fields." in codigo and re.search(r"\battrs\s*=", codigo):
                inf.aviso(f"{rel(ruta, mod)}: usa 'attrs', que no existe desde Odoo 17")

    # __init__.py importan los submódulos
    for paquete in ("", "models", "wizard", "controllers", "report"):
        carpeta = os.path.join(mod, paquete)
        if not os.path.isdir(carpeta):
            continue
        init = os.path.join(carpeta, "__init__.py")
        pys = [f[:-3] for f in os.listdir(carpeta) if f.endswith(".py") and f != "__init__.py"
               and f != "__manifest__.py"]
        subpaquetes = [d for d in os.listdir(carpeta)
                       if os.path.isfile(os.path.join(carpeta, d, "__init__.py"))]
        if not (pys or subpaquetes):
            continue
        if not os.path.isfile(init):
            inf.error(f"{paquete or '.'}/__init__.py no existe")
            continue
        with open(init, encoding="utf-8") as fh:
            contenido = fh.read()
        for nombre in pys + subpaquetes:
            if not re.search(rf"\bimport\b[^\n]*\b{re.escape(nombre)}\b", contenido):
                inf.error(f"{rel(init, mod)} no importa '{nombre}'")
    inf.bien(f"Modelos nuevos encontrados: {', '.join(sorted(modelos)) or 'ninguno'}")
    return modelos


def revisar_xml(mod, inf, nombre_mod, modelos):
    # Ids que Odoo crea automáticamente para cada modelo nuevo (model_x_y)
    automaticos = {"model_" + m.replace(".", "_") for m in modelos}
    ids = {}
    refs = []
    for raiz, _, ficheros in os.walk(mod):
        for f in ficheros:
            if not f.endswith(".xml"):
                continue
            ruta = os.path.join(raiz, f)
            r = rel(ruta, mod)
            try:
                arbol = ET.parse(ruta)
            except ET.ParseError as e:
                inf.error(f"{r}: XML mal formado: {e}")
                continue
            raiz_xml = arbol.getroot()
            if raiz_xml.tag != "odoo" and "static" not in r:
                inf.aviso(f"{r}: la raíz es <{raiz_xml.tag}> y no <odoo>")
            for el in raiz_xml.iter():
                xid = el.get("id")
                if xid and el.tag in ("record", "menuitem", "template", "report", "act_window"):
                    if xid in ids:
                        inf.error(f"{r}: id XML duplicado '{xid}' (también en {ids[xid]})")
                    ids[xid] = r
                if el.tag == "tree":
                    inf.aviso(f"{r}: usa <tree>; desde Odoo 18 las listas son <list>")
                if el.get("attrs") is not None:
                    inf.error(f"{r}: atributo 'attrs' (eliminado en Odoo 17); usa invisible/readonly/required")
                if el.get("states") is not None and el.tag in ("button", "field"):
                    inf.error(f"{r}: atributo 'states' (eliminado en Odoo 17); usa invisible=\"state != '...'\"")
                if el.tag == "field" and el.get("name") == "view_mode" and el.text and "tree" in el.text:
                    inf.aviso(f"{r}: view_mode contiene 'tree'; desde Odoo 18 es 'list'")
                for atr in ATRIBUTOS_REF:
                    valor = el.get(atr)
                    if valor and atr == "groups":
                        refs.extend((g.strip().lstrip("!"), r) for g in valor.split(","))
                    elif valor and atr != "model_id":
                        refs.append((valor, r))
                if el.tag == "field" and el.get("ref"):
                    refs.append((el.get("ref"), r))
                if el.tag == "field" and el.get("eval"):
                    for m in re.finditer(r"ref\(['\"]([\w.]+)['\"]\)", el.get("eval")):
                        refs.append((m.group(1), r))

    for ref, r in refs:
        if "." in ref:
            prefijo, local = ref.split(".", 1)
            if prefijo != nombre_mod:
                continue  # referencia a otro módulo: no se puede comprobar aquí
            ref = local
        if ref not in ids and ref not in automaticos:
            inf.error(f"{r}: referencia a '{ref}', que no está definido en el módulo")
    inf.bien(f"Ids XML definidos: {len(ids)}")
    return ids


def revisar_seguridad(mod, inf, modelos, man):
    ruta = os.path.join(mod, "security", "ir.model.access.csv")
    if not modelos:
        return
    if not os.path.isfile(ruta):
        inf.error("No existe security/ir.model.access.csv y hay modelos nuevos")
        return
    if "security/ir.model.access.csv" not in (man.get("data") or []):
        inf.error("security/ir.model.access.csv no está en 'data' del manifiesto")
    with open(ruta, encoding="utf-8", newline="") as f:
        filas = list(csv.reader(f))
    if not filas or [c.strip() for c in filas[0]] != CABECERA_ACCESS:
        inf.error("ir.model.access.csv: cabecera incorrecta. Debe ser: " + ",".join(CABECERA_ACCESS))
        return
    con_regla = set()
    for n, fila in enumerate(filas[1:], start=2):
        if not any(c.strip() for c in fila):
            continue
        if len(fila) != len(CABECERA_ACCESS):
            inf.error(f"ir.model.access.csv:{n}: tiene {len(fila)} columnas y deben ser 8")
            continue
        con_regla.add(fila[2].strip().split(".")[-1])
        for permiso in fila[4:]:
            if permiso.strip() not in ("0", "1"):
                inf.error(f"ir.model.access.csv:{n}: los permisos deben ser 0 o 1")
                break
    for modelo, fichero in modelos.items():
        esperado = "model_" + modelo.replace(".", "_")
        if esperado not in con_regla:
            inf.error(f"ir.model.access.csv: falta la regla para '{modelo}' (model_id:id = {esperado})")


def revisar_no_declarados(mod, inf, man):
    declarados = set((man.get("data") or []) + (man.get("demo") or []))
    for raiz, _, ficheros in os.walk(mod):
        if "static" in rel(raiz, mod).split("/"):
            continue
        for f in ficheros:
            if f.endswith((".xml", ".csv")):
                r = rel(os.path.join(raiz, f), mod)
                if r not in declarados:
                    inf.aviso(f"{r} no aparece en 'data' ni en 'demo' del manifiesto (no se cargará)")


def main():
    args = sys.argv[1:]
    odoo = None
    if "--odoo" in args:
        i = args.index("--odoo")
        odoo = args[i + 1] if i + 1 < len(args) else None
        del args[i : i + 2]
    if len(args) != 1 or not os.path.isdir(args[0]):
        print("Uso: python scripts/validar_modulo.py <carpeta_del_modulo> [--odoo 20]", file=sys.stderr)
        sys.exit(2)

    sys.stdout.reconfigure(encoding="utf-8")
    mod = os.path.normpath(args[0])
    nombre = os.path.basename(mod)
    inf = Informe()

    if not re.fullmatch(r"[a-z][a-z0-9_]*", nombre):
        inf.error(f"Nombre técnico '{nombre}': solo minúsculas, números y guiones bajos")
    man = leer_manifiesto(mod, inf, odoo)
    modelos = revisar_python(mod, inf)
    revisar_xml(mod, inf, nombre, modelos)
    revisar_seguridad(mod, inf, modelos, man)
    revisar_no_declarados(mod, inf, man)

    print(f"== Validación de '{nombre}' ==")
    for m in inf.ok:
        print(f"  OK     {m}")
    for m in inf.avisos:
        print(f"  AVISO  {m}")
    for m in inf.errores:
        print(f"  ERROR  {m}")
    print(f"\nResultado: {len(inf.errores)} error(es), {len(inf.avisos)} aviso(s)")
    sys.exit(1 if inf.errores else 0)


if __name__ == "__main__":
    main()
