"""Demostración de HU-06: imprime la cuenta de cobro de la orden OS-0101.

Uso: python -m tallerya
"""

from tallerya.cuenta_cobro import (
    TIPO_MANO_OBRA,
    TIPO_REPUESTO,
    CuentaCobro,
    ItemOrden,
    generar_cuenta_cobro,
)

ITEMS_EJEMPLO_OS_0101 = (
    ItemOrden("kit de arrastre", TIPO_REPUESTO, 1, 140_000),
    ItemOrden("bujía NGK CR7HSA", TIPO_REPUESTO, 1, 18_000),
    ItemOrden("mano de obra cambio de kit", TIPO_MANO_OBRA, 1, 45_000),
)


def formatear_pesos(valor: int) -> str:
    """Devuelve el valor en pesos con punto de miles, por ejemplo 203000 -> "$203.000".

    Args:
        valor: Pesos enteros (puede ser 0).

    Returns:
        El texto con el signo $ y los miles separados por punto.
    """
    return "$" + f"{valor:,}".replace(",", ".")


def formatear_cuenta_cobro(cuenta: CuentaCobro) -> str:
    """Arma el texto de la cuenta de cobro: una fila por línea, subtotales y total.

    Args:
        cuenta: La cuenta que devolvió generar_cuenta_cobro.

    Returns:
        Texto de varias líneas listo para imprimir.
    """
    filas = [f"Cuenta de cobro {cuenta.codigo_orden}"]
    for linea in cuenta.lineas:
        filas.append(
            f"  {linea.descripcion} ({linea.tipo}) "
            f"{linea.cantidad} x {formatear_pesos(linea.valor_unitario)} "
            f"= {formatear_pesos(linea.subtotal)}"
        )
    filas.append(f"Repuestos:    {formatear_pesos(cuenta.subtotal_repuestos)}")
    filas.append(f"Mano de obra: {formatear_pesos(cuenta.subtotal_mano_obra)}")
    filas.append(f"Total:        {formatear_pesos(cuenta.total)}")
    return "\n".join(filas)


def main() -> None:
    """Genera e imprime la cuenta de cobro de ejemplo de OS-0101 (total $203.000)."""
    cuenta = generar_cuenta_cobro("OS-0101", list(ITEMS_EJEMPLO_OS_0101))
    print(formatear_cuenta_cobro(cuenta))


if __name__ == "__main__":
    main()
