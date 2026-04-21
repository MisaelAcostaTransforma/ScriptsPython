from mapear_tipo_sql_a_csharp import mapear_tipo_sql_a_csharp

def generar_clase_csharp(nombre_tabla, metadatos):
    # Formatear nombre de la clase (Ej: incidentlog_ciclo -> IncidentlogCiclo)
    nombre_clase = "".join(part.capitalize() for part in nombre_tabla.split('_'))
    
    lineas = [f"public class {nombre_clase}", "{"]
    
    for col in metadatos:
        nombre_prop = col['columna'].capitalize()
        # Caso especial si el nombre es ID
        if nombre_prop.lower() == "id":
            nombre_prop = "Id"
            
        tipo_cs = mapear_tipo_sql_a_csharp(col['tipo'], col['es_nulo'])
        
        lineas.append(f"    public {tipo_cs} {nombre_prop} {{ get; set; }}")
    
    lineas.append("}")
    return "\n".join(lineas)