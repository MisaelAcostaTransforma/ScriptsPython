import sqlglot
from sqlglot import exp
import json

def extraer_metadatos_detallados(sql_query):
    try:
        parsed = sqlglot.parse_one(sql_query)
        columnas_info = []
        
        # Mapeo de Llaves Primarias (Constraints de tabla)
        pk_cols = []
        for constraint in parsed.find_all(exp.PrimaryKey):
            for col in constraint.find_all(exp.Column):
                pk_cols.append(col.name.lower())

        # Procesar definiciones de columnas
        for column_def in parsed.find_all(exp.ColumnDef):
            name = column_def.this.name
            data_type = column_def.kind.this.name 
            
            # Extraer longitud (ej. 50 en VARCHAR(50))
            longitud = None
            if column_def.kind.expressions:
                for expr in column_def.kind.expressions:
                    if isinstance(expr, exp.Literal) and expr.is_number:
                        longitud = int(expr.this)
                        break

            # Verificar restricciones
            is_nullable = True
            inline_pk = False
            
            for constraint in column_def.constraints:
                if isinstance(constraint.kind, exp.NotNullColumnConstraint):
                    is_nullable = False
                if isinstance(constraint.kind, exp.PrimaryKeyColumnConstraint):
                    inline_pk = True
                
            is_pk = inline_pk or name.lower() in pk_cols
            
            columnas_info.append({
                "columna": name,
                "tipo": data_type,
                "longitud": longitud,
                "es_nulo": is_nullable,
                "llave_primaria": is_pk
            })
            
        return columnas_info
    except Exception as e:
        return f"Error al procesar el SQL: {e}"