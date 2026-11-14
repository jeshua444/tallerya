# Bitácora de uso de IA

Proyecto: TallerYa – sistema de órdenes de servicio para un taller de motos
Estudiante: Jeshua Bejarano Perdomo
Funcionalidad: HU-06 Generar la cuenta de cobro de una orden (semana 5) y su revisión de código y seguridad (semana 6)
Asistente usado: Claude (Anthropic), modo agente (lee archivos, ejecuta `pytest` y hace commits)

## Entradas

### Entrada 1

- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** «Con el documento de requisitos de la semana 3 (adjunto), elige una historia Must pequeña, que quepa en una función principal con casos límite, y escribe su contrato para el README.» El asistente propuso la HU-06 (cuenta de cobro) con la firma `generar_cuenta_cobro(codigo_orden: str, items: list[ItemOrden]) -> CuentaCobro`.
- **Decisión:** Aceptada
- **Por qué:** La HU-06 es Must en la sección 6 del documento de requisitos y responde al dolor principal del cliente (N-04, cobros olvidados). Además, su criterio trae cifras concretas que sirven de prueba directa ($158.000 + $45.000 = $203.000). Las otras Must dependen de estados, usuarios o persistencia; esta es un cálculo puro.
- **Verificación:** Comparé el contrato con los dos escenarios de la HU-06. El mensaje de error es el mismo texto del escenario 2 y los valores de OS-0101 coinciden con HU-04 (kit $140.000, bujía $18.000, mano de obra $45.000). Para el ítem con cantidad 0 usé el mismo mensaje de HU-05 («La cantidad debe ser mayor que cero»).
- **Commit relacionado:** `e9ac41d` Pruebas de la cuenta de cobro HU-06 (en rojo)

### Entrada 2

- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** «Escribe al menos 5 pruebas con pytest a partir del contrato, antes de la implementación: 2 normales, 2 de límite y 1 de error del criterio.» El asistente escribió las pruebas, pero en la primera ejecución `pytest` se detenía con `ModuleNotFoundError: No module named 'tallerya.cuenta_cobro'`: era un solo error de recolección y ninguna prueba se ejecutaba.
- **Decisión:** Aceptada con cambios
- **Por qué:** Un error de importación no deja ver qué comportamiento falta. Pedí agregar un esqueleto del módulo con las clases y la firma del contrato, donde `generar_cuenta_cobro` lanza `NotImplementedError`, para que cada prueba falle por separado. También quedaron más pruebas de las mínimas: 3 normales, 4 de límite y 5 de error (una de ellas parametrizada con 5 códigos).
- **Verificación:** `pytest` en el commit en rojo da `16 failed`, todas por `NotImplementedError` y no por errores de sintaxis o importación.
- **Commit relacionado:** `e9ac41d` Pruebas de la cuenta de cobro HU-06 (en rojo)

### Entrada 3

- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** Al definir los supuestos del contrato, se consideró manejar `valor_unitario` y los subtotales como `float`, por ser lo más directo en Python.
- **Decisión:** Rechazada
- **Por qué:** Es dinero, y `float` acumula errores de redondeo (por ejemplo, `0.1 + 0.2 != 0.3`). En pesos colombianos el taller no cobra centavos, así que `int` representa los valores de forma exacta y no agrega dependencias. Así se respeta la decisión de usar solo la librería estándar.
- **Verificación:** El contrato del README dice «pesos colombianos enteros (int)». Todas las pruebas comparan con enteros exactos (`203_000`, `65_000`) y pasan.
- **Commit relacionado:** `e9ac41d` Pruebas de la cuenta de cobro HU-06 (en rojo)

### Entrada 4

- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** Se consideró que, si un ítem venía con cantidad 0, la función lo ignorara en silencio y siguiera calculando el total con los demás ítems, «para no romper la cuenta de cobro».
- **Decisión:** Rechazada
- **Por qué:** Contradice el escenario 2 de HU-05, que dice que una cantidad 0 es inválida y debe mostrar «La cantidad debe ser mayor que cero». Ignorarla escondería un dato mal registrado justo en la funcionalidad que existe para que no se pierda plata (N-04). Prefiero que falle con un mensaje claro.
- **Verificación:** La prueba `test_item_con_cantidad_cero_lanza_error_de_cantidad` exige `ItemInvalidoError` con ese mensaje, y pasa.
- **Commit relacionado:** `4297530` Implementación de la cuenta de cobro HU-06 (pruebas en verde)

### Entrada 5

- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** «Implementa `generar_cuenta_cobro` en `src/tallerya/cuenta_cobro.py` para que pasen las pruebas de `tests/test_cuenta_cobro.py`, siguiendo el contrato del README. No modifiques las pruebas.» La primera versión validaba el código con `re.match(r"OS-\d{4}", codigo_orden)`.
- **Decisión:** Aceptada con cambios
- **Por qué:** `re.match` solo revisa el inicio del texto, así que aceptaba «OS-01011» (5 dígitos), lo cual no cumple el formato `OS-0000` del contrato. Lo cambié por `re.fullmatch`, que exige que todo el texto cumpla el patrón. El resto de la implementación (validar, crear una línea por ítem y sumar) se aceptó.
- **Verificación:** Antes del cambio: `1 failed, 15 passed`, falló `test_codigo_de_orden_con_formato_invalido_lanza_error[OS-01011]`. Después: `16 passed`. Con `git diff HEAD -- tests` confirmé que no se tocó ninguna prueba.
- **Commit relacionado:** `4297530` Implementación de la cuenta de cobro HU-06 (pruebas en verde)

### Entrada 6

- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** «Con las pruebas en verde, refactoriza `cuenta_cobro.py`: elimina valores mágicos, divide la función larga y quita la duplicación, sin cambiar el comportamiento ni las pruebas.» El asistente creó las constantes `TIPO_*`, `TIPOS_VALIDOS`, `MSG_*` y `PATRON_CODIGO_ORDEN`. También extrajo `_validar_codigo_orden`, `_validar_item`, `_crear_linea` y `_sumar_subtotales`, y reemplazó los dos ciclos casi iguales de suma por `sum(...)` con un filtro por tipo.
- **Decisión:** Aceptada
- **Por qué:** La función principal pasó de unas 40 líneas a unas 10 que se leen como los pasos del contrato. Los textos `"repuesto"` y `"mano_obra"` ya no se repiten en varios lugares, donde un error de escritura no lo atraparía nadie. Leí cada función auxiliar y puedo explicar qué hace cada línea.
- **Verificación:** `pytest` da `16 passed` antes y después. `git diff --quiet HEAD -- tests` confirma que las pruebas no cambiaron.
- **Commit relacionado:** `f56e584` Refactor de la cuenta de cobro HU-06 (mismo comportamiento)

### Entrada 7

- **Fecha:** 2026-11-07
- **Prompt o sugerencia:** Se consideró sumar el IVA (19 %) al total de la cuenta de cobro.
- **Decisión:** Rechazada
- **Por qué:** La HU-06 pide el total de repuestos y mano de obra ($203.000 para OS-0101), no un total con impuestos. La facturación electrónica ante la DIAN está fuera del alcance (sección 1 del documento de requisitos) y aparece como pregunta pendiente en la sección 8. Agregar IVA rompería el escenario 1 e inventaría un requisito sin cita del cliente.
- **Verificación:** El README lo deja como supuesto («el total no incluye impuestos») y la prueba del escenario 1 exige `total == 203_000`.
- **Commit relacionado:** `e9ac41d` Pruebas de la cuenta de cobro HU-06 (en rojo)

## Entradas de la semana 6

### Entrada 8

- **Fecha:** 2026-11-14
- **Prompt o sugerencia:** Segunda revisión con IA. Con el prompt de revisión de la semana: «Revisa `src/tallerya/cuenta_cobro.py` y `tests/test_cuenta_cobro.py` con estos criterios: corrección frente al contrato del README, validación de entradas, manejo de errores, legibilidad y seguridad (OWASP). Devuelve una tabla con archivo, línea, problema, severidad y corrección sugerida. Separa los problemas seguros, que puedas demostrar con una entrada concreta, de las sospechas.» La IA devolvió 4 problemas seguros (`\d` acepta dígitos Unicode, cantidad y valor aceptan `float` y `bool`, falta validar la descripción, y un código que no es `str` lanza `TypeError`) y 5 sospechas (ReDoS, modificación de la lista recibida, desbordamiento, `items=None` y falta de control de acceso).
- **Decisión:** Aceptada con cambios
- **Por qué:** Acepté los 4 seguros porque los reproduje con una entrada concreta. Clasifiqué las 5 sospechas como falsos positivos: el regex no tiene repeticiones anidadas, la función no modifica la lista (hay una prueba), `int` no se desborda en Python, `None` da el error correcto y la función no tiene usuarios. La IA no vio dos problemas fuera de los `.py`: el rango vulnerable de pytest (pip-audit) y el `.gitignore` que bloqueaba `.env.example`.
- **Verificación:** Un script de reproducción mostró cada entrada aceptada antes de la corrección (por ejemplo, cantidad 0.5 daba total 9000.0) y rechazada después. La clasificación está en la sección 3 de `revision_seguridad.md`.
- **Commit relacionado:** `52a746c` Informe revision_seguridad.md de la semana 6

### Entrada 9

- **Fecha:** 2026-11-14
- **Prompt o sugerencia:** Corrección de H-02. La IA propuso validar que `cantidad` y `valor_unitario` sean `int` antes de compararlos con el mínimo, y excluir `bool` aparte, porque `isinstance(True, int)` es `True` en Python.
- **Decisión:** Aceptada
- **Por qué:** Es dinero. Con cantidad 0.5 el taller cobraba media bujía, y con `float` volvían los errores de redondeo que la semana 5 había evitado al decidir usar `int` (entrada 3). Sin excluir `bool`, `True` se cobraba como 1 sin que nadie lo notara.
- **Verificación:** Primero escribí 10 pruebas de abuso y comprobé que fallaban (`10 failed, 18 passed`). Después de la corrección: `28 passed`. `ruff check .` quedó sin avisos.
- **Commit relacionado:** `c35f6bb` Corrige H-02: cantidad y valor unitario deben ser enteros

### Entrada 10

- **Fecha:** 2026-11-14
- **Prompt o sugerencia:** Trabajo del agente. Instrucción delimitada: «En una rama `semana6-revision`, configura ruff (E, F, B, S) en `pyproject.toml`, corrige los hallazgos reales de la revisión con un commit por hallazgo, agrega una prueba nueva por cada cambio de comportamiento y no cambies las aserciones de las pruebas existentes.» El agente hizo 13 commits en la rama: linter, dependencias, `.env.example`, H-01 a H-04, refactor, docstrings, demostración, README e informe.
- **Decisión:** Aceptada con cambios
- **Por qué:** Revisé el diff antes de integrar (`git diff 34a5b0f..semana6-revision`). En las pruebas existentes solo cambiaron el nombre de la variable `l` y dos saltos de línea, por E741 y E501. Para los dígitos Unicode, en vez de agregar casos a la lista parametrizada existente se creó una prueba nueva, para no modificar una prueba que ya pasaba. Al ver el diff también noté que faltaba un espacio en `MSG_CANTIDAD_NO_ENTERA =` y se corrigió en el commit de los docstrings.
- **Verificación:** `pytest`: 36 passed. `ruff check .`: All checks passed. `pip-audit -r requirements.txt`: No known vulnerabilities found. La rama se integró a `main` con un merge sin fast-forward, así que en el historial se ven los commits del agente.
- **Commit relacionado:** de `6fa5ec9` a `52a746c` (rama `semana6-revision`)

### Entrada 11

- **Fecha:** 2026-11-14
- **Prompt o sugerencia:** Ante la sospecha de falta de control de acceso, se consideró agregar ya un parámetro `usuario` con rol a `generar_cuenta_cobro`.
- **Decisión:** Rechazada
- **Por qué:** El incremento no tiene usuarios ni inicio de sesión. Un parámetro de rol sin un sistema que lo respalde daría una falsa sensación de seguridad (quien llama podría pasar cualquier rol) y cambiaría el contrato de la HU-06 sin un requisito que lo pida. Lo dejé en pendientes, con una prueba de abuso planeada para cuando existan los roles.
- **Verificación:** La sección 4 de `revision_seguridad.md` lo registra con su plan. El contrato de `docs/contrato_hu06.md` mantiene la firma de la semana 5.
- **Commit relacionado:** `52a746c` Informe revision_seguridad.md de la semana 6

### Entrada 12

- **Fecha:** 2026-11-14
- **Prompt o sugerencia:** «Escribe borradores de docstrings para las funciones de `cuenta_cobro.py` (qué hacen, qué reciben, qué devuelven y qué errores lanzan) y del README con las ocho secciones de la semana.» También se agregó `python -m tallerya` para que la sección Ejecución tenga un comando que se pueda probar.
- **Decisión:** Aceptada con cambios
- **Por qué:** Comparé cada docstring con el código: el de `generar_cuenta_cobro` dice el orden real de las validaciones (código, lista vacía y luego cada ítem) y que `items=None` lanza `OrdenSinItemsError`, que comprobé ejecutándolo. El contrato largo pasó a `docs/contrato_hu06.md` para que el README quedara con sus ocho secciones.
- **Verificación:** Seguí los comandos del README en una carpeta limpia (clonar, crear el venv, `pip install -r requirements.txt`, `pip install -e .`, `python -m tallerya`, `pytest`). Todos funcionaron y la salida coincide con la del README.
- **Commit relacionado:** `1ead46d` (docstrings) y `f26214f` (README)

## Resumen

| Decisión | Semana 5 | Semana 6 |
|---|---|---|
| Aceptadas | 2 (entradas 1 y 6) | 1 (entrada 9) |
| Aceptadas con cambios | 2 (entradas 2 y 5) | 3 (entradas 8, 10 y 12) |
| Rechazadas | 3 (entradas 3, 4 y 7) | 1 (entrada 11) |

## Errores que atraparon las pruebas

La primera implementación validaba el código de la orden con `re.match(r"OS-\d{4}", codigo_orden)`. La
prueba parametrizada `test_codigo_de_orden_con_formato_invalido_lanza_error[OS-01011]` falló con
`DID NOT RAISE CodigoOrdenInvalidoError`. La causa: `re.match` solo exige que el patrón aparezca al inicio
del texto, así que «OS-0101» al comienzo de «OS-01011» bastaba para aceptarlo. Lo corregí con
`re.fullmatch`, que exige que todo el texto cumpla el patrón. Las otras 15 pruebas ya pasaban y ninguna se
modificó. Sin el caso de «un dígito de más», el error habría llegado al código sin que nadie lo notara.

## Reflexión final

El asistente me ayudó más en dos momentos: al convertir los escenarios de la HU-06 en un contrato con
tipos, errores y casos límite, y en el refactor, donde separó la función larga en pasos con nombre sin
cambiar el comportamiento. Las pruebas atraparon un error que a simple vista parecía correcto: `re.match`
aceptaba «OS-01011» porque solo mira el inicio del texto; lo encontré gracias al caso de límite con un
dígito de más. También aprendí que no basta con que el código pase: las alternativas como `float` para el
dinero, ignorar cantidades en 0 o sumar IVA había que contrastarlas con los criterios de aceptación y el
alcance. En la próxima funcionalidad dejaría el esqueleto del módulo desde el principio para que el commit
en rojo muestre cada prueba fallando, y pediría al asistente casos límite de formato desde el comienzo.
