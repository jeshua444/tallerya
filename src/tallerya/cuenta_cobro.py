"""HU-06: generar la cuenta de cobro de una orden de servicio.

Implementa el contrato descrito en la sección «Funcionalidad de la semana 5» del README.
Los valores se manejan en pesos colombianos enteros (int) para evitar errores de redondeo.
"""

import re
from dataclasses import dataclass

TIPO_REPUESTO = "repuesto"
TIPO_MANO_OBRA = "mano_obra"
TIPOS_VALIDOS = (TIPO_REPUESTO, TIPO_MANO_OBRA)

CANTIDAD_MINIMA = 1
VALOR_UNITARIO_MINIMO = 0  # $0 es válido: revisión de cortesía o cambio por garantía

# [0-9] y no \d: en Python, \d también acepta dígitos Unicode como «١» o «０».
PATRON_CODIGO_ORDEN = re.compile(r"OS-[0-9]{4}")

MSG_CODIGO_INVALIDO = "El código de la orden debe tener el formato OS-0000"
MSG_ORDEN_SIN_ITEMS = "La orden no tiene ítems para cobrar"
MSG_DESCRIPCION_VACIA = "La descripción del ítem no puede estar vacía"
MSG_CANTIDAD_NO_ENTERA ="La cantidad debe ser un número entero"
MSG_CANTIDAD_INVALIDA = "La cantidad debe ser mayor que cero"
MSG_VALOR_NO_ENTERO = "El valor unitario debe ser un número entero de pesos"
MSG_VALOR_NEGATIVO = "El valor unitario no puede ser negativo"
MSG_TIPO_INVALIDO = "Tipo de ítem no válido: {tipo}"


class OrdenSinItemsError(ValueError):
    """La orden no tiene ítems para cobrar (HU-06, escenario 2)."""


class ItemInvalidoError(ValueError):
    """Un ítem de la orden tiene datos inválidos."""


class CodigoOrdenInvalidoError(ValueError):
    """El código de la orden no tiene el formato OS-0000."""


@dataclass(frozen=True)
class ItemOrden:
    """Repuesto o mano de obra registrado en una orden (HU-05)."""

    descripcion: str
    tipo: str
    cantidad: int
    valor_unitario: int


@dataclass(frozen=True)
class LineaCobro:
    """Una línea del detalle de la cuenta de cobro."""

    descripcion: str
    tipo: str
    cantidad: int
    valor_unitario: int
    subtotal: int


@dataclass(frozen=True)
class CuentaCobro:
    """Resultado de generar la cuenta de cobro de una orden."""

    codigo_orden: str
    lineas: tuple[LineaCobro, ...]
    subtotal_repuestos: int
    subtotal_mano_obra: int
    total: int


def generar_cuenta_cobro(codigo_orden: str, items: list[ItemOrden]) -> CuentaCobro:
    """Genera la cuenta de cobro de una orden con el detalle de repuestos y mano de obra.

    Lanza CodigoOrdenInvalidoError, OrdenSinItemsError o ItemInvalidoError según el contrato.
    """
    _validar_codigo_orden(codigo_orden)
    if not items:
        raise OrdenSinItemsError(MSG_ORDEN_SIN_ITEMS)

    lineas = tuple(_crear_linea(item) for item in items)
    subtotal_repuestos = _sumar_subtotales(lineas, TIPO_REPUESTO)
    subtotal_mano_obra = _sumar_subtotales(lineas, TIPO_MANO_OBRA)

    return CuentaCobro(
        codigo_orden=codigo_orden,
        lineas=lineas,
        subtotal_repuestos=subtotal_repuestos,
        subtotal_mano_obra=subtotal_mano_obra,
        total=subtotal_repuestos + subtotal_mano_obra,
    )


def _validar_codigo_orden(codigo_orden: str) -> None:
    if not isinstance(codigo_orden, str) or not PATRON_CODIGO_ORDEN.fullmatch(codigo_orden):
        raise CodigoOrdenInvalidoError(MSG_CODIGO_INVALIDO)


def _es_entero(valor: object) -> bool:
    # bool hereda de int (True == 1), por eso se excluye aparte.
    return isinstance(valor, int) and not isinstance(valor, bool)


def _validar_entero_minimo(valor: object, minimo: int, msg_no_entero: str, msg_menor: str) -> None:
    if not _es_entero(valor):
        raise ItemInvalidoError(msg_no_entero)
    if valor < minimo:
        raise ItemInvalidoError(msg_menor)


def _validar_item(item: ItemOrden) -> None:
    if not isinstance(item.descripcion, str) or not item.descripcion.strip():
        raise ItemInvalidoError(MSG_DESCRIPCION_VACIA)
    _validar_entero_minimo(
        item.cantidad, CANTIDAD_MINIMA, MSG_CANTIDAD_NO_ENTERA, MSG_CANTIDAD_INVALIDA
    )
    _validar_entero_minimo(
        item.valor_unitario, VALOR_UNITARIO_MINIMO, MSG_VALOR_NO_ENTERO, MSG_VALOR_NEGATIVO
    )
    if item.tipo not in TIPOS_VALIDOS:
        raise ItemInvalidoError(MSG_TIPO_INVALIDO.format(tipo=item.tipo))


def _crear_linea(item: ItemOrden) -> LineaCobro:
    _validar_item(item)
    return LineaCobro(
        descripcion=item.descripcion,
        tipo=item.tipo,
        cantidad=item.cantidad,
        valor_unitario=item.valor_unitario,
        subtotal=item.cantidad * item.valor_unitario,
    )


def _sumar_subtotales(lineas: tuple[LineaCobro, ...], tipo: str) -> int:
    return sum(linea.subtotal for linea in lineas if linea.tipo == tipo)
