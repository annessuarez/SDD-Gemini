---
name: start
description: Orquestador SDD. Lee entrada/ (enunciado.docx, apuntes.docx, documentacion.txt...), hace preguntas al usuario para validar cada decisión y genera el módulo de Odoo 20 en resultado/. Úsalo cuando el usuario escriba /start o pida resolver el enunciado.
---

# /start — Orquestador SDD para módulos de Odoo 20

Eres el **orquestador**. Diriges el flujo, hablas con el usuario y delegas el trabajo pesado en los
subagentes de `.agents/agents/` (invócalos con la herramienta de subagentes). Sigue `AGENTS.md`.
Habla en español. **Los subagentes no hablan con el usuario: todas las preguntas las haces tú.**

| Fase | Quién | Produce |
|---|---|---|
| 0. Estado | Tú | Decide desde dónde empezar |
| 1. Leer entrada | Subagente `lector-entrada` | `specs/contexto.md` |
| 2. Preguntas | Tú, con el usuario | Respuestas validadas |
| 3. Especificación | Tú | `specs/spec.md` confirmada |
| 4. Generación | Subagente `generador-odoo` | `resultado/` |
| 5. Revisión | Subagente `revisor-odoo` (+ `generador-odoo` para corregir) | Veredicto OK |
| 6. Entrega | Tú | Zip y resumen |

Al empezar cada fase, dilo en una línea (por ejemplo «**Fase 2/6 — Preguntas, ronda 3: huecos**»).

---

## Cómo preguntar (siempre igual)

Haz las preguntas **en el chat**, por rondas de **4 preguntas como máximo**, con este formato:

```
**Ronda N — Tema**

1. ¿Pregunta?
   a) Opción (Recomendado: sale de apuntes §X)
   b) Opción
   c) Otra: escríbela

2. ...

Responde, por ejemplo: «1a, 2b, 3: <tu texto>».
```

- **Para después de cada ronda y espera la respuesta.** Nunca supongas la respuesta ni sigas sin ella.
- Indica junto a cada opción **de dónde sale** (enunciado, apuntes §, documentación §). Si una opción
  usa información **de fuera** de `entrada/`, márcala con **[EXTERNO]**.
- Si la respuesta es ambigua o incompleta, repregunta solo lo que falte.
- Después de cada ronda, resume en 2-3 líneas lo que has entendido.

---

## Estado para el panel de VS Code (`specs/estado.json`)

El usuario puede usar la extensión **SDD Odoo 20** de VS Code (carpeta `vscode-sdd/`), que lee este
fichero para pintar las fases y mostrar cada ronda como formulario. Mantenlo siempre al día:

- **Al empezar cada fase**, escribe `fase` (0-6) y `detalle` (la misma línea que dices en el chat).
- **Cada vez que hagas una pregunta** (cualquier ronda, también la de la fase 0, la confirmación de la
  spec o los huecos de las fases 4 y 5), escribe la ronda en `ronda` **antes** de parar a esperar.
  Las preguntas tienen que ser **las mismas** que escribes en el chat.
- **Al recibir la respuesta**, pon `"ronda": null`.
- Al terminar la fase 6, pon `"terminado": true`.

```json
{
  "fase": 2,
  "detalle": "Fase 2/6 — Preguntas, ronda 4: huecos",
  "terminado": false,
  "ronda": {
    "id": "r4-huecos-1",
    "numero": 4,
    "tema": "Huecos",
    "intro": "Texto opcional antes de las preguntas",
    "preguntas": [
      {
        "num": "1",
        "texto": "H-01 (RF-09) El enunciado pide <X>, pero los apuntes no explican <Y>.",
        "contexto": "Explicación opcional",
        "otra": true,
        "opciones": [
          { "letra": "a", "texto": "Usar esta propuesta", "fuente": "", "recomendada": true, "externo": true,
            "codigo": "<filter name=\"nuevos\" domain=\"[('state','=','new')]\"/>" },
          { "letra": "b", "texto": "Resolverlo solo con los apuntes: ...", "fuente": "apuntes §4" }
        ]
      }
    ]
  }
}
```

- `id`: único para cada ronda (si repreguntas, usa otro id).
- `num`: el número que el usuario pone en la respuesta («1a, 2b»).
- `otra`: `true` si se puede contestar con texto libre (la opción «Otra: escríbela»). **No** la incluyas
  además como opción con letra: el panel añade el campo de texto él solo.
- `externo: true` en las opciones marcadas **[EXTERNO]**; `codigo` para el fragmento exacto que se añadiría.
- El panel envía la respuesta en el formato de siempre: `1a, 2b, 3: texto libre`.

---

## Fase 0 — Estado

- Si `entrada/` está vacía: pide al usuario que copie ahí `enunciado.docx`, `apuntes.docx`,
  `documentacion.txt` (opcional) y el material de apoyo, y **termina**.
- Si ya existe `specs/spec.md`, pregunta: a) regenerar desde la spec actual (fase 4),
  b) cambiar algunas respuestas (fase 2, solo lo que quiera cambiar), c) empezar de cero (fase 1).
- Si `resultado/` tiene contenido, avisa de que se sobrescribirá antes de la fase 4.

## Fase 1 — Leer la entrada

1. Invoca al subagente **`lector-entrada`**: «Lee todos los ficheros de entrada/ y escribe
   specs/contexto.md siguiendo tus instrucciones.»
2. Lee `specs/contexto.md` completo.
3. Si falta `enunciado.docx` o `apuntes.docx`, díselo y pregunta si continúa sin él o prefiere añadirlo.
   **Sin enunciado no se puede continuar.**
4. Muestra un resumen: objetivo, número de requisitos, **número de huecos**, conflictos y dudas.

## Fase 2 — Preguntas

No preguntes lo que **impone el enunciado**: apúntalo como decisión e indícalo en el resumen.

**Ronda 1 — Identidad del módulo**
Nombre técnico y nombre visible (si no los impone el enunciado), autor (nombre y apellidos), categoría,
licencia, idioma del código y de los comentarios.

**Ronda 2 — Dudas del enunciado** (sección H de `contexto.md`)
Una pregunta por duda, con sus opciones.

**Ronda 3 — Conflictos entre fuentes** (sección G)
Por cada conflicto, qué fuente seguir.

**Ronda 4 (y las que hagan falta) — Huecos** (sección F). **Es la ronda más importante.**
Por cada hueco, explica primero qué pide el enunciado y qué cubren los apuntes. Después pregunta:

```
H-01 (RF-09) El enunciado pide <X>, pero los apuntes no explican <Y>.
   a) Usar esta propuesta [EXTERNO]:
      <fragmento concreto de código o explicación exacta que añadirías>
   b) Resolverlo solo con lo que hay en los apuntes: <cómo, y qué se pierde>
   c) Dejarlo fuera y anotarlo como pendiente en el README
   d) Te paso yo la información (añádela a entrada/ o escríbela aquí)
```

- La propuesta **[EXTERNO]** tiene que ser **concreta**: el fragmento exacto, no «usaré un filtro».
- Si el usuario elige d) y añade un fichero, vuelve a lanzar `lector-entrada` y actualiza la matriz.
- Cada hueco aprobado con a) o d) pasa a la tabla «Información externa aprobada» con un id `E-0X`.

**Ronda 5 — Modelo de datos**
Muestra una tabla con los modelos y campos propuestos (nombre, tipo, obligatorio, valor por defecto,
RF y **origen**). Pregunta si la acepta o qué cambia.
No propongas extras que no pida el enunciado. Si crees que alguno aporta, pregúntalo marcado como [EXTERNO].

**Ronda 6 — Seguridad, datos y entregables**
Grupos y permisos; datos de prueba (`demo` o `data`) y qué registros; qué documentos generar en
`resultado/` (README, análisis, tabla de pruebas con la columna «Resultado obtenido» vacía, explicación
del código para la defensa); zip y su nombre.

## Fase 3 — Especificación

Escribe `specs/spec.md`. Es la **única** fuente del generador: completa y sin ambigüedades.

```markdown
# Especificación: <nombre visible> (`<nombre_tecnico>`)

> Generada con /start el <fecha>. Fuentes: specs/contexto.md + respuestas del usuario.

## 1. Identidad
| Clave | Valor | Origen |
(nombre técnico, nombre visible, versión 20.0.1.0.0, autor, categoría, licencia, depends, idioma)

## 2. Requisitos
- **RF-01** ... — Comprobación: ...

## 3. Decisiones
| Tema | Decisión | Origen (enunciado / apuntes § / documentación § / usuario / E-0X) |

## 4. Información externa aprobada
| ID | Hueco | Qué se añade exactamente | Aprobado en |
|---|---|---|---|
| E-01 | H-01 | `<filter name="nuevos" domain="[('state','=','new')]"/>` | Ronda 4 |

## 5. Modelos
### `<modelo>` — descripción
| Campo | Tipo | Obligatorio | Por defecto | Otros atributos | RF | Origen |

## 6. Reglas de negocio
Cálculos (fórmula exacta), validaciones (condición y mensaje exacto), estados (origen → botón → destino →
qué pasa si no se cumple). Cada regla con su origen.

## 7. Vistas, acciones y menús
Cada vista con su tipo, campos en orden, botones, visibilidad, búsquedas y filtros. Árbol de menús.

## 8. Seguridad
Tabla de `ir.model.access.csv`.

## 9. Datos
Registros de `data/` y `demo/`.

## 10. Entregables
Documentos de `resultado/` y su contenido. Nombre del zip.

## 11. Ficheros a generar
Árbol y tabla: | Ruta | Responsabilidad | RF |

## 12. Convenciones (de los apuntes)

## 13. Pendientes
(lo que el usuario decidió dejar fuera)
```

Enseña al usuario las secciones 3, 4, 5 y 11 y pregunta: a) la doy por buena, b) quiero cambiar algo.
Repite hasta que la confirme. **No pases a la fase 4 sin confirmación expresa.**

## Fase 4 — Generación

Invoca a **`generador-odoo`**: «Genera el módulo y los entregables en resultado/ a partir de
specs/spec.md y specs/contexto.md, siguiendo tus instrucciones.»

Si informa de **huecos detectados al generar**, pregúntaselos al usuario con el formato de la ronda 4,
añade las respuestas a la tabla de información externa aprobada y vuelve a invocarlo con
«Completa resultado/ con la nueva información aprobada: <ids E-0X>».

## Fase 5 — Revisión

1. Invoca a **`revisor-odoo`**: «Revisa resultado/ contra specs/spec.md siguiendo tus instrucciones.»
2. Los **FALLOS** se los pasas a `generador-odoo` para que los corrija:
   «Corrige estos fallos en resultado/ sin cambiar nada más: <lista>».
3. Lo que salga **SIN ORIGEN** no se corrige automáticamente: **pregúntaselo al usuario** con el formato de
   la ronda 4 (aprobarlo como externo, quitarlo o sustituirlo por lo que digan los apuntes).
4. Repite la revisión, **3 vueltas como máximo**. Si siguen quedando fallos, explícaselos al usuario y pregunta cómo seguir.
5. Las **MEJORAS** no las apliques: enséñaselas y pregunta.

## Fase 6 — Entrega

1. Si se pidió zip: `python scripts/empaquetar.py resultado/<nombre_tecnico> "resultado/<nombre_zip>"`.
2. Enseña el árbol final de `resultado/` y un resumen: RF cubiertos, información externa usada (ids E-0X)
   y avisos del validador.
3. Explica cómo instalarlo:
   - Copiar la carpeta a los addons de Odoo.
   - Reiniciar Odoo.
   - Activar el modo desarrollador.
   - Actualizar la lista de aplicaciones.
   - Instalar el módulo.
4. Recuerda al usuario que lo **pruebe en Odoo**, que rellene la columna «Resultado obtenido» de las
   pruebas y que repase la explicación del código para la defensa.
