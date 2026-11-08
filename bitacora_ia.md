# Bitácora de uso de IA

Proyecto: TallerYa – sistema de órdenes de servicio para un taller de motos
Estudiante: Jeshua Bejarano Perdomo
Funcionalidad: HU-06 Generar la cuenta de cobro de una orden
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

## Resumen

| Decisión | Cantidad |
|---|---|
| Aceptadas | 2 (entradas 1 y 6) |
| Aceptadas con cambios | 2 (entradas 2 y 5) |
| Rechazadas | 3 (entradas 3, 4 y 7) |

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
