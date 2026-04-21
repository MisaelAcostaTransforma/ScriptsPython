from mapear_tipo_sql_a_csharp import mapear_tipo_sql_a_csharp

def formatear_nombre_propiedad(nombre_columna):
    """Convierte nombre_columna a nombre de propiedad C#"""
    if nombre_columna.lower() == "id":
        return "Id"
    
    partes = nombre_columna.split('_')
    nombre_formateado = "".join(parte.capitalize() for parte in partes)
    
    return nombre_formateado

def generar_clase_csharp(nombre_tabla, metadatos):
    """Genera la clase de entidad C#"""
    # Si metadatos es un diccionario con la estructura nueva
    if isinstance(metadatos, dict) and "columnas" in metadatos:
        columnas = metadatos["columnas"]
        nombre_tabla = metadatos.get("tabla", nombre_tabla)
    else:
        # Compatibilidad con versión anterior
        columnas = metadatos if isinstance(metadatos, list) else []
    
    # Formatear nombre de la clase
    nombre_clase = "".join(part.capitalize() for part in nombre_tabla.split('_'))
    
    lineas = [
        "using System;",
        "using System.Collections.Generic;",
        "",
        "namespace TuProyecto.Models",
        "{",
        f"    public class {nombre_clase}",
        "    {"
    ]
    
    for col in columnas:
        nombre_prop = formatear_nombre_propiedad(col['columna'])
        tipo_cs = mapear_tipo_sql_a_csharp(col['tipo'], col['es_nulo'])
        
        # Agregar comentario si es llave primaria
        comentario = " // Primary Key" if col.get('llave_primaria', False) else ""
        
        lineas.append(f"        public {tipo_cs} {nombre_prop} {{ get; set; }}{comentario}")
    
    lineas.extend([
        "    }",
        "}"
    ])
    
    return "\n".join(lineas)