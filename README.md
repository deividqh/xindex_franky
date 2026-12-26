# XindeX Franky

Motor de menús jerárquicos para terminal. Los menús se escriben en archivos de
texto y cada opción puede ejecutar una función de Python o abrir otra sección.

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![Interfaz](https://img.shields.io/badge/interfaz-terminal-2F3136)
![Plataforma](https://img.shields.io/badge/entorno_principal-Windows-0078D4?logo=windows)
![Estado](https://img.shields.io/badge/estado-en_desarrollo-F59E0B)

## Qué permite hacer

- Crear menús de profundidad variable mediante indentación.
- Mantener varios archivos de menú y elegir cuál ejecutar desde `main.py`.
- Usar una raíz implícita llamada `Menu` o declarar una raíz `[Nombre]`.
- Abrir secciones independientes desde una opción del menú.
- Abreviar los nombres de sección en la ruta mediante `AS`.
- Asociar opciones con funciones de un módulo Python opcional.
- Ejecutar funciones en elementos finales y en categorías con hijos.
- Usar índices numéricos, alfabéticos o mixtos.
- Buscar, filtrar y mostrar rangos del índice.
- Cambiar estilos, colores y marcos de la terminal.
- Ejecutar acciones directamente, en segundo plano o como procesos demonio.

El proyecto utiliza un único punto de entrada: `main.py`.

`Preparador_Menu` interpreta el TXT y produce definiciones de niveles. `Many_Menus` contiene un diccionario de objetos `Over_Main`, uno por sección; resuelve sus acciones y relaciones. Cada `Over_Main` construye sus niveles con `addX()` y gestiona su interacción mediante `mystyca()`.

## Requisitos

- Python 3.12 o posterior.
- `colorama==0.4.6`.
- `pyfiglet==1.0.4`.

Windows es el entorno principal. La limpieza de pantalla se centraliza en
`limpiar_terminal()`: utiliza `cls` en Windows y `clear` disponible en Unix.
Se omite si la salida está redirigida, no hay terminal o `TERM` no es utilizable.
Los fallos del sistema al limpiar no impiden continuar con el menú.
La validación completa en Ubuntu sigue pendiente, especialmente procesos y señales.

## Descargar el proyecto

### Opción 1: Git

```powershell
git clone https://github.com/deividqh/xindex_franky.git
cd xindex_franky
```

### Opción 2: archivo ZIP

1. Descarga el repositorio como ZIP.
2. Descomprime el archivo.
3. Abre PowerShell dentro de la carpeta descomprimida.

## Crear el entorno e instalar dependencias

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Si PowerShell impide activar el entorno:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Linux o macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Ejecutar la aplicación

```powershell
python main.py
```

La aplicación dibuja el menú seleccionado y espera una opción como `a`, `a.1`
o `b.2.1`.

Si la consola no puede imprimir caracteres como `■`, activa UTF-8 antes de
ejecutar:

```powershell
$env:PYTHONUTF8 = "1"
python main.py
```

También puede utilizarse:

```powershell
python -X utf8 main.py
```

## Elegir el archivo de menú

La ruta se declara explícitamente en `main.py`:

```python
ARCHIVO_MENU = Path(__file__).resolve().with_name("menu.txt")
```

Para probar el ejemplo por secciones:

```python
ARCHIVO_MENU = Path(__file__).resolve().with_name("menu_interactivo.txt")
```

Puedes crear tantos archivos como necesites:

```text
menu.txt
menu_interactivo.txt
menu_pruebas.txt
menu_administracion.txt
```

Solo hay que cambiar `ARCHIVO_MENU`; no es necesario crear otro lanzador.

Si los menús están dentro de una subcarpeta:

```python
ARCHIVO_MENU = Path(__file__).resolve().parent / "menus" / "menu_pruebas.txt"
```

Una ruta inexistente detiene el arranque e informa de la ruta buscada.

## Elegir el módulo de acciones

El módulo es opcional y puede tener cualquier nombre. El `main.py` actual
utiliza `funciones_menu.py` con el alias `FUNCIONES_MENU`:

```python
try:
    import funciones_menu as FUNCIONES_MENU
except ImportError:
    FUNCIONES_MENU = None
```

También sería válido:

```python
import acciones_historia as FUNCIONES_MENU
```

El gestor recibe el módulo mediante `acciones=FUNCIONES_MENU`.
`Preparador_Menu` interpreta el TXT y conserva los nombres de las acciones;
`Many_Menus` los resuelve contra el módulo importado. El preparador no recibe
ni importa ese módulo.

### Ejecutar sin módulo de acciones

Sustituye el bloque de importación por:

```python
FUNCIONES_MENU = None
```

En ese modo:

- Las funciones escritas después de `>>>` quedan como `None`.
- Las referencias `>>> [Seccion]` continúan funcionando.
- La aplicación muestra un aviso con las líneas que han quedado sin función.
- Cada acción sin resolver se avisa al cargar, con archivo, línea, error y acción.

### Validación cuando existe un módulo

Cuando `FUNCIONES_MENU` contiene un módulo:

- Una función existente y ejecutable se asocia a la opción.
- Una función inexistente genera un aviso con archivo, línea, error y acción; se asocia `None`.
- Un atributo existente que no sea ejecutable genera un aviso y se asocia `None`.
- La carga continúa y el resto de opciones sigue disponible.
- Los avisos se imprimen al asociar las acciones y quedan en `Many_Menus.avisos`.
- Seleccionar una opción con acción `None` no ejecuta nada.

Si deseas dividir muchas acciones entre varios archivos, utiliza un módulo común
que importe y exponga las funciones de los demás módulos.

## Formato básico de `menu.txt`

Cada línea contiene un título visible. Cuatro espacios representan un nivel:

```text
Historia
    Historia Medieval
        Alta Edad Media
        Baja Edad Media
Geografia de España
    Rios de España
    Sistemas Montañosos
```

Como no hay encabezado, el preparador crea internamente una raíz llamada
`Menu`. El encabezado mostrado será `Menu`.

### Asociar funciones

El separador `>>>` une el título con el nombre de una función:

```text
Historia >>> funcion_historia
    Historia Medieval
        Alta Edad Media >>> exe_alta
        Baja Edad Media >>> exe_baja
Geografia de España
    Rios de España >>> exe_rios
```

Las funciones se buscan dentro del módulo importado como `FUNCIONES_MENU`.

Una línea sin `>>>`, o con `>>>` vacío, conserva la función `None` sin aviso.

## Funciones con parámetros

El TXT contiene nombres de acciones, no llamadas de Python. Este nombre no se
resolverá y generará un aviso, dejando la acción como `None`:

```text
Primera Guerra Mundial >>> exe_mundial(1)
```

Debe utilizarse un envoltorio sin parámetros:

```text
Primera Guerra Mundial >>> exe_mundial
```

Ejemplo del módulo de acciones:

```python
def exe_mundial():
    # ■ EL ENVOLTORIO PIDE O PREPARA LOS PARAMETROS.
    numero = input("Introduce 1 o 2: ").strip()
    if numero in ("1", "2"):
        _exe_mundial(int(numero))


def _exe_mundial(numero):
    # ■ ESTA FUNCION INTERNA EJECUTA LA ACCION REAL.
    print(f"{numero}ª Guerra Mundial")
```

No es necesario utilizar lambdas y el nombre visible de la función permanece
legible dentro de las ayudas de XindeX.

## Menú con una sección explícita

Este archivo produce el mismo árbol que un menú normal, pero su raíz se llama
`Humanidades`:

```text
[Humanidades]
Historia >>> funcion_historia
    Historia Medieval
        Alta Edad Media >>> exe_alta
        Baja Edad Media >>> exe_baja
Geografia de España
    Rios de España >>> exe_rios
```

El encabezado `[Humanidades]` no aparece como una opción del cuerpo. Define el
nombre y la cabecera del menú raíz.

## Menú interactivo por secciones

La primera sección es siempre el menú principal. Una referencia entre corchetes
abre el `Over_Main` independiente registrado para esa sección en `Many_Menus`:

```text
[Asignaturas]
Humanidades >>> [Humanidades]
Ciencias >>> [Ciencias]

[Humanidades]
Historia
    Historia Medieval
        Alta Edad Media >>> exe_alta
        Baja Edad Media >>> exe_baja
Geografia de España
    Rios de España >>> exe_rios

[Ciencias]
Matematicas
    Teorema de Pitagoras >>> exe_pitagoras
    Teorema de Tales >>> exe_tales
Fisica >>> exe_fisica
    Teorema de Arquimedes >>> exe_arquimedes
```

Comportamiento:

1. Arranca la primera sección: `Asignaturas`.
2. `Humanidades` abre un nuevo menú con sus propios índices.
3. `<<<` cierra `Humanidades` y devuelve el control a `Asignaturas`.
4. `Ciencias` funciona de la misma manera.

Los menús raíz y las secciones utilizan `b_mode_all=True`, por lo que una
categoría puede tener hijos y ejecutar también su propia función.

### Acrónimos de sección con AS

El encabezado de una sección admite un acrónimo opcional después de `AS`:

```text
[Asignaturas] AS Asig
Humanidades >>> [Humanidades]
Ciencias >>> [Ciencias]

[Humanidades] As Hum
Historia
    Historia Medieval

[Ciencias] as Cien
Fisica
    Inteligencia A. >>> [IA]

[IA]
Inteligencia Artificial
```

El acrónimo se utiliza exclusivamente en la ruta del prompt:

```text
■ (Asig) INTRO___
■ (Asig) (Hum) INTRO___
■ (Asig) (Cien) INTRO___
■ (Asig) (Cien) (IA) INTRO___
```

El nivel actual conserva su color verde claro. Los nombres de las secciones,
las cabeceras de los menús, las opciones, las funciones y las ayudas conservan
su contenido. En el ejemplo, la opción `Inteligencia A.` abre la sección `IA`,
que aparece como `(IA)` porque no tiene acrónimo.

Reglas:

- `AS`, `As`, `as` y `aS` significan lo mismo. Se normaliza la palabra clave;
  el texto del acrónimo conserva su escritura, como `Asig`, `Hum` o `Cien`.
- Todo el texto posterior a `AS` es el acrónimo. Puede contener varias palabras
  u otro `AS`; se recortan únicamente los espacios de los extremos.
- Sin `AS`, o con `AS` vacío, se muestra el nombre de la sección entre los
  corchetes iniciales. `[Ciencias] AS` es válido y muestra `(Ciencias)`.
  La raíz implícita `Menu` conserva también su comportamiento actual.
- La declaración solo corresponde a encabezados sin indentación, en el primer
  nivel del documento. No se aplica a opciones ni a submenús internos.
- `[Tema] as as` es válido: su nombre sigue siendo `Tema` y su acrónimo
  es `as`, por lo que se muestra `(as)`.
- Los acrónimos pueden repetirse porque son únicamente etiquetas visuales.
- `AS` no se admite después de `>>> [Seccion]`. Por ejemplo,
  `Inteligencia A. >>> [IA] AS I` es una referencia inválida.
- Los enlaces siguen utilizando el nombre real: `>>> [Humanidades]`.
  `Hum` no se convierte en un identificador alternativo para abrir el menú.

Preparación y presentación:

- Cada sección preparada incorpora el dato opcional `acronimo`, con `None`
  cuando no se declare o esté vacío.
- `Many_Menus.acronimos` conserva una relación nombre real → acrónimo,
  reiniciada al recargar el documento.
- `ruta_actual`, `menus`, `principal`, `padres` y `relaciones` utilizan los
  nombres reales. Solo `ruta_presentacion` recibe las etiquetas visibles.
- `VistaTerminal` dibuja las etiquetas recibidas sin interpretar `AS` ni
  conocer las relaciones entre secciones.

La implementación se concentra en seis funciones de dos archivos de producción:

| Archivo | Funciones | Responsabilidad del cambio |
|---|---|---|
| `XindeX/preparador_menu.py` | `_leer_encabezado()`, `_crear_seccion()`, `cargar()` | Leer el encabezado y conservar el acrónimo como metadato. |
| `XindeX/many_menus.py` | `__init__()`, `cargar_menus()`, `abrir_menu()` | Registrar los acrónimos y construir la ruta visible. |

Los nombres reales de sección siguen sujetos a las validaciones de duplicados
y ciclos. Los archivos sin `AS` mantienen su presentación anterior.

Las pruebas específicas cubren las variantes de mayúsculas de `AS`, su ausencia
o valor vacío, `as as`, varias palabras, acrónimos repetidos y referencias
inválidas. También cubren recargas, secciones con varios padres, restauración
de la ruta tras errores o cancelación, índices, acciones y el color del nivel
actual. Los archivos de menú del proyecto pueden seguir utilizándose tal cual.

## Raíz implícita y secciones posteriores

No es obligatorio comenzar con un encabezado. El contenido inicial pertenece a
la raíz implícita `Menu`, y más abajo pueden declararse otras secciones:

```text
Historia >>> funcion_historia
Geografia de España
    Rios de España >>> [Rios España]
    Sistemas Montañosos >>> exe_sistemas

[Rios España]
Mino >>> mino
Duero >>> duero
Tajo
```

El ejemplo equivale internamente a:

```text
[Menu]
Historia >>> funcion_historia
Geografia de España
    Rios de España >>> [Rios España]
    Sistemas Montañosos >>> exe_sistemas

[Rios España]
Mino >>> mino
Duero >>> duero
Tajo
```

Todos los elementos de la raíz implícita deben aparecer antes del primer
encabezado. Después de `[Rios España]`, las líneas pertenecen a esa sección
hasta encontrar otro encabezado.

Las referencias pueden apuntar a secciones declaradas más abajo porque todo el
archivo se valida antes de crear el primer menú.

## Secciones pendientes o vacías

### Referencia a una sección inexistente

```text
[Asignaturas]
Humanidades >>> [Humanidades]
```

Si `[Humanidades]` todavía no existe:

- El arranque continúa.
- Se muestra un aviso con archivo y línea.
- `Humanidades` permanece visible con función `None`.
- Al añadir `[Humanidades]` y volver a cargar el archivo, la navegación comienza a funcionar.

### Sección existente pero vacía

```text
[Asignaturas]
Ciencias >>> [Ciencias]

[Ciencias]
```

La sección puede abrirse. XindeX muestra en el cuerpo un elemento informativo
similar a:

```text
AVISO: Seccion [Ciencias] sin contenido (menu.txt, linea 4)
```

El elemento no ejecuta ninguna función y permite regresar con `<<<`.

## Reglas de indentación y tabuladores

- Cada nivel equivale a cuatro espacios.
- Un tabulador inicial equivale a cuatro espacios.
- Se pueden mezclar espacios y tabuladores si el resultado es múltiplo de cuatro.
- Los tabuladores después del título se consideran alineación visual.
- Los espacios y tabuladores alrededor de `>>>` no forman parte del título.
- Las líneas vacías se ignoran.
- No se puede saltar un nivel sin que exista su padre.

Ejemplos equivalentes:

```text
Ciencias >>> [Ciencias]
Ciencias        >>> [Ciencias]
Ciencias	>>>	[Ciencias]
```

Si una línea tiene una indentación incorrecta:

- Se registra un aviso.
- La línea se ignora.
- También se ignoran sus descendientes.
- La lectura continúa cuando aparece un nivel igual o menor.

Esto impide conectar accidentalmente una rama con otro padre.

## Validaciones del archivo

`Preparador_Menu` analiza todo el TXT. Después `Many_Menus` asocia las acciones
y valida las relaciones antes de llamar al primer `addX()`.

| Situación | Resultado |
|---|---|
| Archivo inexistente | Error fatal con ruta absoluta. |
| Archivo vacío | Error fatal. |
| Indentación incorrecta | Aviso; se descarta la línea y su rama. |
| Salto directo de nivel | Aviso; se descarta la rama. |
| Título hermano repetido | Error con línea y primera aparición. |
| Sección repetida | Error con línea y primera aparición. |
| `AS` vacío en un encabezado | Válido; se muestra el nombre real de la sección. |
| Acrónimos repetidos | Permitidos; solo afectan a la ruta visible. |
| `AS` después de `>>> [Seccion]` | Error con archivo y línea. |
| Nombre de acción con paréntesis o argumentos | Aviso si no se encuentra; queda como `None`. |
| Función inexistente con `FUNCIONES_MENU` configurado | Aviso con archivo, línea, error y acción; queda como `None`. |
| Acción sin `>>>` o con `>>>` vacío | Queda como `None`, sin aviso. |
| Atributo de acción no ejecutable | Aviso; queda como `None`. |
| Función escrita sin módulo de acciones | Aviso; queda como `None`. |
| Referencia a sección inexistente | Aviso; queda como `None`. |
| Referencia circular entre secciones | Error fatal. |
| Sección no accesible desde la principal | Aviso. |
| Sección vacía | Aviso y elemento informativo en el cuerpo. |
| Referencia de sección con hijos locales | Error fatal. |

Los títulos repetidos se comprueban entre elementos hermanos ignorando
mayúsculas y minúsculas. El mismo título sí puede aparecer en ramas o secciones
diferentes.

## Controles de XindeX

Además de seleccionar un índice visible, `Over_Main` reconoce:

| Entrada | Acción |
|---|---|
| `<<<` | Sale del menú actual. En una sección enlazada, vuelve al anterior. |
| `<` | Limpia y vuelve a dibujar el menú. |
| `?` | Muestra el índice con definiciones y funciones. |
| `??` | Muestra la ayuda de controles. |
| `help` | Muestra la ayuda de la API. |
| `#` | Alterna el modo de ejecución de padres. |
| `@` | Solicita un estilo visual. |
| `$` | Solicita un color para el marco. |
| `**b` | Abre como submenú interno el elemento padre indicado. |
| `=b1` | Muestra las líneas cuyo índice comienza por ese prefijo. |
| `3-8` | Muestra ese rango de filas. |
| `"procesos"` | Busca ese texto en el índice actual. |
| `=>c2` | Ejecuta la función en un proceso independiente. |
| `[c2]` | Ejecuta la función como proceso demonio. |
| `list` / `listar` | Lista los procesos iniciados. |
| `stop 1234` / `kill 1234` | Detiene el proceso con ese PID. |

Los índices son ejemplos. Debes utilizar índices que existan en el menú
mostrado.

Las opciones `@` y `$` muestran los estilos y colores disponibles en Franky.
Utilizan `BETWEEN`: un nombre no admitido vuelve a solicitarse, las mayúsculas
se aceptan y `<<<` cancela la petición conservando la configuración anterior.

## Errores de acciones y Ctrl+C

- Si una función ejecutada directamente falla, se muestra la opción y el menú
  afectados, junto con el traceback completo. Después se puede elegir otra
  opción en el mismo menú.
- Ctrl+C mientras se ejecuta una función o se solicitan sus datos cancela esa
  acción y permite continuar. La cancelación no deshace cambios ya realizados.
- Ctrl+C mientras se espera una opción tiene el mismo efecto que `<<<`:
  regresa de una sección o sale del menú principal.
- Los errores del motor fuera de la llamada de la acción se propagan.
- El arranque conserva sus errores y su traceback. No se captura Ctrl+C durante
  la carga ni se convierten los errores de configuración en `SystemExit`.

La captura de errores de acciones se aplica a las funciones ejecutadas en el
proceso del menú. El tratamiento de los procesos secundarios se mantiene.
El comando `?` conserva su consulta de definiciones y funciones.

## Configuración de los menús

El punto de entrada crea el gestor con:

```python
menus = Many_Menus(
    tipo_index="a",
    b_mode_all=True,
    b_loop=True,
)
```

| Parámetro | Uso |
|---|---|
| `tipo_index` | Formato: `"1"`, `"a"`, `"A"`, `"a1"`, `"1a"`, `"A1"` o `"1A"`. |
| `b_mode_all` | `True` permite ejecutar categorías con hijos; `False` las trata como directorios. |
| `b_loop` | `True` mantiene el menú activo hasta recibir `<<<`. |

Todas las secciones reciben la misma configuración del gestor. `Over_Main` mantiene su API original y sus valores predeterminados propios.

## Gestión de secciones y parentesco

```python
from XindeX.many_menus import Many_Menus
import funciones_menu as FUNCIONES_MENU

menus = Many_Menus()
menus.cargar_menus("menu_interactivo.txt", acciones=FUNCIONES_MENU)

print(menus.principal)                       # Asignaturas
print(menus.get_padres("IA"))                # ['Ciencias']
print(menus.get_padres("IA", todos=True))    # ['Ciencias', 'Asignaturas']
menus.abrir_menu()                           # Abre el principal
```

`ejecutar_menu(archivo_menu, acciones)` reúne la preparación y apertura para el
punto de entrada. `cargar_menus()` permite consultar la estructura sin iniciar la
interacción; `abrir_menu(nombre)` abre una sección ya registrada.

- `menus`: diccionario sección → objeto `Over_Main` independiente.
- `acronimos`: diccionario nombre real → texto de `AS`, o `None` si falta o está vacío.
- `principal`: primera sección del documento, incluida la implícita `Menu`.
- `padres`: padres directos por sección. Un destino puede tener varios padres.
- `get_padres(nombre, todos=True)`: antecesores sin duplicados, empezando por los padres directos.
- `relaciones`: origen, destino, nivel interno, opción y línea de cada enlace.
- `ruta_actual`: secciones recorridas en la navegación activa; es distinta de todos los antecesores posibles.
- `menu_actual`: sección activa, o `None` fuera de la interacción.

El texto de entrada muestra la ruta recorrida, por ejemplo
`■ (Asignaturas) (Ciencias) (IA) INTRO___`, con la sección actual en verde claro.
Si una sección declara `AS`, se utiliza su acrónimo en esa ruta; los nombres
devueltos por las consultas de parentesco mantienen su valor original.
Un `Over_Main` independiente muestra su título local en ese mismo color.

Al regresar de una sección se restauran la ruta y el menú activo, incluso si
ocurre una excepción. El contexto permanece dentro de `Many_Menus`: el módulo
de acciones solo aporta funciones y el gestor no añade ni modifica sus atributos.
Cada sección reutiliza su objeto registrado. Los ciclos se rechazan para evitar
reabrir recursivamente un objeto que ya está activo.

El preparador devuelve un diccionario ordenado de secciones. Cada sección
contiene su línea inicial, `acronimo` y una lista `niveles`; cada nivel tiene `titulo`,
`padre`, `ipadre`, `lst_items` y `lineas`. Las acciones de `lst_items` son nombres
o `None`: `Many_Menus` las sustituye por funciones antes de llamar a `addX()`.
El preparador conserva el orden y el gestor elige cuál es el principal.

## Usar XindeX directamente con `addX()`

El formato TXT es la vía recomendada. También puede utilizarse el motor de forma
manual:

```python
from XindeX.classXindeX import Over_Main


def saludar():
    print("Hola desde XindeX")


menu = Over_Main(tipo_index="a", b_mode_all=True, b_loop=True)

menu.addX(
    titulo="principal",
    padre=None,
    ipadre=None,
    lst_items=[
        ("Acciones", None),
        ("Saludar", saludar),
    ],
)

menu.addX(
    titulo="acciones",
    padre="principal",
    ipadre="Acciones",
    lst_items=[
        ("Otra opción", None),
    ],
)

menu.mystyca(
    titulo="principal",
    head_datapush="Mi aplicación",
    pad_x=5,
)
```

### API mínima

#### `addX(titulo, lst_items, padre, ipadre)`

- `titulo`: identificador único del menú.
- `lst_items`: lista de tuplas `(texto_visible, funcion)`.
- `padre`: título del menú padre o `None` para la raíz.
- `ipadre`: texto o posición del elemento donde se conecta el submenú.

#### `mystyca(titulo, head_datapush=None, pad_x=15)`

- `titulo`: identificador del menú raíz.
- `head_datapush`: contenido de la cabecera.
- `pad_x`: espacio entre el contenido y el borde derecho.

## Estructura del proyecto

| Ruta | Responsabilidad |
|---|---|
| `main.py` | Archivo del menú, módulo de acciones y configuración del gestor. |
| `XindeX/preparador_menu.py` | `Preparador_Menu`: lectura línea a línea y definiciones para `addX()`. |
| `XindeX/many_menus.py` | `Many_Menus`: registro, acciones, relaciones y navegación entre secciones. |
| `XindeX/menu_dvd.py` | `MenuDvd`: datos y operaciones de un nivel de menú. |
| `XindeX/gestor_procesos.py` | Registro y operaciones de procesos, sin interacción de terminal. |
| `XindeX/vista_terminal.py` | Presentación del índice, ruta, ayudas, filtros, búsquedas, estilos y colores. |
| `XindeX/interprete_comandos.py` | Separación del texto de entrada sin leer terminal, validar índices ni ejecutar acciones. |
| `XindeX/ejecutor_acciones.py` | Ejecución directa de funciones y tratamiento de errores y cancelación. |
| `XindeX/classXindeX.py` | `XindeX` y `Over_Main`; conserva el import de `MenuDvd`. |
| `XindeX/Franky.py` | Tableros, rangos, marcos y presentación. |
| `XindeX/dato_seguro/` | Entrada de datos y validación. |
| `XindeX/dato_seguro/terminal_utils.py` | Limpieza compartida de pantalla, tamaño de terminal y utilidades visuales. |
| `funciones_menu.py` | Funciones de ejemplo asociadas a las opciones. |
| `menu.txt` | Ejemplo sin encabezado explícito. |
| `menu_interactivo.txt` | Ejemplo con secciones enlazadas. |
| `tests/test_menus.py` | Pruebas de preparación, relaciones, acciones y navegación. |
| `tests/test_acronimos.py` | Encabezados AS, acrónimos vacíos o repetidos y rutas de navegación. |
| `tests/test_menu_dvd.py` | Compatibilidad del modelo, imports y serialización. |
| `tests/test_procesos.py` | Arranque y parada de procesos reales de pocos segundos. |
| `tests/test_vista_terminal.py` | Compatibilidad visual con salidas de referencia anteriores a la extracción. |
| `tests/test_interprete_comandos.py` | Compatibilidad de comandos, reintentos, avisos y consultas al motor. |
| `tests/test_ejecutor_acciones.py` | Ejecución, continuidad, excepciones y límites de delegación. |
| `tests/test_terminal_utils.py` | Limpieza en Windows y Unix simulados, salida redirigida y delegación. |
| `ejemplos/procesos_breves.py` | Demostración manual de procesos de cinco y ocho segundos. |

## Componentes principales

- `Preparador_Menu`: interpreta el documento sin importar acciones ni crear objetos del motor.
- `Many_Menus`: contiene objetos `Over_Main`, identifica el principal y administra sus relaciones.
- `MenuDvd`: representa un menú y asocia títulos con funciones.
- `XindeX`: organiza la genealogía y genera los índices.
- `Over_Main`: añade navegación, filtros, procesos y controles avanzados.
- `VistaTerminal`: compone y muestra los datos preparados por el motor, sin interpretar comandos ni ejecutar acciones.
- `InterpreteComandos`: reconoce el texto con las reglas que recibe; el motor conserva la validación de índices y las decisiones de ejecución.
- `EjecutorAcciones`: llama a la función seleccionada y conserva el tratamiento de errores y Ctrl+C; no decide navegación ni lanza procesos.
- `F_r_a_n_k_y`: dibuja la cabecera, el cuerpo, el pie y los marcos.
- `dato_seguro`: separa la entrada por consola, la validación de datos y las
  utilidades visuales. Expone `Sdata` desde `XindeX.dato_seguro`.

## Solución de problemas

### `No se encontro el archivo ...`

Comprueba `ARCHIVO_MENU` en `main.py`. La ruta se resuelve desde la carpeta
del lanzador, no desde el directorio desde el que se ejecuta Python.

### `No module named colorama` o `No module named pyfiglet`

Activa el entorno virtual e instala las dependencias:

```powershell
python -m pip install -r requirements.txt
```

### La función queda como `None`

Comprueba si `FUNCIONES_MENU` está configurado. Sin módulo de acciones, todas las
funciones del TXT quedan deliberadamente como `None`.

### `No existe la funcion ...`

Comprueba que:

- El nombre del TXT coincide exactamente con el nombre Python.
- La función está definida en el módulo importado como `FUNCIONES_MENU`.
- Se ha escrito sin paréntesis.
- El atributo es una función ejecutable.

### Una sección no se abre

Comprueba que la referencia y el encabezado coincidan:

```text
Rios >>> [Rios España]

[Rios España]
```

Una sección inexistente genera un aviso y deja la acción como `None`.

### El menú muestra caracteres incorrectos

Ejecuta Python en UTF-8:

```powershell
$env:PYTHONUTF8 = "1"
python main.py
```

## Desarrollo

- Las funciones usadas con multiprocessing deben declararse en el nivel superior de un módulo.
- Las referencias a secciones se abren en el proceso actual; sus abridores internos no son funciones de trabajo para multiprocessing.
- El arranque permanece dentro del bloque de protección de `main.py`; `ejecutar_menu()` realiza `multiprocessing.freeze_support()` antes de abrir el menú.
- El documento y los ciclos se comprueban antes del primer `addX()`.
- Los identificadores internos de submenús se generan automáticamente.

Ejecutar las pruebas:

```powershell
python -m unittest discover -s tests -v
```

La referencia de comportamiento y la corrección del regreso desde `**`
se describen en [Validación de las fases 1 y 2](docs/fases_1_2.md).
La extracción compatible del modelo se describe en [Fase 3](docs/fase_3.md).
La gestión de procesos y su demostración se describen en [Fase 4](docs/fase_4.md).
La separación de la presentación y sus comprobaciones se describen en [Fase 5](docs/fase_5.md).
La interpretación de comandos y sus referencias se describen en [Fase 6](docs/fase_6.md).
La ejecución directa y sus límites se describen en [Fase 7](docs/fase_7.md).

## Estado y licencia

El proyecto está en desarrollo y su interfaz actual es de terminal.

El repositorio no incluye actualmente un archivo de licencia. Antes de
redistribuirlo o reutilizarlo fuera del proyecto, añade una licencia que defina
las condiciones de uso.
