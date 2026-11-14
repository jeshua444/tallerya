"""Pruebas de la demostración `python -m tallerya`."""

from tallerya.__main__ import formatear_pesos, main


def test_formatear_pesos_separa_miles_con_punto():
    assert formatear_pesos(203_000) == "$203.000"
    assert formatear_pesos(1_250_000) == "$1.250.000"
    assert formatear_pesos(0) == "$0"


def test_main_imprime_la_cuenta_de_os_0101_con_total_203000(capsys):
    main()

    salida = capsys.readouterr().out
    assert "Cuenta de cobro OS-0101" in salida
    assert "kit de arrastre (repuesto) 1 x $140.000 = $140.000" in salida
    assert "Total:        $203.000" in salida
