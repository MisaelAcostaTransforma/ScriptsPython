import ExtraerDatosSQL
import generar_clase_csharp
import mapear_tipo_sql_a_csharp

# --- Ejemplo de integración con el proceso anterior ---
if __name__ == "__main__":
    # Datos que vendrían de tu función anterior
    datos_extraidos = ExtraerDatosSQL.ExtraerDatosSQL()
    
    nombre_de_la_tabla = "incidentlog_ciclo" # Podrías extraerlo del SQL original también
    print(datos_extraidos)
    codigo_csharp = generar_clase_csharp.generar_clase_csharp(nombre_de_la_tabla, datos_extraidos)
    print("--- Clase C# Generada ---")
    print(codigo_csharp)