from ExtraerMetadatosDetallados import extraer_metadatos_detallados
from generar_clase_csharp import generar_clase_csharp
from generar_dbcontext import generar_configuracion_entity, generar_clase_dbcontext
import json

def capturar_sql():
    """Captura SQL multilínea desde la consola"""
    print("--- Extractor de Metadatos SQL ---")
    print("Pega tu sentencia CREATE TABLE abajo.")
    print("Para terminar y procesar, presiona ENTER dos veces.")
    print("-" * 34)
    
    lineas = []
    while True:
        linea = input()
        if linea == "":
            break
        lineas.append(linea)
    
    return "\n".join(lineas)

if __name__ == "__main__":
    sql_input = capturar_sql()
    
    if sql_input.strip():
        # Extraer metadatos detallados
        metadatos = extraer_metadatos_detallados(sql_input)
        
        if "error" in metadatos:
            print(f"Error: {metadatos['error']}")
        else:
            print("\n--- Metadatos Extraídos ---")
            print(json.dumps(metadatos, indent=2))
            
            # Generar clase C#
            nombre_tabla = metadatos["tabla"]
            codigo_csharp = generar_clase_csharp(nombre_tabla, metadatos)
            
            print("\n--- Clase C# Generada ---")
            print(codigo_csharp)
            
            # Generar configuración del Entity Framework
            print("\n--- Configuración Entity Framework ---")
            configuracion = generar_configuracion_entity(metadatos)
            print(configuracion)
            
            # Si tienes múltiples tablas, puedes generar el DbContext completo
            # dbcontext = generar_clase_dbcontext("ApplicationDbContext", [metadatos])
            # print("\n--- DbContext Completo ---")
            # print(dbcontext)
    else:
        print("No se ingresó ninguna instrucción.")