# TallerYa

## 1. Qué es

TallerYa es un sistema de órdenes de servicio para un taller de motos de barrio («MotoServicio El
Pistón», Medellín). Su objetivo es registrar las motos que ingresan, seguir el estado de cada
reparación, cobrar completo lo que se usó y avisar al cliente cuando su moto está lista.

**Incremento actual: HU-06, cuenta de cobro (prioridad Must).** La función
`generar_cuenta_cobro(codigo_orden, items)` recibe los repuestos y la mano de obra de una orden y
devuelve el detalle por ítem, los subtotales por tipo y el total en pesos enteros. Así el dueño no
olvida cobrar repuestos (necesidad N-04). Por ejemplo, la orden OS-0101 con $158.000 en repuestos
y $45.000 de mano de obra da un total de $203.000.

El contrato completo (qué recibe, qué devuelve, errores, supuestos y casos límite) está en
[`docs/contrato_hu06.md`](docs/contrato_hu06.md).

## 2. Requisitos

- Python 3.10 o superior.
- `pip` y `venv` (vienen con Python).
- Git, para clonar el repositorio.
- El código solo usa la librería estándar. Para desarrollo se usan `pytest` y `ruff`, con la versión
  fijada en `requirements.txt`.
- No necesita variables de entorno. `.env.example` es la plantilla para cuando se necesiten.

## 3. Instalación

```bash
git clone <url-del-repositorio> tallerya
cd tallerya
python -m venv .venv
source .venv/bin/activate          # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

`pip install -e .` instala el paquete `tallerya` desde `src/` para poder ejecutarlo con `python -m`.

## 4. Ejecución

```bash
python -m tallerya
```

Imprime la cuenta de cobro de ejemplo de la orden OS-0101:

```
Cuenta de cobro OS-0101
  kit de arrastre (repuesto) 1 x $140.000 = $140.000
  bujía NGK CR7HSA (repuesto) 1 x $18.000 = $18.000
  mano de obra cambio de kit (mano_obra) 1 x $45.000 = $45.000
Repuestos:    $158.000
Mano de obra: $45.000
Total:        $203.000
```

Para usar la función desde tu propio código:

```python
from tallerya.cuenta_cobro import ItemOrden, generar_cuenta_cobro, TIPO_REPUESTO, TIPO_MANO_OBRA

cuenta = generar_cuenta_cobro("OS-0101", [
    ItemOrden("kit de arrastre", TIPO_REPUESTO, 1, 140_000),
    ItemOrden("bujía NGK CR7HSA", TIPO_REPUESTO, 1, 18_000),
    ItemOrden("mano de obra cambio de kit", TIPO_MANO_OBRA, 1, 45_000),
])
print(cuenta.total)  # 203000
```

Si un dato no cumple el contrato, la función lanza una excepción que hereda de `ValueError`
(`CodigoOrdenInvalidoError`, `OrdenSinItemsError` o `ItemInvalidoError`) con un mensaje claro.

## 5. Pruebas

Desde la raíz del repositorio, con el entorno activado:

```bash
pytest                          # 36 pruebas (pytest.ini ya agrega src al PYTHONPATH)
ruff check .                    # linter con reglas E, F, B y S (configurado en pyproject.toml)
pip install pip-audit && pip-audit -r requirements.txt   # vulnerabilidades en dependencias
```

Las pruebas están en `tests/`. Incluyen los dos escenarios de la HU-06, casos límite, errores y
pruebas de abuso con entradas manipuladas (cantidades decimales, dígitos Unicode, ítems sin
descripción), agregadas en la semana 6.

## 6. Estructura

```
tallerya/
├── README.md                 ← este archivo
├── docs/contrato_hu06.md     ← contrato de la función de la HU-06
├── revision_seguridad.md     ← informe de revisión de código y seguridad (semana 6)
├── bitacora_ia.md            ← bitácora de uso de IA (semanas 5 y 6)
├── pyproject.toml            ← paquete y configuración de ruff
├── requirements.txt          ← dependencias de desarrollo con versión fijada
├── pytest.ini                ← configuración de pytest
├── .env.example              ← plantilla de variables de entorno (.env no se sube)
├── .gitignore
├── LICENSE
├── src/tallerya/
│   ├── __init__.py
│   ├── __main__.py           ← demostración: python -m tallerya
│   └── cuenta_cobro.py       ← implementación de la HU-06
└── tests/
    ├── test_cuenta_cobro.py  ← pruebas de la HU-06 (incluye pruebas de abuso)
    └── test_main.py          ← pruebas de la demostración
```

## 7. Uso de IA

Se usó Claude (Anthropic) como asistente y agente de código:

- **Semana 5:** propuesta del contrato, pruebas antes de la implementación, implementación y
  refactor.
- **Semana 6:** segunda revisión de código y de seguridad, correcciones en la rama
  `semana6-revision` (un commit por hallazgo) y borradores de los docstrings y de este README.

Cada sugerencia se verificó con las pruebas, el linter o la lectura del código antes de
aceptarla, y se registró con su decisión (aceptada, con cambios o rechazada) en
[`bitacora_ia.md`](bitacora_ia.md). Los hallazgos de la IA y su clasificación en reales o falsos
positivos están en [`revision_seguridad.md`](revision_seguridad.md).

## 8. Autor y licencia

- **Autor:** Jeshua Bejarano Perdomo
- **Seminario:** Inteligencia Artificial Aplicada al Ciclo de Vida del Software
- **Licencia:** MIT. Ver [`LICENSE`](LICENSE).
