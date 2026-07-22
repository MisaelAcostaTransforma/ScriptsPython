import re
import pandas as pd

def extraer_campos_tabla(create_table_sql):
    """
    Extrae los campos, tipos y si son nulos de una sentencia CREATE TABLE.
    
    Args:
        create_table_sql (str): Sentencia CREATE TABLE
        
    Returns:
        list: Lista de diccionarios con los campos extraídos
    """
    # Mapeo de tipos de datos
    tipo_mapping = {
        'int4': 'int',
        'int8': 'int',
        'int': 'int',
        'integer': 'int',
        'varchar': 'string',
        'char': 'string',
        'text': 'string',
        'bool': 'bool',
        'boolean': 'bool',
        'timestamp': 'DateTime',
        'timestamptz': 'DateTime',
        'date': 'DateTime',
        'numeric': 'decimal',
        'decimal': 'decimal',
        'float4': 'float',
        'float8': 'float',
        'json': 'json',
        'jsonb': 'json'
    }
    
    # Limpiar el SQL y extraer la parte de definición de columnas
    # Buscar el contenido entre paréntesis de CREATE TABLE
    start = create_table_sql.find('(')
    end = create_table_sql.rfind(')')
    
    if start == -1 or end == -1:
        raise ValueError("No se encontró la definición de columnas en el SQL")
    
    # Extraer el contenido entre paréntesis
    column_definitions = create_table_sql[start+1:end]
    
    # Dividir por líneas y limpiar
    lines = [line.strip() for line in column_definitions.split('\n') if line.strip()]
    
    campos = []
    
    for line in lines:
        # Saltar líneas que son constraints (PRIMARY KEY, FOREIGN KEY, CONSTRAINT, etc.)
        if (line.upper().startswith('CONSTRAINT') or 
            line.upper().startswith('PRIMARY KEY') or
            line.upper().startswith('FOREIGN KEY') or
            line.upper().startswith('UNIQUE') or
            line.upper().startswith('CHECK')):
            continue
        
        # Verificar si la línea es una definición de columna
        # Formato: nombre_columna tipo [restricciones]
        parts = line.split()
        if len(parts) < 2:
            continue
        
        nombre = parts[0].strip()
        tipo_sql = parts[1].strip().lower()
        
        # Manejar tipos con parámetros (ej: varchar(50))
        if '(' in tipo_sql:
            tipo_sql = tipo_sql.split('(')[0]
        
        # Determinar si es nulo
        es_nulo = True  # Por defecto asumimos que es nulo
        es_not_null = False
        
        # Buscar NOT NULL en la línea
        if 'NOT NULL' in line.upper():
            es_not_null = True
            es_nulo = False
        
        # Buscar DEFAULT NULL (explícitamente nulo)
        if 'DEFAULT NULL' in line.upper():
            es_nulo = True
            es_not_null = False
        
        # Mapear el tipo SQL a tipo Python/Pandas
        tipo = tipo_mapping.get(tipo_sql, tipo_sql)
        
        # Agregar el campo a la lista
        campos.append({
            'nombre': nombre,
            'tipo': tipo,
            'esnulo': es_nulo
        })
    
    return campos

def main():
    # Ejemplo de SQL de creación de tabla
    sql = """
    CREATE TABLE catalogos.epicas (
        idepica int4 NOT NULL,
        idproyecto int4 NOT NULL,
        descripcion varchar(50) NULL,
        idusuarioalta varchar(15) NULL,
        idusuariomodificacion varchar(15) NULL,
        falta timestamp(0) NOT NULL,
        fmodificacion timestamp(0) NOT NULL,
        activo bool DEFAULT true NULL,
        idestado int4 NULL,
        idcliente int4 NULL,
        CONSTRAINT epicas_pkey PRIMARY KEY (idepica)
    );
    """
    
    # Extraer los campos
    campos = extraer_campos_tabla(sql)
    
    # Mostrar resultados
    print("Campos extraídos:")
    print("-" * 50)
    for campo in campos:
        print(f"nombre: {campo['nombre']}, tipo: {campo['tipo']}, esnulo: {str(campo['esnulo']).lower()}")
    
    # Opcional: Crear un DataFrame para mejor visualización
    df = pd.DataFrame(campos)
    print("\n\nEn formato tabla:")
    print(df)
    
    return campos

if __name__ == "__main__":
    main()