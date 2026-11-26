# XindeX Franky

> Motor de menús jerárquicos para terminal que conecta cada opción con una función de Python.

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![Interfaz](https://img.shields.io/badge/interfaz-terminal-2F3136)
![Plataforma](https://img.shields.io/badge/entorno_principal-Windows-0078D4?logo=windows)
![Estado](https://img.shields.io/badge/estado-en_desarrollo-F59E0B)

XindeX Franky permite construir índices interactivos de varios niveles, mostrarlos dentro de marcos configurables y ejecutar las funciones asociadas a sus opciones. Además del menú básico, `Over_Main` incorpora búsqueda, filtros, submenús, cambio de estilo y ejecución de tareas en procesos independientes o demonios.

## Características

- Menús y submenús de profundidad variable.
- Índices numéricos, alfabéticos o mixtos: `1`, `a`, `A`, `a1`, `A1`, etc.
- Asociación directa entre una opción y cualquier función invocable de Python.
- Dos modos de selección: solo elementos finales o todos los elementos.
- Marcos, cabeceras, pies, colores y estilos de terminal mediante **Franky**.
- Búsqueda de texto, filtrado por prefijo y visualización por rango de filas.
- Ejecución normal, en segundo plano o como proceso demonio.
- Registro, listado y detención de los procesos iniciados desde el menú.
- Captura y validación de datos de teclado con **Sdata**.

## Requisitos

- Python **3.12 o posterior**. El código utiliza la sintaxis moderna de *f-strings* admitida desde Python 3.12.
- `colorama`, para los colores de terminal.
- `pyfiglet`, utilizado por las ayudas y componentes visuales.
- Windows es el entorno principal de los ejemplos actuales. El núcleo usa Python estándar, pero `over_main.py` y `funciones_over_main.py` contienen comandos específicos de Windows como `cls`, `tasklist` y `findstr`.

> [!NOTE]
> `requirements.txt` existe, pero actualmente está vacío. Por eso las dependencias se instalan de forma explícita en los pasos siguientes.

## Instalación

Desde PowerShell:

```powershell
git clone https://github.com/deividqh/xindex_franky.git
cd xindex_franky

py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install colorama pyfiglet
```

Si PowerShell impide activar el entorno virtual:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Ejecución rápida

El ejemplo principal incluye menús anidados, estilos, filtros y demostraciones de procesos:

```powershell
python over_main.py
```

El ejemplo interactivo presenta un menú principal cuyos elementos abren menús de ejercicios:

```powershell
python over_main_interactivo.py
```

La aplicación dibuja el índice en la terminal y espera una opción como `a.1`, `b.1.2` o `c.2`. El formato exacto depende de `tipo_index` y de los menús definidos.

Si la consola no puede imprimir caracteres como `■`, activa UTF-8 para la sesión:

```powershell
$env:PYTHONUTF8 = "1"
python over_main.py
```

## Controles interactivos

Además de seleccionar un índice visible, `Over_Main` reconoce estos comandos:

| Entrada | Acción |
|---|---|
| `<<<` | Sale del menú actual. |
| `<` | Limpia y vuelve a dibujar el menú. |
| `?` | Muestra el índice con sus definiciones y funciones asociadas. |
| `??` | Muestra la ayuda de controles de XindeX. |
| `help` | Muestra la ayuda de la API y sus parámetros. |
| `#` | Alterna entre modo directorio y ejecución de todos los elementos. |
| `@` | Solicita un estilo: `franky`, `default`, `unicode`, `doble`, `vacio`, `moderno` o `elegante`. |
| `$` | Solicita un nuevo color para el marco. |
| `**b` | Abre como submenú el elemento padre indicado. |
| `=b1` | Muestra las líneas cuyo índice comienza por el prefijo indicado. |
| `3-8` | Muestra únicamente ese rango de filas. |
| `"procesos"` | Busca el texto en el índice actual. |
| `=>c2` | Ejecuta la función en un proceso independiente. |
| `[c2]` | Ejecuta la función como proceso demonio, ligado al programa principal. |
| `list` / `listar` | Lista los procesos lanzados por la instancia actual. |
| `stop 1234` / `kill 1234` | Detiene el proceso que tenga ese PID. |

Los índices de la tabla son ejemplos: debes usar una opción existente en el menú mostrado.

## Crear un menú propio

Este ejemplo crea un menú principal y un submenú. Las funciones se pasan sin paréntesis porque XindeX necesita recibir el objeto invocable, no su resultado.

```python
import multiprocessing

from XindeX.classXindeX import Over_Main


def saludar():
    # ■ FUNCION ASOCIADA A UNA OPCION FINAL
    print("Hola desde XindeX")


def mostrar_estado():
    # ■ OTRA ACCION DISPONIBLE EN EL MENU
    print("La aplicación está funcionando")


def main():
    # ■ CREA EL GESTOR DEL INDICE
    menu = Over_Main(tipo_index="a", b_mode_all=False, b_loop=True)

    # ■ CREA EL MENU PRINCIPAL
    menu.addX(
        titulo="principal",
        padre=None,
        ipadre=None,
        lst_items=[
            ("Acciones", None),
            ("Estado", mostrar_estado),
        ],
    )

    # ■ CUELGA UN SUBMENU DEL ITEM ACCIONES
    menu.addX(
        titulo="acciones",
        padre="principal",
        ipadre="Acciones",
        lst_items=[
            ("Saludar", saludar),
        ],
    )

    # ■ DIBUJA EL MENU Y GESTIONA LA ENTRADA
    menu.mystyca(
        titulo="principal",
        head_datapush="Mi aplicación",
        pad_x=5,
    )


if __name__ == "__main__":
    # ■ NECESARIO PARA MULTIPROCESSING EN WINDOWS
    multiprocessing.freeze_support()
    main()
```

Guárdalo como `mi_menu.py` en la raíz y ejecútalo:

```powershell
python mi_menu.py
```

Con `b_mode_all=False`, los elementos padre actúan como directorios y no se ejecutan directamente. Usa `**a` para entrar en el submenú del primer elemento o selecciona el índice completo que aparezca en pantalla.

## API esencial

### `Over_Main(tipo_index="a", b_mode_all=False, b_loop=True)`

| Parámetro | Descripción |
|---|---|
| `tipo_index` | Formato: `"1"`, `"a"`, `"A"`, `"a1"`, `"1a"`, `"A1"` o `"1A"`. |
| `b_mode_all` | `False` trata los elementos padre como directorios; `True` permite ejecutar también los padres que tengan función. |
| `b_loop` | `True` mantiene el menú activo hasta recibir `<<<`; `False` devuelve tras una selección válida. |

### `addX(titulo, lst_items, padre, ipadre)`

Registra un menú y su relación jerárquica:

- `titulo`: identificador único del menú.
- `lst_items`: lista de tuplas `(texto_visible, funcion)`; la función puede ser `None`.
- `padre`: título del menú padre, o `None` para el menú raíz.
- `ipadre`: texto o posición del elemento del padre donde se inserta el submenú.

### `mystyca(titulo, head_datapush=None, pad_x=15)`

Construye la genealogía, dibuja el menú y toma el control de la interacción:

- `titulo`: identificador del menú raíz.
- `head_datapush`: contenido opcional de la cabecera.
- `pad_x`: espacio entre el contenido más largo y el borde derecho.

## Estructura del proyecto

```text
XindeXFranky/
├── XindeX/
│   ├── __init__.py          # Define XindeX como paquete Python
│   ├── classXindeX.py       # MenuDvd, XindeX y Over_Main
│   ├── Franky.py            # Tableros, rangos, marcos y renderizado
│   ├── Sdata.py             # Entrada tipada y validación de datos
│   └── menuDvd.py           # Utilidades de menú simple
├── funciones_over_main.py   # Acciones usadas por el ejemplo principal
├── over_main.py             # Demostración completa de Over_Main
├── over_main_interactivo.py # Demostración de módulos y ejercicios
├── requirements.txt         # Actualmente sin dependencias declaradas
└── README.md
```

## Componentes internos

- **MenuDvd** representa un menú y relaciona sus textos con funciones.
- **XindeX** organiza la genealogía, genera índices, valida selecciones y ejecuta acciones.
- **Over_Main** añade filtros, búsquedas, submenús y procesos con `multiprocessing`.
- **F_r_a_n_k_y** construye el tablero visual y los marcos de cabecera, cuerpo y pie.
- **Sdata** valida entradas como enteros, flotantes, booleanos, listas, fechas, horas, DNI, correo, IP o valores acotados.

## Consideraciones al desarrollar

- Define las funciones destinadas a `multiprocessing` en el nivel superior del módulo.
- Protege el punto de entrada con `if __name__ == "__main__"` y usa `multiprocessing.freeze_support()` en Windows.
- Cada `titulo` debe ser único.
- Cada elemento de `lst_items` debe ser una tupla `(str, callable | None)`.
- Registra el menú padre antes de sus hijos.
- El repositorio no incluye todavía una suite automatizada de pruebas.

## Estado del proyecto

El proyecto está en desarrollo. La interfaz funcional actual es de terminal; este repositorio no contiene una implementación de Streamlit ni los archivos `ejecuta_st.py` y `ejecutado_st.py` descritos en el README anterior.

## Licencia

El repositorio no incluye actualmente un archivo de licencia. Antes de redistribuirlo o reutilizarlo fuera del proyecto, añade una licencia que defina las condiciones de uso.
