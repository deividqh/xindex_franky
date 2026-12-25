# ■■■■■■■■■■■■■■
# Clase que pide datos seguros al usuario por teclado y los devuelve en un diccionario.
# La uso en este proyecto para pedir datos de entrada al usuario y que sean validados antes de ser usados en las funciones.
# Es Opcional. Si no se necesita pedir datos, no hace falta usarla.
# ■■■■■■■■■■■■■■
from XindeX.dato_seguro import Sdata

# ■■■■■■■■■■■■■■
# Este modulo tiene que estar definido en main.py para que el menu interactivo pueda ejecutar las funciones definidas en este modulo.
# Es Opcional. Le puedes poner el nombre que quieras al archivo.
# ■■■■■■■■■■■■■■

def pitagoras():
    print("✅ Funcion ► ejecutada Pitagoras.")

def tales():
    print("✅ Funcion ► ejecutada Tales.")

def oceanos():
    print(" ✅ Rios de España.")

def montañas():
    print("✅ Funcion ► ejecutada Sistemas Montañosos.")

def alta_edad():
    print("✅ Funcion ► ejecutada Alta Edad Media.")

def baja_edad():
    print("✅ Funcion ► ejecutada Baja Edad Media.")

def funcion_historia():
    print("✅ Funcion ► ejecutada Historia.")

def alta():
    alta_edad()

def baja():
    baja_edad()

def mundial():
    # ■ EL ENVOLTORIO PIDE LOS DATOS Y LLAMA A LA FUNCION QUE LOS USA.
    dict_result = Sdata.get_data(key_dict='guerra', tipo='BETWEEN' , msg_entrada=['(P)rimera', '(S)egunda'] , valores_between=['P', 'S'] , permite_nulo=False)
    if dict_result is None:
        print("\n❌ No se ha seleccionado ninguna opción.")
        return
    what = ''
    if dict_result.get('guerra') == 'P':
        what = 'Primera'
    elif dict_result.get('guerra') == 'S':
        what = 'Segunda'
    print(f"\n✅ Funcion ► ejecutada {what} Guerra Mundial.")

def _mundial(numero):
    # ■ ESTA FUNCION INTERNA EJECUTA LA ACCION CON LOS PARAMETROS RECIBIDOS.
    print(f"\n✅ Funcion ► ejecutada  {numero}ª Guerra Mundial.")

def civil():
    print("\n✅ Funcion ► ejecutada Guerra Civil Española.")

def rios():
    oceanos()

def sistemas():
    montañas()

def fisica():
    print("✅ Funcion ► ejecutada Fisica.")

def arquimedes():
    print("✅ Funcion ► ejecutada Teorema de Arquimedes.")

def no_exist():
    print("✅ Funcion ► no_exist")
