# Fase 4: extracción de GestorProcesos

## Resultado

El registro y las operaciones con multiprocessing se han separado en
XindeX/gestor_procesos.py. Este módulo no imprime, no pide datos y no depende
de Franky ni de Sdata.

Over_Main conserva la presentación, los colores y la confirmación de parada
conjunta. Sus métodos públicos delegan las operaciones en un gestor propio.

La suite previa pasaba 61 pruebas. Se añadieron 11 pruebas específicas y la
suite completa pasa 72 pruebas en Windows con Python 3.13.
Las pruebas nuevas utilizan procesos reales con spawn y trabajos de 2 a 4
segundos. Los procesos se recogen incluso si falla una comprobación.

## Compatibilidad

Se conservan los métodos y sus retornos:

- lanzar_proceso(proceso, demonio=False, terminal=False, *args, **kwargs).
- listar_procesos().
- detener_proceso(proceso).
- detener_all_procesos().

El parámetro terminal sigue aceptándose y continúa sin abrir otra terminal.
Los métodos públicos continúan devolviendo None. El gestor interno devuelve
datos para que Over_Main presente los mismos mensajes.

dicc_procesos sigue siendo el diccionario accesible desde cada Over_Main.
Una propiedad compatible conecta su lectura y asignación con el registro del
gestor. Las modificaciones directas del diccionario se mantienen.

- Cada Over_Main conserva su propio registro.
- El nombre de la función sigue identificando el proceso.
- No se duplica una función que ya esté viva en ese registro.
- Una función terminada puede volver a lanzarse.
- Los terminados permanecen registrados, como antes.
- La parada acepta nombre, PID o PID escrito como texto.
- La cadena vacía solicita la confirmación para detener todos.
- Cancelar o responder algo distinto de s conserva los trabajadores.
- La función original se utiliza como target, sin envoltorios locales nuevos.
- Los errores de arranque de procesos conservan su tratamiento anterior.

No se han modificado el intérprete de comandos, la navegación, el formato TXT
ni las acciones del usuario.

## Pruebas realizadas

1. Finalización natural, argumentos posicionales, argumentos nombrados y estados.
2. Rechazo de duplicados vivos.
3. Parada por nombre, PID y PID textual.
4. Identificadores ausentes.
5. Nuevo lanzamiento después de finalizar.
6. API pública, retorno, parámetro terminal y asignación del registro.
7. Registros independientes y flags demonio/no demonio.
8. Confirmación y cancelación de parada conjunta.
9. Error al arrancar sin registro parcial.
10. Comandos =>, [], list, stop y kill con procesos reales.
11. Importación del gestor sin cargar la interfaz.

También se ejecutó la demostración manual con una tarea real de cinco segundos,
su listado y su cierre, sin traceback.
No se ha validado esta fase en Ubuntu ni se han lanzado servicios del sistema.

## Demostración manual

Desde la raíz del proyecto:

```powershell
python -B -X utf8 -m ejemplos.procesos_breves
```

La tarea a dura cinco segundos; la tarea b dura ocho.

1. Introducir =>b y después list para ver un proceso vivo.
2. Introducir stop tarea_ocho_segundos y repetir list: debe aparecer terminado.
3. Introducir =>a, esperar cinco segundos y repetir list: termina naturalmente.
4. Introducir [b] y consultar list: debe mostrar el flag demonio.
5. Introducir stop, responder n y comprobar que la tarea no se ha detenido.
6. Repetir stop y responder s para detener las tareas vivas.
7. Introducir <<< para salir.

Si una tarea ya ha terminado al escribir el comando de parada, se informa de
ello. Basta con volver a lanzarla para repetir la prueba.
La demostración espera y recoge sus trabajadores al terminar.

Los flags de multiprocessing no convierten los trabajadores en servicios
persistentes ni garantizan independencia de una sesión SSH. No se altera
esa semántica en esta fase.

## Archivos de esta fase

| Archivo | Cambio |
|---|---|
| XindeX/gestor_procesos.py | Registro, arranque, consulta y parada de procesos. |
| XindeX/classXindeX.py | Gestor por instancia, acceso compatible al registro y delegación. |
| tests/test_procesos.py | Once pruebas con trabajadores breves. |
| ejemplos/procesos_breves.py | Demostración manual con tareas de cinco y ocho segundos. |
| README.md y docs/fase_3.md | Actualización de la documentación. |

Para repetir la suite:

```powershell
python -B -X utf8 -m unittest discover -s tests -v
```

## Continuación

Fase 5: extraer VistaTerminal manteniendo la representación actual, los colores,
la ruta de navegación, la ayuda y las vistas de búsqueda y rangos.

Riesgo estimado: medio, principalmente formato y restauración de la vista.
La extracción posterior está documentada en [Fase 5](fase_5.md).
