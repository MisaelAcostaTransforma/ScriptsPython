# modulo_extractor.py
import re
import json
import pandas as pd

class ExtractorTablas:
    """
    Clase para extraer campos de sentencias CREATE TABLE
    """
    
    # Mapeo de tipos de datos
    TIPO_MAPPING = {
        'int4': 'int', 'int8': 'int', 'int': 'int', 'integer': 'int',
        'varchar': 'string', 'char': 'string', 'text': 'string',
        'bool': 'bool', 'boolean': 'bool',
        'timestamp': 'DateTime', 'timestamptz': 'DateTime',
        'date': 'DateTime',
        'numeric': 'decimal', 'decimal': 'decimal',
        'float4': 'float', 'float8': 'float',
        'json': 'json', 'jsonb': 'json'
    }
    
    def __init__(self, sql_texto=None):
        """
        Inicializa el extractor con un SQL opcional
        
        Args:
            sql_texto (str): Sentencia CREATE TABLE
        """
        self.sql = sql_texto
        self.campos = []
        self.nombre_tabla = None
    
    def set_sql(self, sql_texto):
        """Establece la sentencia SQL a procesar"""
        self.sql = sql_texto
        self.campos = []
        return self
    
    def extraer(self):
        """
        Extrae los campos de la sentencia SQL
        
        Returns:
            list: Lista de diccionarios con los campos
        """
        if not self.sql:
            raise ValueError("No se ha establecido una sentencia SQL")
        
        # Extraer nombre de tabla
        self._extraer_nombre_tabla()
        
        # Extraer definición de columnas
        start = self.sql.find('(')
        end = self.sql.rfind(')')
        
        if start == -1 or end == -1:
            raise ValueError("No se encontró la definición de columnas en el SQL")
        
        column_definitions = self.sql[start+1:end]
        lines = [line.strip() for line in column_definitions.split('\n') if line.strip()]
        
        self.campos = []
        
        for line in lines:
            # Saltar líneas que son constraints
            if self._es_constraint(line):
                continue
            
            # Verificar si es una definición de columna
            campo = self._parse_linea(line)
            if campo:
                self.campos.append(campo)
        
        return self.campos
    
    def _extraer_nombre_tabla(self):
        """Extrae el nombre de la tabla de la sentencia CREATE TABLE"""
        # Buscar CREATE TABLE [esquema.]nombre_tabla
        pattern = r'CREATE\s+TABLE\s+(\w+\.)?(\w+)'
        match = re.search(pattern, self.sql, re.IGNORECASE)
        if match:
            self.nombre_tabla = match.group(2)
        else:
            self.nombre_tabla = None

        return self.nombre_tabla
    
    def _es_constraint(self, linea):
        """Determina si una línea es un constraint (PK, FK, etc.)"""
        return (linea.upper().startswith('CONSTRAINT') or 
                linea.upper().startswith('PRIMARY KEY') or
                linea.upper().startswith('FOREIGN KEY') or
                linea.upper().startswith('UNIQUE') or
                linea.upper().startswith('CHECK'))
    
    def _parse_linea(self, linea):
        """Parsea una línea de definición de columna"""
        parts = linea.split()
        if len(parts) < 2:
            return None
        
        nombre = parts[0].strip()
        tipo_sql = parts[1].strip().lower()
        
        # Manejar tipos con parámetros (ej: varchar(50))
        if '(' in tipo_sql:
            tipo_sql = tipo_sql.split('(')[0]
        
        # Determinar si es nulo
        es_nulo = True
        if 'NOT NULL' in linea.upper():
            es_nulo = False
        if 'DEFAULT NULL' in linea.upper():
            es_nulo = True
        
        # Mapear el tipo
        tipo = self.TIPO_MAPPING.get(tipo_sql, tipo_sql)
        
        return {
            'nombre': nombre,
            'tipo': tipo,
            'esnulo': es_nulo,
            'tipo_original': tipo_sql  # Guardar tipo original para referencia
        }
    
    def exportar_json(self, indent=2):
        """Exporta los campos a JSON"""
        return json.dumps(self.campos, indent=indent)
    
    def exportar_dataframe(self):
        """Exporta los campos a DataFrame de pandas"""
        return pd.DataFrame(self.campos)
    
    def exportar_csv(self):
        """Exporta los campos a CSV"""
        df = self.exportar_dataframe()
        return df.to_csv(index=False)
    
    def exportar_markdown(self):
        """Exporta los campos a formato Markdown"""
        df = self.exportar_dataframe()
        return df.to_markdown(index=False)
    
    def get_nombres_campos(self):
        """Retorna solo los nombres de los campos"""
        return [campo['nombre'] for campo in self.campos]
    
    def get_campos_requeridos(self):
        """Retorna los campos que NO son nulos"""
        return [campo for campo in self.campos if not campo['esnulo']]
    
    def get_campos_opcionales(self):
        """Retorna los campos que son nulos"""
        return [campo for campo in self.campos if campo['esnulo']]

# Funciones de utilidad para uso rápido
def extraer_tabla(sql_texto):
    """Función simple para extraer campos de una tabla"""
    extractor = ExtractorTablas(sql_texto)
    return extractor.extraer()

def extraer_tabla_desde_archivo(ruta_archivo):
    """Extrae campos desde un archivo SQL"""
    with open(ruta_archivo, 'r', encoding='utf-8') as file:
        sql = file.read()
    return extraer_tabla(sql)