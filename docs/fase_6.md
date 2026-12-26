# Fase 6: interpretación de comandos

## Resultado

Se ha extraído la interpretación del texto a `InterpreteComandos`, en
`XindeX/interprete_comandos.py`, mediante composición. Cada `XindeX`, incluido
`Over_Main`, crea su propio intérprete sin estado de navegación ni copia de
la configuración.

La referencia inicial pasaba 85 pruebas. Se añaden 11 pruebas y la suite
completa pasa 96 pruebas en Windows con Python 3.13.

No se amplía la sintaxis ni se corrigen las peculiaridades de reconocimiento
existentes en esta fase.

## Reparto de responsabilidades

| Componente | Responsabilidad |
|---|---|
| `InterpreteComandos` | Reconocer controles, prefijos, envoltorios y partes de rangos; separar el texto en campos. |
| `xavier_get_dicc_respuesta()` | Leer la entrada, solicitar su interpretación, coordinar validación y reintentos y devolver la respuesta pública. |
| `get_xindex()` | Resolver índices contra las opciones del menú activo; permanece en el motor y puede sobrescribirse. |
| `descomponer_cadena_guion()` | Delegar el reconocimiento del rango, convertir sus límites y conservar sus avisos numéricos; permanece como método sobrescribible. |
| `VistaTerminal` | Formar el prompt y presentar las vistas existentes. |
| `terminator_executor()` | Mantener las decisiones y la ejecución actuales; no se modifica en esta fase. |

El intérprete no importa el motor, `Franky`, `Sdata` o el gestor de procesos.
No lee ni imprime, no sabe qué índices existen y no ejecuta acciones.
La normalización exterior con `strip()` continúa junto a la lectura.

## Contrato interno y público

El intérprete recibe las listas vigentes del motor en cada llamada. Conserva
su orden y admite que se reasignen entre lecturas; no mantiene reglas propias
que puedan quedar desactualizadas.

Su resultado interno es una pareja `(tipo, datos)`:

| Tipo interno | Tratamiento del lector |
|---|---|
| `salir` | Devuelve `None`. |
| `ignorar` | Pide otra entrada. |
| `indice` | Consulta `get_xindex()` y devuelve el resultado si existe. |
| `directa`, `proceso`, `busqueda`, `rango` | Devuelve los campos separados para que el ejecutor actual los trate. |

Estos tipos no se añaden al diccionario público ni llegan a
`terminator_executor()`. La respuesta pública conserva exactamente
`pre`, `respuesta`, `pos` y `xindex`, o `None` al salir.

La validación de funciones escritas en el TXT sigue en `Many_Menus`, con
el mismo tratamiento de avisos y funciones `None`.

## Compatibilidad preservada

- `mystyca()` sigue utilizando la versión de lectura del objeto correspondiente.
- La clase base conserva su entrada simple; `Over_Main` utiliza la avanzada.
- Todas las firmas públicas y decoradores anteriores permanecen iguales.
- Se utiliza el `get_xindex()` del objeto, incluido un índice resuelto como cero.
- Se sigue llamando al `descomponer_cadena_guion()` del objeto. La consulta
  doble anterior de un rango se conserva para no cambiar las sobrescrituras.
- Los índices se resuelven con sus separadores actuales, sin convertir su caso.
- Un índice ordinario inválido conserva su aviso; uno inválido con prefijo o
  envoltorio de proceso conserva su reintento sin aviso.
- Los controles y prefijos conservan su precedencia y distinción de mayúsculas.
- `listar` sigue coincidiendo primero con `list` en el orden predeterminado.
- Un rango sigue reconociéndose dentro del texto y antes que el índice simple.
  Por ejemplo, `1-2` en un menú numérico sigue tratándose como rango.
- Los cortes de comillas, corchetes, espacios interiores y comandos incompletos
  conservan los resultados o reintentos anteriores.
- Ctrl+C en la entrada de `Over_Main` conserva la salida controlada. La clase
  base no incorpora una captura que antes no tuviera.
- Los errores del intérprete o del resolver quedan fuera de esa captura de
  entrada y se propagan. No se blinda el arranque.
- La conversión de límites numéricos conserva su aviso `Error: ...`; un tipo
  de entrada incorrecto al buscar un rango conserva su error de tipo.

El ejecutor, `begin_asterisco()`, la presentación, las operaciones de procesos
y la carga de secciones no se han modificado. No hay estado adicional que
restaurar al regresar de un submenú.

## Validación

Antes de modificar el motor se capturaron 87 entradas con el lector original.
La referencia está en `tests/referencias/comandos_fase_5.json`. Cada caso
registra la respuesta pública, el texto impreso, el número de lecturas y
los diccionarios enviados a `get_xindex()`.

Las comparaciones exactas cubren controles, procesos, búsquedas, rangos,
prefijos, entradas incompletas, espacios, índices alfabéticos y numéricos,
clase base y reordenación de los prefijos existentes. No se ha regenerado la
referencia para aceptar la nueva implementación.

Las pruebas adicionales comprueban cambios de configuración entre lecturas,
métodos sobrescritos, propagación de errores, conversión numérica e importación
del intérprete en un proceso separado sin cargar ni utilizar terminal o motor.
La suite completa conserva también las 14 capturas visuales de la fase 5,
navegación, Ctrl+C, errores de acciones, restauración y procesos reales breves.

```powershell
python -B -X utf8 -m unittest discover -s tests -v
```

La validación se ha realizado en Windows; no se ha ejecutado esta fase en Ubuntu.

## Archivos de esta fase

| Archivo | Cambio |
|---|---|
| `XindeX/interprete_comandos.py` | Nueva clase de interpretación del texto. |
| `XindeX/classXindeX.py` | Intérprete por instancia y delegación desde los dos lectores y el método de rangos. |
| `tests/test_interprete_comandos.py` | Once pruebas de interpretación y compatibilidad. |
| `tests/referencias/comandos_fase_5.json` | Referencia de 87 entradas anteriores a la extracción. |
| `README.md`, `docs/fase_5.md` y este documento | Reparto de responsabilidades y validación. |

En `classXindeX.py` cambian únicamente `XindeX.__init__()`, las dos versiones
de `xavier_get_dicc_respuesta()` y `Over_Main.descomponer_cadena_guion()`,
además del import del intérprete.

## Continuación y fase pendiente de aprobación

**Fase 7: ejecución de acciones.** La extracción posterior está documentada en
[Fase 7](fase_7.md). Su alcance se acotó a la llamada directa y su tratamiento
de errores y cancelación, con riesgo bajo-medio. La navegación y los procesos
conservan su coordinación anterior.

**Fase 8: revisión final.** Validar conjuntamente navegación, restauración,
configuración, ayudas y procesos, y revisar la documentación. No añade nuevas
funcionalidades. No iniciada.
