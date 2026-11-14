"""Pruebas de HU-06: generar la cuenta de cobro de una orden.

Se escribieron antes de la implementación, a partir del contrato del README.
"""

import pytest

from tallerya.cuenta_cobro import (
    TIPO_MANO_OBRA,
    TIPO_REPUESTO,
    CodigoOrdenInvalidoError,
    ItemInvalidoError,
    ItemOrden,
    OrdenSinItemsError,
    generar_cuenta_cobro,
)


def items_os_0101():
    """Ítems de la orden OS-0101 del criterio de aceptación de HU-06 (total $203.000)."""
    return [
        ItemOrden("kit de arrastre", TIPO_REPUESTO, 1, 140_000),
        ItemOrden("bujía NGK CR7HSA", TIPO_REPUESTO, 1, 18_000),
        ItemOrden("mano de obra cambio de kit", TIPO_MANO_OBRA, 1, 45_000),
    ]


# ---------------------------------------------------------------------------
# Casos normales
# ---------------------------------------------------------------------------

def test_os_0101_total_es_203000_con_repuestos_158000_y_mano_obra_45000():
    """HU-06, escenario 1."""
    cuenta = generar_cuenta_cobro("OS-0101", items_os_0101())

    assert cuenta.codigo_orden == "OS-0101"
    assert cuenta.subtotal_repuestos == 158_000
    assert cuenta.subtotal_mano_obra == 45_000
    assert cuenta.total == 203_000


def test_os_0101_detalla_cada_item_con_su_subtotal():
    """HU-06, escenario 1: «con cada ítem detallado»."""
    cuenta = generar_cuenta_cobro("OS-0101", items_os_0101())

    detalle = [
        (linea.descripcion, linea.tipo, linea.cantidad, linea.valor_unitario, linea.subtotal)
        for linea in cuenta.lineas
    ]
    assert detalle == [
        ("kit de arrastre", TIPO_REPUESTO, 1, 140_000, 140_000),
        ("bujía NGK CR7HSA", TIPO_REPUESTO, 1, 18_000, 18_000),
        ("mano de obra cambio de kit", TIPO_MANO_OBRA, 1, 45_000, 45_000),
    ]


def test_repuesto_con_cantidad_mayor_a_uno_multiplica_el_valor_unitario():
    items = [
        ItemOrden("aceite 20W-50", TIPO_REPUESTO, 2, 25_000),
        ItemOrden("cambio de aceite", TIPO_MANO_OBRA, 1, 15_000),
    ]

    cuenta = generar_cuenta_cobro("OS-0106", items)

    assert cuenta.lineas[0].subtotal == 50_000
    assert cuenta.subtotal_repuestos == 50_000
    assert cuenta.total == 65_000


# ---------------------------------------------------------------------------
# Casos límite
# ---------------------------------------------------------------------------

def test_orden_con_un_solo_item_de_mano_obra_deja_repuestos_en_cero():
    items = [ItemOrden("revisión general", TIPO_MANO_OBRA, 1, 30_000)]

    cuenta = generar_cuenta_cobro("OS-0107", items)

    assert len(cuenta.lineas) == 1
    assert cuenta.subtotal_repuestos == 0
    assert cuenta.subtotal_mano_obra == 30_000
    assert cuenta.total == 30_000


def test_item_con_valor_cero_aparece_en_el_detalle_y_no_suma_al_total():
    items = [
        ItemOrden("pastillas de freno", TIPO_REPUESTO, 1, 35_000),
        ItemOrden("ajuste por garantía", TIPO_MANO_OBRA, 1, 0),
    ]

    cuenta = generar_cuenta_cobro("OS-0108", items)

    assert len(cuenta.lineas) == 2
    assert cuenta.lineas[1].subtotal == 0
    assert cuenta.total == 35_000


def test_primer_y_ultimo_item_conservan_su_posicion_en_el_detalle():
    items = [
        ItemOrden("mano de obra diagnóstico", TIPO_MANO_OBRA, 1, 20_000),
        ItemOrden("filtro de aire", TIPO_REPUESTO, 1, 22_000),
        ItemOrden("guaya de clutch", TIPO_REPUESTO, 1, 12_000),
    ]

    cuenta = generar_cuenta_cobro("OS-0109", items)

    assert cuenta.lineas[0].descripcion == "mano de obra diagnóstico"
    assert cuenta.lineas[-1].descripcion == "guaya de clutch"


def test_no_modifica_la_lista_de_items_recibida():
    items = items_os_0101()
    copia = list(items)

    generar_cuenta_cobro("OS-0101", items)

    assert items == copia


# ---------------------------------------------------------------------------
# Casos de error
# ---------------------------------------------------------------------------

def test_orden_sin_items_lanza_error_la_orden_no_tiene_items_para_cobrar():
    """HU-06, escenario 2 (error)."""
    with pytest.raises(OrdenSinItemsError, match="La orden no tiene ítems para cobrar"):
        generar_cuenta_cobro("OS-0104", [])


def test_item_con_cantidad_cero_lanza_error_de_cantidad():
    """Límite inferior de la cantidad: 0 ya no es válido (mismo mensaje de HU-05)."""
    items = [ItemOrden("bujía NGK CR7HSA", TIPO_REPUESTO, 0, 18_000)]

    with pytest.raises(ItemInvalidoError, match="La cantidad debe ser mayor que cero"):
        generar_cuenta_cobro("OS-0101", items)


def test_item_con_valor_unitario_negativo_lanza_error():
    items = [ItemOrden("descuento mal registrado", TIPO_REPUESTO, 1, -5_000)]

    with pytest.raises(ItemInvalidoError, match="El valor unitario no puede ser negativo"):
        generar_cuenta_cobro("OS-0101", items)


def test_item_con_tipo_desconocido_lanza_error():
    items = [ItemOrden("lavada", "servicio", 1, 10_000)]

    with pytest.raises(ItemInvalidoError, match="Tipo de ítem no válido: servicio"):
        generar_cuenta_cobro("OS-0101", items)


@pytest.mark.parametrize("codigo", ["", "OS-101", "os-0101", "0101", "OS-01011"])
def test_codigo_de_orden_con_formato_invalido_lanza_error(codigo):
    with pytest.raises(
        CodigoOrdenInvalidoError, match="El código de la orden debe tener el formato OS-0000"
    ):
        generar_cuenta_cobro(codigo, items_os_0101())


# ---------------------------------------------------------------------------
# Pruebas de abuso (semana 6): entradas manipuladas o mal registradas
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("codigo", ["OS-١٢٣٤", "OS-０１０１"])
def test_codigo_con_digitos_que_no_son_ascii_lanza_error(codigo):
    """H-01: \\d de Python acepta dígitos árabes (١٢٣٤) y de ancho completo (０１０１)."""
    with pytest.raises(CodigoOrdenInvalidoError):
        generar_cuenta_cobro(codigo, items_os_0101())


@pytest.mark.parametrize("cantidad", [0.5, 1.0, True, "2", None])
def test_cantidad_que_no_es_entero_lanza_error(cantidad):
    """H-02: con 0.5 se cobraba la mitad del repuesto; True contaba como 1."""
    items = [ItemOrden("bujía NGK CR7HSA", TIPO_REPUESTO, cantidad, 18_000)]

    with pytest.raises(ItemInvalidoError, match="La cantidad debe ser un número entero"):
        generar_cuenta_cobro("OS-0101", items)


@pytest.mark.parametrize("valor_unitario", [0.1, 18_000.0, False, "18000", None])
def test_valor_unitario_que_no_es_entero_lanza_error(valor_unitario):
    """H-02: con float el total salía 0.30000000000000004 en vez de pesos enteros."""
    items = [ItemOrden("bujía NGK CR7HSA", TIPO_REPUESTO, 1, valor_unitario)]

    with pytest.raises(
        ItemInvalidoError, match="El valor unitario debe ser un número entero de pesos"
    ):
        generar_cuenta_cobro("OS-0101", items)


@pytest.mark.parametrize("descripcion", ["", "   ", None])
def test_item_sin_descripcion_lanza_error(descripcion):
    """H-03: el contrato pide descripción no vacía; sin ella el cliente no sabe qué paga."""
    items = [ItemOrden(descripcion, TIPO_REPUESTO, 1, 18_000)]

    with pytest.raises(ItemInvalidoError, match="La descripción del ítem no puede estar vacía"):
        generar_cuenta_cobro("OS-0101", items)


@pytest.mark.parametrize("codigo", [None, 101, b"OS-0101"])
def test_codigo_que_no_es_texto_lanza_error_del_contrato(codigo):
    """H-04: antes salía un TypeError interno de re en vez del error del contrato."""
    with pytest.raises(
        CodigoOrdenInvalidoError, match="El código de la orden debe tener el formato OS-0000"
    ):
        generar_cuenta_cobro(codigo, items_os_0101())
