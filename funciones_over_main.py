from XindeX.dato_seguro import Sdata

# ■ OBJETO XINDEX ACTIVO. 
The_X_Men = None


def pitagoras():
    print("\n✅ Funcion ejecutada Pitagoras.")

def tales():
    print("\n✅ Funcion ejecutada Tales.")

def oceanos():
    print("\n✅ Rios de España.")

def montañas():
    print("\n✅ Funcion ejecutada Sistemas Montañosos.")

def alta_edad():
    print("\n✅ Funcion ejecutada Alta Edad Media.")

def baja_edad():
    print("\n✅ Funcion ejecutada Baja Edad Media.")

def funcion_historia():
    print("\n✅ Funcion ejecutada Historia.")

def exe_alta():
    alta_edad()

def exe_baja():
    baja_edad()

def exe_mundial():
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
    print(f"\n✅ Funcion ejecutada {what} Guerra Mundial.")

def _exe_mundial(numero):
    # ■ ESTA FUNCION INTERNA EJECUTA LA ACCION CON LOS PARAMETROS RECIBIDOS.
    print(f"\n✅ Funcion ejecutada  {numero}ª Guerra Mundial.")

def exe_civil():
    print("\n✅ Funcion ejecutada Guerra Civil Española.")

def exe_rios():
    oceanos()

def exe_sistemas():
    montañas()

def exe_pitagoras():
    pitagoras()

def exe_tales():
    tales()

def exe_fisica():
    print("\n✅ Funcion ejecutada Fisica.")

def exe_arquimedes():
    print("\n✅ Funcion ejecutada Teorema de Arquimedes.")

def no_exist():
    print("\n❌ Funcion ")
