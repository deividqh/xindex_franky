# Fase 7: ejecución directa de acciones

## Resultado

Se ha extraído la llamada directa de una acción de
`Over_Main.terminator_executor()` a `EjecutorAcciones`, en
`XindeX/ejecutor_acciones.py`.

Cada `Over_Main` crea su propio ejecutor mediante composición. El ejecutor no
guarda estado, no conoce el menú y recibe únicamente la función, el nombre
visible de la opción y el título que debe utilizar en los avisos.

La suite anterior pasaba 96 pruebas. Se añaden 11 pruebas y la suite completa
pasa 107 pruebas en Windows con Python 3.13.

## Alcance aprobado

La extracción se limita a la llamada de la función y su tratamiento de errores
y cancelación. Con este alcance, el riesgo estimado se ajustó a bajo-medio.
No se mueve el despacho completo de comandos ni la navegación.

| Componente | Responsabilidad |
|---|---|
| `Over_Main` | Localizar la opción y su función, aplicar `b_mode_all`, decidir la modalidad y coordinar navegación, presentación y procesos. |
| `EjecutorAcciones` | Llamar a una función sin parámetros y aplicar la política actual de errores y cancelación de la ejecución directa. |
| `GestorProcesos` | Conservar el arranque, consulta y parada de procesos. |

La clase base `XindeX` conserva su ejecutor anterior. No se altera su
comportamiento ni se amplía la protección de errores a otras operaciones.

## Comportamiento conservado

- La función se llama una sola vez, sin parámetros. La aplicación sigue
  preparando o pidiendo sus datos dentro de la propia acción.
- El retorno de la acción se descarta; el ejecutor y la rama directa de
  `terminator_executor()` continúan devolviendo `None`.
- Una opción con función `None` no se delega. El ejecutor también admite
  `None` como operación vacía cuando se utiliza directamente.
- `b_mode_all` se comprueba antes de delegar. La política de padres e hijos
  permanece en `Over_Main`.
- Un `Exception` de la acción muestra el mismo contexto en stdout y el
  traceback completo en stderr. Se puede ejecutar después otra acción.
- Ctrl+C durante la acción conserva el aviso `Operacion cancelada.` y permite
  continuar. Los bloques `finally` de la acción siguen ejecutándose.
- `SystemExit` y cualquier otra excepción que no sea `Exception` ni
  `KeyboardInterrupt` se propagan con su identidad. No se convierten en
  avisos ni cancelaciones.
- Los fallos del motor ajenos a la acción y los fallos al emitir diagnósticos
  se propagan; no hay una captura que englobe la coordinación.
- Las acciones siguen pudiendo modificar datos o configuración y abrir menús.
  El ejecutor no restaura ni deshace sus efectos.
- Los procesos reciben la misma función original mediante `lanzar_proceso()`.
  No se sustituye su target por el nuevo ejecutor ni por un envoltorio.
- La navegación, lectura, ayudas, filtros, carga, arranque y Ctrl+C durante la
  entrada conservan sus implementaciones anteriores.

El bloque `try/except` trasladado es equivalente al anterior según la
comparación del árbol sintáctico. El traceback localiza ahora la llamada de la
acción en `ejecutor_acciones.py`; sus rutas y líneas reflejan la nueva ubicación.
No se filtran ni recortan las trazas o sus cadenas de excepciones.

## Uso independiente

El módulo solo utiliza `traceback` de la biblioteca estándar. No importa
`XindeX`, `Franky`, `VistaTerminal`, `Many_Menus` ni `GestorProcesos`.
No lee entradas ni crea procesos; emite únicamente los diagnósticos indicados.

```python
from XindeX.ejecutor_acciones import EjecutorAcciones


def calcular():
    print(3 + 4)


ejecutor = EjecutorAcciones()
ejecutor.ejecutar(calcular, opcion="Calcular", titulo_menu="Ciencias")
```

La clase y su método incluyen ejemplos de llamada en sus docstrings.

## Validación

Las once pruebas nuevas comprueban:

1. Una sola llamada y descarte del valor retornado.
2. Función `None` sin ejecución ni avisos.
3. Contexto, traceback completo y cadena de excepciones, con ejecución posterior.
4. Ctrl+C, limpieza mediante `finally` y continuidad sin traceback.
5. Propagación de `SystemExit` y de una `BaseException` propia.
6. Propagación de un fallo al mostrar el traceback.
7. Importación y ejecución independiente en otro intérprete.
8. Delegación de la función original y su contexto, preservando el retorno público.
9. Comprobación de directorios y opciones pendientes antes de delegar.
10. Procesos normales y demonio sin pasar por el ejecutor directo.
11. Propagación de un fallo del ejecutor fuera de la llamada de la acción.

La suite completa incluye las pruebas anteriores de acciones que fallan,
cancelación al pedir datos, `SystemExit`, errores de motor y arranque, apertura
de secciones, cambios de configuración, restauración del padre, las 87 entradas
de referencia, las 14 capturas visuales y procesos reales de pocos segundos.

```powershell
python -B -X utf8 -m unittest discover -s tests -v
```

La validación se ha realizado en Windows. No se ha ejecutado esta fase en Ubuntu.

## Archivos de esta fase

| Archivo | Cambio |
|---|---|
| `XindeX/ejecutor_acciones.py` | Nuevo ejecutor directo sin estado. |
| `XindeX/classXindeX.py` | Import, ejecutor por instancia de `Over_Main` y delegación de la llamada directa. |
| `tests/test_ejecutor_acciones.py` | Once pruebas de política y delegación. |
| `README.md`, `docs/fase_6.md` y este documento | Responsabilidades, alcance y validación. |

En `classXindeX.py` solo cambian el import, `Over_Main.__init__()` y el bloque de
llamada directa de `Over_Main.terminator_executor()`. Se mantienen todas las
firmas y decoradores anteriores. `begin_asterisco()` permanece intacto y no hay
estado del ejecutor que deba añadirse a su restauración.

## Fase 8 pendiente de aprobación

Revisión final del conjunto: navegación, restauración, configuración, ayudas,
acciones y procesos, junto con la documentación. No añade funcionalidades.
No se ha iniciado esta fase.
