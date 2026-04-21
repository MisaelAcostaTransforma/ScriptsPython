def mapear_tipo_sql_a_csharp(tipo_sql, es_nulo):
    # Diccionario de mapeo básico
    mapeo = {
        "INT": "int",
        "INT4": "int",
        "INT8": "long",
        "VARCHAR": "string",
        "TEXT": "string",
        "BOOL": "bool",
        "BOOLEAN": "bool",
        "TIMESTAMP": "DateTime",
        "DATE": "DateTime",
        "NUMERIC": "decimal",
        "FLOAT8": "double"
    }
    
    # Obtener el tipo base (en mayúsculas)
    tipo_base = mapeo.get(tipo_sql.upper(), "object")
    
    # Si es nulo y no es un string (que ya es nulo por defecto en versiones antiguas 
    # o requiere otro manejo en C# moderno), añadimos el '?'
    if es_nulo and tipo_base not in ["string", "object"]:
        return f"{tipo_base}?"
    
    return tipo_base