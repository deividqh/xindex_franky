# XindeX Franky

Motor de menús jerárquicos para terminal. Los menús se escriben en archivos de
texto y cada opción puede ejecutar una función de Python o abrir otra sección.

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![Interfaz](https://img.shields.io/badge/interfaz-terminal-2F3136)
![Plataforma](https://img.shields.io/badge/entorno_principal-Windows-0078D4?logo=windows)
![Estado](https://img.shields.io/badge/estado-en_desarrollo-F59E0B)

## Qué permite hacer

- Crear menús de profundidad variable mediante indentación.
- Mantener varios archivos de menú y elegir cuál ejecutar desde `over_main.py`.
- Usar una raíz implícita llamada `Menu` o declarar una raíz `[Nombre]`.
- Abrir secciones independientes desde una opción del menú.
- Asociar opciones con funciones de un módulo Python opcional.
- Ejecutar funciones en elementos finales y en categorías con hijos.
- Usar índices numéricos, alfabéticos o mixtos.
- Buscar, filtrar y mostrar rangos del índice.
- Cambiar estilos, colores y marcos de la terminal.
- Ejecutar acciones directamente, en segundo plano o como procesos demonio.

El proyecto utiliza un único punto de entrada: `over_main.py`.

## Requisitos

- Python 3.12 o posterior.
- `colorama==0.4.6`.
- `pyfiglet==1.0.4`.

Windows es el entorno principal. El núcleo está escrito en Python, pero algunas
funciones avanzadas de procesos y limpieza de terminal utilizan comandos del
sistema operativo.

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
python over_main.py
```

La aplicación dibuja el menú seleccionado y espera una opción como `a`, `a.1`
o `b.2.1`.

Si la consola no puede imprimir caracteres como `■`, activa UTF-8 antes de
ejecutar:

```powershell
$env:PYTHONUTF8 = "1"
python over_main.py
```

También puede utilizarse:

```powershell
python -X utf8 over_main.py
```

## Elegir el archivo de menú

La ruta se declara explícitamente en `over_main.py`:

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

El módulo es opcional y puede tener cualquier nombre. Debe importarse en
`over_main.py` con el alias `ACCIONES`:

```python
import funciones_over_main as ACCIONES
```

También sería válido:

```python
import acciones_historia as ACCIONES
```

El preparador no depende del nombre del archivo; recibe el módulo importado.

### Ejecutar sin módulo de acciones

Elimina o comenta el import y declara:

```python
ACCIONES = None
```

En ese modo:

- Las funciones escritas después de `>>>` quedan como `None`.
- Las referencias `>>> [Seccion]` continúan funcionando.
- La aplicación muestra un aviso con las líneas que han quedado sin función.
- La sintaxis de los nombres de función sigue validándose.

### Validación cuando existe un módulo

Cuando `ACCIONES` contiene un módulo:

- Una función existente y ejecutable se asocia a la opción.
- Una función inexistente detiene el arranque e indica archivo y línea.
- Un atributo existente que no sea ejecutable también detiene el arranque.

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

Las funciones se buscan dentro del módulo importado como `ACCIONES`.

Una línea sin `>>>` conserva la función `None`.

## Funciones con parámetros

Los argumentos no se escriben dentro del TXT. Esto no es válido:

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
abre otro `Over_Main` independiente:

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
- Al añadir posteriormente `[Humanidades]`, la navegación comienza a funcionar.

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

El preparador analiza todo el TXT antes de modificar XindeX.

| Situación | Resultado |
|---|---|
| Archivo inexistente | Error fatal con ruta absoluta. |
| Archivo vacío | Error fatal. |
| Indentación incorrecta | Aviso; se descarta la línea y su rama. |
| Salto directo de nivel | Aviso; se descarta la rama. |
| Título hermano repetido | Error con línea, primera aparición y títulos válidos. |
| Sección repetida | Error con línea y primera aparición. |
| Función con paréntesis o argumentos | Error de nombre de función. |
| Función inexistente con `ACCIONES` configurado | Error con archivo y línea. |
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

## Configuración de `Over_Main`

El punto de entrada crea el menú con:

```python
menu_principal = Over_Main(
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

Las secciones enlazadas se crean actualmente con índice `a`,
`b_mode_all=True` y `b_loop=True`.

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

```text
XindeXFranky/
├── XindeX/
│   ├── __init__.py          # Paquete Python
│   ├── classXindeX.py       # MenuDvd, XindeX y Over_Main
│   ├── Franky.py            # Tableros, rangos, marcos y renderizado
│   ├── prep_menu.py         # Lectura, validación y creación desde TXT
│   ├── dato_seguro/         # Entrada, validación y utilidades de terminal
│   │   ├── __init__.py      # Interfaz pública del paquete
│   │   ├── sdata.py         # Fachada Sdata y validación coordinada
│   │   ├── sdata_console.py # Petición de datos por consola
│   │   ├── sdata_validators.py # Conversores y validadores puros
│   │   └── terminal_utils.py   # big_text y utilidades visuales
│   └── menuDvd.py           # Utilidades antiguas de menú simple
├── funciones_over_main.py   # Módulo de acciones predeterminado
├── menu.txt                 # Ejemplo con raíz implícita Menu
├── menu_interactivo.txt     # Ejemplo con secciones enlazadas
├── over_main.py             # Único punto de entrada
├── requirements.txt         # Dependencias
└── README.md
```

## Componentes principales

- `PreparadorMenu`: interpreta, valida y construye menús normales o por
  secciones.
- `MenuDvd`: representa un menú y asocia títulos con funciones.
- `XindeX`: organiza la genealogía y genera los índices.
- `Over_Main`: añade navegación, filtros, procesos y controles avanzados.
- `F_r_a_n_k_y`: dibuja la cabecera, el cuerpo, el pie y los marcos.
- `dato_seguro`: separa la entrada por consola, la validación de datos y las
  utilidades visuales. Expone `Sdata` desde `XindeX.dato_seguro`.

## Solución de problemas

### `No se encontro el archivo ...`

Comprueba `ARCHIVO_MENU` en `over_main.py`. La ruta se resuelve desde la carpeta
del lanzador, no desde el directorio desde el que se ejecuta Python.

### `No module named colorama` o `No module named pyfiglet`

Activa el entorno virtual e instala las dependencias:

```powershell
python -m pip install -r requirements.txt
```

### La función queda como `None`

Comprueba si `ACCIONES` está configurado. Sin módulo de acciones, todas las
funciones del TXT quedan deliberadamente como `None`.

### `No existe la funcion ...`

Comprueba que:

- El nombre del TXT coincide exactamente con el nombre Python.
- La función está definida en el módulo importado como `ACCIONES`.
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
python over_main.py
```

## Desarrollo

- Las funciones usadas con `multiprocessing` deben declararse en el nivel
  superior de un módulo.
- En Windows debe conservarse `multiprocessing.freeze_support()` dentro del
  bloque `if __name__ == "__main__"`.
- El archivo completo se valida antes de llamar al primer `addX()`.
- Los identificadores internos de submenús se generan automáticamente.
- `menuDvd.py` es una utilidad antigua y no participa en el flujo actual de
  `over_main.py`.
- El proyecto no incluye todavía una suite automatizada de pruebas persistente.

## Estado y licencia

El proyecto está en desarrollo y su interfaz actual es de terminal.

El repositorio no incluye actualmente un archivo de licencia. Antes de
redistribuirlo o reutilizarlo fuera del proyecto, añade una licencia que defina
las condiciones de uso.
