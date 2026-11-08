"""HU-06: generar la cuenta de cobro de una orden de servicio.

Esqueleto con las firmas del contrato del README. La lógica todavía no está implementada.
"""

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
    raise NotImplementedError("HU-06 pendiente de implementar")
