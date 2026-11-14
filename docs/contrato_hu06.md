# Contrato de la HU-06: cuenta de cobro

Funcionalidad de la semana 5, actualizada con las correcciones de la semana 6.

## Historia de usuario

**HU-06 (prioridad Must).** Como dueño del taller, quiero generar la cuenta de cobro de una orden con el
detalle de repuestos y mano de obra para cobrarle al cliente el valor completo. Necesidad de origen: N-04
(«Se me olvida cobrar repuestos que puse y eso es plata que pierdo»).

**Criterio de aceptación**

- **Escenario 1: cuenta de cobro.** Dado que la orden OS-0101 tiene repuestos por $158.000 y mano de obra
  por $45.000, cuando genero la cuenta de cobro, entonces el sistema muestra un total de $203.000 con cada
  ítem detallado.
- **Escenario 2 (error): orden sin ítems.** Dado que la orden OS-0104 no tiene repuestos ni mano de obra
  registrados, cuando intento generar la cuenta de cobro, entonces el sistema muestra «La orden no tiene
  ítems para cobrar».

## Contrato de la función

```python
def generar_cuenta_cobro(codigo_orden: str, items: list[ItemOrden]) -> CuentaCobro
```

Módulo: `src/tallerya/cuenta_cobro.py`.

**Qué recibe**

| Parámetro | Tipo | Descripción |
|---|---|---|
| `codigo_orden` | `str` | Código de la orden con el formato `OS-` seguido de 4 dígitos ASCII (0-9), por ejemplo `OS-0101`. |
| `items` | `list[ItemOrden]` | Ítems registrados en la orden (HU-05), en el orden en que se registraron. |

`ItemOrden` es una dataclass inmutable con estos campos:

| Campo | Tipo | Regla |
|---|---|---|
| `descripcion` | `str` | Texto no vacío, por ejemplo `"bujía NGK CR7HSA"`. |
| `tipo` | `str` | `"repuesto"` o `"mano_obra"` (constantes `TIPO_REPUESTO` y `TIPO_MANO_OBRA`). |
| `cantidad` | `int` | Entero mayor que cero (no se aceptan `float` ni `bool`). |
| `valor_unitario` | `int` | Pesos colombianos enteros, mayor o igual a cero (no se aceptan `float` ni `bool`). |

**Qué devuelve:** un objeto `CuentaCobro` (dataclass inmutable) con:

| Campo | Tipo | Significado |
|---|---|---|
| `codigo_orden` | `str` | El mismo código recibido. |
| `lineas` | `tuple[LineaCobro, ...]` | Una línea por ítem, en el mismo orden de registro. Cada línea tiene `descripcion`, `tipo`, `cantidad`, `valor_unitario` y `subtotal` (`cantidad × valor_unitario`). |
| `subtotal_repuestos` | `int` | Suma de los subtotales de tipo `"repuesto"`. |
| `subtotal_mano_obra` | `int` | Suma de los subtotales de tipo `"mano_obra"`. |
| `total` | `int` | `subtotal_repuestos + subtotal_mano_obra`. |

**Errores (excepciones)**

| Situación | Excepción | Mensaje |
|---|---|---|
| El código de la orden no es texto o no tiene el formato `OS-0000` | `CodigoOrdenInvalidoError` | `El código de la orden debe tener el formato OS-0000` |
| La lista de ítems está vacía (escenario 2) | `OrdenSinItemsError` | `La orden no tiene ítems para cobrar` |
| Un ítem no tiene descripción (vacía, solo espacios o no es texto) | `ItemInvalidoError` | `La descripción del ítem no puede estar vacía` |
| La cantidad no es un entero (por ejemplo `0.5`, `True` o `"2"`) | `ItemInvalidoError` | `La cantidad debe ser un número entero` |
| Un ítem tiene cantidad 0 o negativa | `ItemInvalidoError` | `La cantidad debe ser mayor que cero` |
| El valor unitario no es un entero (por ejemplo `0.1` o `"18000"`) | `ItemInvalidoError` | `El valor unitario debe ser un número entero de pesos` |
| Un ítem tiene valor unitario negativo | `ItemInvalidoError` | `El valor unitario no puede ser negativo` |
| Un ítem tiene un tipo distinto de `repuesto` o `mano_obra` | `ItemInvalidoError` | `Tipo de ítem no válido: <tipo>` |

Las validaciones se hacen en el orden de la tabla y la función se detiene en el primer error.
Las filas de descripción, tipo de dato de la cantidad y del valor, y código que no es texto se
agregaron en la semana 6 (ver `revision_seguridad.md`).

Las tres excepciones heredan de `ValueError`.

**Supuestos**

- Los valores se manejan en pesos colombianos enteros (`int`). No se usa `float`, para evitar errores de
  redondeo en el dinero.
- La función no guarda nada ni envía mensajes. Solo calcula; la orden y sus ítems los entrega quien la llama.
- La función no modifica la lista que recibe.
- Un ítem con valor unitario $0 (por ejemplo, una revisión de cortesía o un cambio por garantía) es válido:
  aparece en el detalle y no suma al total.
- El IVA y la facturación electrónica ante la DIAN están fuera del alcance (sección 1 del documento de
  requisitos), así que el total no incluye impuestos.

**Casos límite**

- Orden con un solo ítem: el total es el subtotal de ese ítem y el otro subtotal es 0.
- Orden con solo repuestos o solo mano de obra: el subtotal del tipo ausente es 0.
- Ítem con cantidad exactamente 1 (el mínimo válido) y con cantidad 0 (el primer valor inválido).
- Ítem con valor unitario exactamente 0 (el mínimo válido).
- El primer y el último ítem registrados conservan su posición en el detalle.
- Lista vacía: error del escenario 2.

**Ejemplos de entrada y salida**

| # | Entrada | Salida |
|---|---|---|
| 1 | `OS-0101` con kit de arrastre (repuesto, 1 × 140.000), bujía (repuesto, 1 × 18.000) y mano de obra (1 × 45.000) | `subtotal_repuestos=158000`, `subtotal_mano_obra=45000`, `total=203000`, 3 líneas |
| 2 | `OS-0106` con aceite 20W-50 (repuesto, 2 × 25.000) y cambio de aceite (mano de obra, 1 × 15.000) | línea del aceite con `subtotal=50000`; `total=65000` |
| 3 | `OS-0107` con solo revisión general (mano de obra, 1 × 30.000) | `subtotal_repuestos=0`, `subtotal_mano_obra=30000`, `total=30000` |
| 4 | `OS-0108` con pastillas de freno (repuesto, 1 × 35.000) y ajuste por garantía (mano de obra, 1 × 0) | 2 líneas, `total=35000` |
| 5 | `OS-0104` con `[]` | `OrdenSinItemsError("La orden no tiene ítems para cobrar")` |
| 6 | `OS-0101` con un repuesto de cantidad 0 | `ItemInvalidoError("La cantidad debe ser mayor que cero")` |

Ejemplo de uso:

```python
from tallerya.cuenta_cobro import ItemOrden, generar_cuenta_cobro, TIPO_REPUESTO, TIPO_MANO_OBRA

cuenta = generar_cuenta_cobro("OS-0101", [
    ItemOrden("kit de arrastre", TIPO_REPUESTO, 1, 140_000),
    ItemOrden("bujía NGK CR7HSA", TIPO_REPUESTO, 1, 18_000),
    ItemOrden("mano de obra cambio de kit", TIPO_MANO_OBRA, 1, 45_000),
])
print(cuenta.total)  # 203000
```
