# Fase 5: presentación en VistaTerminal

## Resultado

Se ha extraído la presentación a `XindeX/vista_terminal.py` mediante composición.
Cada `XindeX`, incluido `Over_Main`, crea una `VistaTerminal`. La vista recibe
datos y tableros; no guarda otra copia del menú activo y no importa el motor.

La suite anterior pasaba 72 pruebas. Tras añadir 13 pruebas de presentación,
la suite completa pasa 85 pruebas en Windows con Python 3.13.

## Reparto de responsabilidades

| Componente | Responsabilidad tras esta fase |
|---|---|
| `MenuDvd` | Datos de un nivel y asociación de opciones con funciones. |
| `XindeX` | Genealogía, índices, preparación de los datos y coordinación del ciclo principal. |
| `Over_Main` | Interpretación de comandos, decisiones de ejecución, navegación y petición de datos. |
| `VistaTerminal` | Columnas visuales, tableros, prompt, ayudas, búsquedas, filtros, rangos, estilos y colores. |
| `GestorProcesos` | Registro, arranque, consulta y parada de procesos. |
| `Many_Menus` | Registro de secciones, relaciones y ruta de navegación. |

La vista utiliza `Franky` para dibujar y `Sdata.big_text()` para los títulos de
ayuda existentes. No llama a `input()` ni a `Sdata.get_data()`, no modifica las
opciones válidas y no ejecuta acciones o procesos. Los diagnósticos de carga,
acción y procesos permanecen junto a sus operaciones actuales.

## Compatibilidad

- Se conservan las firmas y los decoradores de todos los métodos anteriores.
- `mystyca()` mantiene sus llamadas a los métodos sobrescritos por `Over_Main`.
- `F_RANK_Y` y `F_RANK_Y_DEF` siguen accesibles y configurables desde el motor.
- Los tableros, la matriz y el ancho conservan su ubicación y significado.
- La vista no guarda tableros, rutas ni selección; no introduce estado que deba
  añadirse a la restauración de `begin_asterisco()`.
- `begin_asterisco()` no se ha modificado y conserva las pruebas de restauración
  normal, navegación anidada, cancelación y fallo durante la reconstrucción.
- Los filtros y búsquedas siguen siendo vistas: no limitan las acciones válidas.
- Las consultas anteriores a métodos sobrescribibles de definiciones y nombres
  de función se mantienen al preparar la matriz.
- `Over_Main.ayuda_xindex()`, `Over_Main.ayuda_funciones()`, `api_buscar()` y
  `color_str()` siguen disponibles como fachadas. Los textos de ayuda se han
  trasladado conservando su contenido, incluidos los ejemplos anteriores.
- El formato TXT, el módulo de acciones, la captura de errores, Ctrl+C y el
  funcionamiento de los procesos conservan sus pruebas anteriores.

## Corrección de un fallo previo de búsqueda

Durante la captura de referencias se reprodujo un error anterior a la
extracción: una búsqueda sin coincidencias creaba un `Franky` de cero filas.
Después, al insertar el aviso, fallaba con `AttributeError` por falta de
`lst_celdas` y se interrumpía el menú.

La vista reserva al menos una fila para mostrar el aviso ya previsto.
El contador sigue indicando cero resultados y se puede seleccionar otra
acción. Esta es la única corrección funcional añadida en la fase.

No se han modificado los rangos, la normalización de índices ni los textos de
ayuda para corregir otras peculiaridades del comportamiento anterior.

## Validación

Antes de cambiar el motor se capturaron 14 escenarios con el motor y `Franky`
reales. La referencia está en `tests/referencias/terminal_fase_4.json` y contiene
texto, secuencias de color, espacios, prompts, matriz, índices, ancho, retorno
y acciones ejecutadas. No se ha regenerado para aceptar la nueva salida.

Las comparaciones exactas cubren:

1. Índices alfabéticos en ambos casos y numéricos.
2. Cabecera de texto, cabecera ausente y cabecera de varias filas.
3. La clase base `XindeX` además de `Over_Main`.
4. `?`, las funciones visibles y el cambio de modo mediante `#`.
5. Redibujado mediante `<`.
6. Prefijos y rangos, incluido un rango escrito en orden inverso.
7. Búsqueda sin distinguir mayúsculas y minúsculas.
8. Ayudas `??` y `help`, con su texto completo y colores.
9. Cambio de estilo y color, redibujado y cancelación de sus entradas.
10. Apertura con `**` y regreso al padre.
11. Ruta de varias secciones con el nivel actual en verde claro.

También se comprueba la búsqueda sin coincidencias y la ejecución posterior
de otra acción, el aviso de búsqueda sin menú cargado, los tableros
personalizados y la importación y dibujo de la vista en un intérprete separado
sin cargar el motor, `Many_Menus` ni `GestorProcesos`.
Se simula además un fallo al crear el tablero del hijo, sus definiciones o el
tablero del padre al regresar: el error se propaga, se recuperan las referencias
anteriores y el mismo objeto permite volver a ejecutar una acción.

La suite completa incluye las pruebas anteriores de acciones, excepciones,
Ctrl+C, restauración de estado y procesos reales de pocos segundos.
No se ha validado esta fase en Ubuntu ni se ha probado visualmente con un
emulador de terminal distinto del entorno Windows disponible.

```powershell
python -B -X utf8 -m unittest discover -s tests -v
```

## Comprobación manual

Arrancar el proyecto como hasta ahora y probar:

1. `?`, `??`, `help` y `<`: misma información y aspecto.
2. `=a` y `1-3`: mismas filas filtradas según los índices del menú actual.
3. `"texto inexistente"`: aviso de cero coincidencias y posibilidad de continuar.
4. `@` y `$`: cambiar estilo y color; después comprobar `<` y `?`.
5. Abrir una sección o un padre con `**`, volver con `<<<` y comprobar el
   contenido, los índices y la ruta restaurados.

Para revisar procesos sigue disponible la demostración de la fase 4:

```powershell
python -B -X utf8 -m ejemplos.procesos_breves
```

## Archivos de esta fase

| Archivo | Cambio |
|---|---|
| `XindeX/vista_terminal.py` | Nueva clase de presentación y ayudas trasladadas. |
| `XindeX/classXindeX.py` | Composición con la vista y delegación de operaciones visuales. |
| `tests/test_vista_terminal.py` | Trece pruebas de compatibilidad, búsqueda y restauración. |
| `tests/referencias/terminal_fase_4.json` | Catorce capturas de la versión anterior. |
| `README.md`, `docs/fase_4.md` y este documento | Documentación de la separación y validación. |

La continuación está documentada en [Fase 6](fase_6.md). Las fases 7 y 8
quedan pendientes de aprobación.
