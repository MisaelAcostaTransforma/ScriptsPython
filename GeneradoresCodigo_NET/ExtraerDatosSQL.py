from ExtraerMetadatosDetallados import extraer_metadatos_detallados
import json

def ExtraerDatosSQL():
    print("--- Extractor de Metadatos SQL ---")
    print("Pega tu sentencia CREATE TABLE abajo.")
    print("Para terminar y procesar, presiona ENTER dos veces.")
    print("-" * 34)

    # Captura de múltiples líneas por terminal
    lineas = []
    while True:
        linea = input()
        if linea == "":
            break
        lineas.append(linea)
    
    sql_input = "\n".join(lineas)

    if sql_input.strip():
        resultado = extraer_metadatos_detallados(sql_input)
        print("\nResultado de la extracción:")
        print(json.dumps(resultado, indent=4))
    else:
        print("No se ingresó ninguna instrucción.")

    return resultado