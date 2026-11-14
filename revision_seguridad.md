# Informe de revisión de código y seguridad

Proyecto: TallerYa: órdenes de servicio para un taller de motos (incremento HU-06, cuenta de cobro)
Estudiante: Jeshua Bejarano Perdomo
Fecha: 2026-11-14
Commit revisado: `34a5b0f` (último commit de la semana 5, antes de las correcciones)
Rama de trabajo: `semana6-revision`, integrada a `main` después de revisar el diff

## 1. Herramientas y criterios

- **Linter:** ruff 0.17.5 con las reglas E, F, B y S. Configuración en `pyproject.toml`
  (línea máxima de 100 caracteres). Resultado final: `All checks passed!`
- **Auditoría de dependencias:** pip-audit 2.10.1 sobre `requirements.txt`. Resultado final:
  `No known vulnerabilities found` (antes había un rango que permitía versiones vulnerables; ver H-05).
- **Pruebas:** pytest 9.2.0. Antes: 16 passed. Después: 36 passed (20 pruebas nuevas, ninguna
  prueba existente cambió sus aserciones).
- **Lista de revisión:** la de la semana 6 (corrección y pruebas, diseño y legibilidad, seguridad).
- **Revisión con IA:** Claude (Anthropic) con el prompt de revisión de la semana (ver sección 3).

### Puntos de seguridad revisados

| Punto | ¿Aplica? | Resultado |
|---|---|---|
| Inyección (consultas con parámetros) | No hay base de datos, ni comandos del sistema, ni `eval`, así que no se arma ninguna consulta con texto del usuario (ruff S no reportó nada). Sí aplica la **validación de entradas**. | Se revisó la validación: ver H-01 a H-04. |
| Secretos (código, historial, .gitignore, .env.example) | Sí | Sin claves en el código ni en el historial (`git log -p --all` buscando key, secret, password, token, `BEGIN PRIVATE`). `.env` está en `.gitignore`. Faltaba `.env.example` y la regla `.env.*` impedía subirlo: H-06. |
| Contraseñas (scrypt, bcrypt o argon2 con sal) | No: el incremento no tiene usuarios ni guarda contraseñas. | Queda en pendientes para cuando se agregue el inicio de sesión. |
| Control de acceso (rol verificado y prueba de abuso) | No hay roles: `generar_cuenta_cobro` es un cálculo puro, sin usuarios ni operaciones restringidas. | Las pruebas de abuso se hicieron sobre la manipulación de datos (por ejemplo, cantidad 0.5 para cobrar la mitad). Los roles quedan en pendientes. |
| Dependencias (existen, necesarias, versión fijada, pip-audit) | Sí | `pytest>=8.0` no estaba fijada y permitía versiones vulnerables: H-05. El código no tiene dependencias de ejecución. |

## 2. Tabla de hallazgos

Las líneas se refieren al commit revisado `34a5b0f`.

| Id | Archivo y línea | Problema | Categoría (OWASP o tipo) | Severidad | Corrección | Commit |
|---|---|---|---|---|---|---|
| H-01 | cuenta_cobro.py:14 | `OS-\d{4}` aceptaba `OS-١٢٣٤` y `OS-０１０１`, porque `\d` incluye dígitos Unicode. Un código que se ve como OS-0101 podía ser otra orden. | A03 Inyección (validación de entrada) | Media | Patrón `OS-[0-9]{4}` y prueba de abuso con los dos casos | `4202c15` |
| H-02 | cuenta_cobro.py:95 y 97 | Se aceptaban `float` y `bool`: con cantidad 0.5 se cobraba la mitad del repuesto, y con valor 0.1 el total daba 0.30000000000000004. Con `str`, la función lanzaba `TypeError` en vez del error del contrato. | A04 Diseño inseguro (integridad del cobro) | Media | Se valida que sea `int` y no `bool` antes de revisar el rango. 10 pruebas de abuso. | `c35f6bb` |
| H-03 | cuenta_cobro.py:94 | No se validaba la descripción, aunque el contrato la exige no vacía. La línea salía en blanco en la cuenta de cobro. | Error de corrección (contrato) | Baja | Se valida que sea texto no vacío. 3 pruebas nuevas. | `6aef751` |
| H-04 | cuenta_cobro.py:90 | Con un código `None`, número o `bytes`, `re.fullmatch` lanzaba `TypeError`, que no hereda de `ValueError` como promete el contrato. | Manejo de errores | Baja | `isinstance(codigo_orden, str)` antes del patrón. 3 pruebas nuevas. | `ffaf3fc` |
| H-05 | requirements.txt:1 | `pytest>=8.0` permitía instalar pytest 8.0.0 a 9.0.2, afectadas por PYSEC-2026-1845 (directorios `/tmp/pytest-of-{user}`, corregido en 9.0.3). | A06 Componentes vulnerables | Media | `pytest==9.2.0` y `ruff==0.17.5` fijados. pip-audit sin hallazgos. | `38041a8` |
| H-06 | .gitignore:3 | No existía `.env.example`, y la regla `.env.*` lo habría ignorado (`git check-ignore` lo confirmó). | Secretos / configuración | Baja | Excepción `!.env.example` y plantilla sin valores | `1c9bc95` |
| H-07 | tests/test_cuenta_cobro.py:46 y 151 | E741 (variable `l` ambigua) y E501 (líneas largas) | Estilo (ruff) | Baja | Renombrar `l` por `linea` y partir las líneas, sin cambiar las aserciones | `e8e5d31` |
| R-01 | cuenta_cobro.py:94-100 (después de H-02) | Validaciones de cantidad y valor duplicadas; mínimos `0` y `<= 0` como valores mágicos | Refactor (duplicación) | Baja | `_validar_entero_minimo`, `CANTIDAD_MINIMA` y `VALOR_UNITARIO_MINIMO` | `7ac6776` |

**Severidad:** alta (permite acceder o cambiar datos sin permiso, o expone secretos), media (error
probable o riesgo con condiciones), baja (estilo o mantenibilidad).

### Avisos del linter no corregidos

| Regla | Archivo y línea | Por qué se mantiene |
|---|---|---|
| S101 | `tests/**` (todas las aserciones) | En pytest, `assert` es la forma normal de comprobar. El riesgo de S101 (que `python -O` elimine los assert) aplica al código de producción, donde no hay ningún `assert`. Se ignora solo en `tests/` desde `pyproject.toml`. |

## 3. Revisión con IA

**Prompt usado** (resumen; detalle en la entrada 8 de `bitacora_ia.md`): «Revisa
`src/tallerya/cuenta_cobro.py` y `tests/test_cuenta_cobro.py` con estos criterios: corrección
frente al contrato del README, validación de entradas, manejo de errores, legibilidad y seguridad
(OWASP). Devuelve una tabla con archivo, línea, problema, severidad y corrección sugerida. Separa
los problemas seguros, que puedas demostrar con una entrada concreta, de las sospechas.» La IA
recibió solo los dos archivos `.py`.

| Hallazgo de la IA | ¿Real o falso positivo? | Cómo lo verifiqué |
|---|---|---|
| (Seguro) `\d` acepta dígitos Unicode en el código de orden (línea 14) | Real: H-01 | `generar_cuenta_cobro("OS-١٢٣٤", ...)` devolvía una cuenta. Después de la corrección, la prueba nueva pasa. |
| (Seguro) Cantidad y valor aceptan `float` y `bool` (líneas 95 y 97) | Real: H-02 | Cantidad 0.5 daba total 9000.0; valor 0.1 × 3 daba 0.30000000000000004; `True` contaba como 1. |
| (Seguro) No se valida la descripción vacía que pide el contrato (línea 94) | Real: H-03 | `ItemOrden("   ", ...)` generaba una línea sin descripción. |
| (Seguro) Un código que no es `str` lanza `TypeError` (línea 90) | Real: H-04 | `generar_cuenta_cobro(None, ...)` lanzaba `TypeError: expected string or bytes-like object`. |
| (Sospecha) El regex del código podría ser vulnerable a ReDoS | Falso positivo | El patrón no tiene repeticiones anidadas y se usa `fullmatch`. Un código de 100.000 caracteres se rechaza al instante. |
| (Sospecha) La función podría modificar la lista `items` recibida | Falso positivo | Solo la recorre para crear una tupla nueva. La prueba `test_no_modifica_la_lista_de_items_recibida` lo comprueba y pasa. |
| (Sospecha) Montos grandes podrían desbordar el total | Falso positivo | En Python, `int` no tiene límite de tamaño, así que no hay desbordamiento. |
| (Sospecha) `items=None` se trata igual que una lista vacía | Falso positivo como defecto | Lanza `OrdenSinItemsError`, que es el resultado correcto para una orden sin ítems. Quedó documentado en el docstring. |
| (Sospecha) Falta control de acceso: cualquiera puede generar la cuenta | Falso positivo para este incremento | La función no tiene usuarios ni roles. Se deja en pendientes para cuando exista la interfaz. |

**Lo que la IA no encontró:** la IA solo revisó los `.py`, así que no vio dos problemas del
repositorio. (1) **H-05:** `pytest>=8.0` permitía versiones vulnerables. Lo encontré al correr
pip-audit sobre `pytest==8.0.0`, la versión más baja que permitía el rango. (2) **H-06:** la regla
`.env.*` del `.gitignore` ignoraba `.env.example`. Lo noté porque `git check-ignore -v .env.example`
señaló esa línea al crear la plantilla. Ninguno de los dos se ve leyendo el código Python.

## 4. Pendientes

| Pendiente | Por qué no se corrigió todavía | Plan |
|---|---|---|
| Las dependencias transitivas (pluggy, iniconfig, packaging, pygments) no tienen versión fijada | Solo son de desarrollo y pip-audit no reporta vulnerabilidades | Generar un archivo de bloqueo con `pip-compile --generate-hashes` |
| `ItemOrden` no se valida al crearse (`__post_init__`); solo se valida en `generar_cuenta_cobro` | Cambiarlo afecta la HU-05 (registrar ítems), que aún no está implementada | Mover la validación a `__post_init__` al implementar la HU-05, con sus pruebas |
| Control de acceso: solo el dueño debe generar o cambiar una cuenta de cobro | Todavía no hay usuarios, interfaz ni roles | Al agregar el inicio de sesión: verificar el rol en cada operación y agregar una prueba de abuso (un mecánico no puede cambiar precios) |
| Contraseñas | Todavía no hay usuarios | Usar argon2 (`argon2-cffi`) o bcrypt con sal. Nunca MD5 ni SHA-1. |

**Claves expuestas:** Ninguna. Se revisó todo el historial (`git log -p --all`) y nunca se subió
una clave, un token ni un archivo `.env`.
