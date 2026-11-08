"""HU-06: generar la cuenta de cobro de una orden de servicio.

Implementa el contrato descrito en la sección «Funcionalidad de la semana 5» del README.
"""

import re
from dataclasses import dataclass

TIPO_REPUESTO = "repuesto"
TIPO_MANO_OBRA = "mano_obra"


class OrdenSinItemsError(ValueError):
    """La orden no tiene ítems para cobrar (HU-06, escenario 2)."""


class ItemInvalidoError(ValueError):
    """Un ítem de la orden tiene datos inválidos."""


class CodigoOrdenInvalidoError(ValueError):
    """El código de la orden no tiene el formato OS-0000."""


@dataclass(frozen=True)
class ItemOrden:
    descripcion: str
    tipo: str
    cantidad: int
    valor_unitario: int


@dataclass(frozen=True)
class LineaCobro:
    descripcion: str
    tipo: str
    cantidad: int
    valor_unitario: int
    subtotal: int


@dataclass(frozen=True)
class CuentaCobro:
    codigo_orden: str
    lineas: tuple
    subtotal_repuestos: int
    subtotal_mano_obra: int
    total: int


def generar_cuenta_cobro(codigo_orden: str, items: list[ItemOrden]) -> CuentaCobro:
    if not re.fullmatch(r"OS-\d{4}", codigo_orden):
        raise CodigoOrdenInvalidoError("El código de la orden debe tener el formato OS-0000")

    if len(items) == 0:
        raise OrdenSinItemsError("La orden no tiene ítems para cobrar")

    lineas = []
    for item in items:
        if item.cantidad <= 0:
            raise ItemInvalidoError("La cantidad debe ser mayor que cero")
        if item.valor_unitario < 0:
            raise ItemInvalidoError("El valor unitario no puede ser negativo")
        if item.tipo != "repuesto" and item.tipo != "mano_obra":
            raise ItemInvalidoError(f"Tipo de ítem no válido: {item.tipo}")
        lineas.append(
            LineaCobro(
                item.descripcion,
                item.tipo,
                item.cantidad,
                item.valor_unitario,
                item.cantidad * item.valor_unitario,
            )
        )

    subtotal_repuestos = 0
    for linea in lineas:
        if linea.tipo == "repuesto":
            subtotal_repuestos += linea.subtotal

    subtotal_mano_obra = 0
    for linea in lineas:
        if linea.tipo == "mano_obra":
            subtotal_mano_obra += linea.subtotal

    return CuentaCobro(
        codigo_orden,
        tuple(lineas),
        subtotal_repuestos,
        subtotal_mano_obra,
        subtotal_repuestos + subtotal_mano_obra,
    )
