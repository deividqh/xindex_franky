# Validación de las fases 1 y 2

## Alcance

Las fases 1 y 2 no extraen clases ni cambian la sintaxis del índice.
El único método de producción modificado es Over_Main.begin_asterisco().
La fase 3 queda pendiente de aprobación.

## Fase 1: referencia de funcionamiento

La ejecución inicial de la suite tenía 38 pruebas y un error:
una prueba importaba funciones_over_main, un módulo que el usuario ha renombrado.
No se modificaron sus archivos de acciones, main.py ni los documentos de menú.

La prueba de construcción de los ejemplos utiliza ahora acciones inertes de
prueba para los nombres escritos en el TXT. Esto comprueba la preparación y la
construcción con el motor real sin ejecutar funciones del usuario. La detección
de acciones inexistentes sigue cubierta por sus pruebas específicas.

Se añadieron siete pruebas de referencia:

| Comportamiento | Referencia comprobada |
|---|---|
| Índices a | a, a.1, a.2, b en el ejemplo de prueba. |
| Índices A | A, A.1, A.2, B. |
| Índices 1 | 1, 1.1, 1.2, 2. |
| Cadenas a1, 1a, A1 y 1A como tipo_index | Actualmente generan el mismo ejemplo que A; se registra ese comportamiento sin modificarlo. |
| Entrada de índices | Se reconocen a1 y a.1. |
| Comandos | Se preservan **, =>, [], =, rangos, búsquedas, procesos y controles directos. |
| b_loop=False | Devuelve la selección sin ejecutar la acción, tanto en XindeX como en Over_Main. |
| b_loop=True | Ejecuta y devuelve True al salir con <<<. |
| b_mode_all | Mantiene la diferencia entre ejecutar padres e impedir su acción en modo directorio. |
| Polimorfismo | mystyca() utiliza la lectura y ejecución del objeto Over_Main. |
| Valores predeterminados | XindeX conserva b_mode_all=True y Over_Main conserva False. |

Resultado de la fase 1, antes de modificar el motor: 45 pruebas correctas.
Esta referencia registra el comportamiento actual; no certifica que las
funciones particulares de los ejemplos estén libres de errores.

## Fase 2: regreso desde un submenú interno

begin_asterisco() guarda exclusivamente el contexto temporal: nivel activo,
cabecera, margen, datos del índice y tableros de presentación.

En una salida normal continúa recalculando y dibujando el padre. Así se
mantienen los cambios intencionados de configuración realizados por una acción.

Si falla la apertura o la reconstrucción, finally recupera las referencias del
contexto anterior. No vuelve a dibujar dentro de finally: un segundo fallo no
debe reemplazar la excepción original.

No se restaura todo el objeto. Los procesos, las acciones del usuario y los
cambios de configuración quedan fuera del estado temporal.

Se añadieron ocho pruebas:

1. Salida normal y redibujado del padre.
2. Dos niveles internos anidados y selección correcta al regresar.
3. Ctrl+C mientras se espera una opción en el submenú.
4. Fallos durante la apertura, incluyendo RuntimeError, KeyboardInterrupt y SystemExit.
5. Error después de abrir, conservando el registro de procesos y permitiendo reutilizar el menú.
6. Fallo al redibujar el padre, conservando la excepción y los tableros anteriores.
7. Reconstrucción incompleta que devuelve None.
8. Cambios de tipo de índice y modo realizados desde una acción.

Las pruebas nuevas reprodujeron los problemas antes de la corrección.
Resultado final: 53 pruebas correctas en Windows con Python 3.13.
No se ha validado esta fase en Ubuntu ni se han lanzado servicios reales.

## Repetir la verificación

Desde la raíz del proyecto:

```powershell
python -B -X utf8 -m unittest discover -s tests -v
```

Comprobación manual con el archivo menu_interactivo.txt:

1. Ejecutar python -X utf8 main.py.
2. Entrar en Ciencias con b.
3. Abrir Matemáticas con **a.
4. Introducir <<< y comprobar que se recupera Ciencias.
5. Consultar ? y comprobar las definiciones y funciones.
6. Volver a abrir **a y pulsar Ctrl+C en la entrada: debe regresar a Ciencias.
7. Introducir <<< para regresar a Asignaturas y repetirlo para salir.

## Siguiente fase propuesta

Fase 3: extraer MenuDvd a XindeX/menu_dvd.py, manteniendo su nombre y su import
desde XindeX.classXindeX. Se conservarían los constructores, métodos y
asociaciones de opciones con funciones. No se retiraría todavía la herencia.

Riesgo estimado: bajo-medio, principalmente imports, tipos y comportamiento de
las listas y validaciones. La extracción posterior está documentada en
[Fase 3](fase_3.md).
