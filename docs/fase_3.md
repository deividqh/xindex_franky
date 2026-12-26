# Fase 3: extracción de MenuDvd

## Resultado

MenuDvd se ha trasladado a XindeX/menu_dvd.py.
Sus seis métodos conservan exactamente su implementación, comprobada mediante
comparación del árbol sintáctico antes y después de la extracción.

La suite previa pasaba 53 pruebas. Tras añadir ocho comprobaciones específicas
de compatibilidad, la suite completa pasa 61 pruebas en Windows con Python 3.13.

## Compatibilidad

Las dos rutas de importación devuelven el mismo objeto de clase:

```python
from XindeX.classXindeX import MenuDvd
from XindeX.menu_dvd import MenuDvd
```

classXindeX.py importa y vuelve a exponer la clase; no se ha creado una segunda
versión ni una subclase de compatibilidad.

- XindeX continúa heredando de MenuDvd.
- Over_Main continúa heredando de XindeX.
- Se conservan constructores, métodos, atributos y efectos sobre las listas.
- addX() sigue construyendo objetos de esa misma clase.
- No cambian los índices, la navegación, la ayuda ni la ejecución de acciones.
- El modelo se puede importar sin cargar classXindeX.py ni Franky.py.
- Los diagnósticos y validaciones actuales se conservan; no se han corregido
  ni reinterpretado casos de normalización durante esta extracción.

La ubicación interna de la clase pasa a ser XindeX.menu_dvd.MenuDvd.
Se han comprobado en intérpretes nuevos tanto la serialización actual como la
lectura de referencias pickle a la ruta anterior XindeX.classXindeX.MenuDvd.
Estas pruebas utilizan únicamente datos creados por la propia suite.

## Archivos de esta fase

| Archivo | Cambio |
|---|---|
| XindeX/menu_dvd.py | Modelo extraído, sin dependencias de Franky ni del motor. |
| XindeX/classXindeX.py | Retirada de la definición local e import compatible. |
| tests/test_menu_dvd.py | Ocho comprobaciones de compatibilidad. |
| README.md | Actualización de la estructura y enlace a esta validación. |
| docs/fases_1_2.md | Enlace a la fase ya completada. |

No se han editado main.py, los TXT, las funciones del usuario, Many_Menus,
Preparador_Menu, Franky ni dato_seguro durante esta fase.

## Repetir las pruebas

```powershell
python -B -X utf8 -m unittest discover -s tests -v
```

Las comprobaciones de navegación manual de fases_1_2.md siguen siendo aplicables.
No se ha validado esta fase en Ubuntu ni se han lanzado servicios reales.

## Siguiente fase pendiente de aprobación

Fase 4: extraer GestorProcesos a XindeX/gestor_procesos.py.
Over_Main conservaría sus métodos públicos y delegaría el trabajo en ese gestor.
Se mantendría un registro de procesos por Over_Main, como ahora.

Riesgo estimado: medio-alto, por el arranque, la serialización de funciones y el
ciclo de vida de los procesos. Requiere pruebas con procesos pequeños y
controlados. La extracción posterior está documentada en
[Fase 4](fase_4.md).
