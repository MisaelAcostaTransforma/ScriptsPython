import sqlglot
from sqlglot import exp
import json
import re

def extraer_metadatos_detallados(sql_query):
    try:
        parsed = sqlglot.parse_one(sql_query)
        
        # Extraer nombre de la tabla y esquema
        nombre_tabla = None
        esquema = None
        
        # Buscar en CREATE TABLE
        create_table = parsed.find(exp.Create)
        if create_table and create_table.this:
            if hasattr(create_table.this, 'name'):
                nombre_tabla = create_table.this.name
            if hasattr(create_table.this, 'db') and create_table.this.db:
                esquema = create_table.this.db
        
        # Si no se encontró, buscar en otras partes
        if not nombre_tabla:
            for table in parsed.find_all(exp.Table):
                nombre_tabla = table.name
                if table.db:
                    esquema = table.db
                break
        
        columnas_info = []
        
        # Mapeo de Llaves Primarias (Constraints de tabla)
        pk_cols = []
        for constraint in parsed.find_all(exp.PrimaryKey):
            for col in constraint.find_all(exp.Column):
                pk_cols.append(col.name.lower())
        
        # Extraer foreign keys
        foreign_keys = []
        for constraint in parsed.find_all(exp.ForeignKey):
            fk_info = {
                "columnas": [],
                "tabla_referencia": None,
                "columnas_referencia": []
            }
            
            # Obtener columnas de la foreign key
            for col in constraint.find_all(exp.Column):
                if not fk_info["tabla_referencia"]:
                    fk_info["columnas"].append(col.name.lower())
                else:
                    fk_info["columnas_referencia"].append(col.name.lower())
            
            # Obtener tabla de referencia
            if hasattr(constraint, 'this') and hasattr(constraint.this, 'this'):
                fk_info["tabla_referencia"] = constraint.this.this.name
            
            foreign_keys.append(fk_info)
        
        # Procesar definiciones de columnas
        for column_def in parsed.find_all(exp.ColumnDef):
            name = column_def.this.name
            data_type = column_def.kind.this.name if column_def.kind else "UNKNOWN"
            
            # Extraer longitud (ej. 50 en VARCHAR(50))
            longitud = None
            precision = None
            escala = None
            
            if column_def.kind and column_def.kind.expressions:
                for expr in column_def.kind.expressions:
                    if isinstance(expr, exp.Literal) and expr.is_number:
                        if longitud is None:
                            longitud = int(expr.this)
                        else:
                            if precision is None:
                                precision = int(expr.this)
                            else:
                                escala = int(expr.this)
            
            # Verificar restricciones
            is_nullable = True
            inline_pk = False
            is_unique = False
            
            for constraint in column_def.constraints:
                if isinstance(constraint.kind, exp.NotNullColumnConstraint):
                    is_nullable = False
                if isinstance(constraint.kind, exp.PrimaryKeyColumnConstraint):
                    inline_pk = True
                if isinstance(constraint.kind, exp.UniqueColumnConstraint):
                    is_unique = True
                
            is_pk = inline_pk or name.lower() in pk_cols
            
            # Determinar si es autoincrementable
            is_autoincrement = False
            if column_def.kind and hasattr(column_def.kind, 'is_auto_increment'):
                is_autoincrement = True
            
            columnas_info.append({
                "columna": name,
                "tipo": data_type.upper(),
                "longitud": longitud,
                "precision": precision,
                "escala": escala,
                "es_nulo": is_nullable,
                "llave_primaria": is_pk,
                "es_unico": is_unique,
                "es_autoincrementable": is_autoincrement
            })
        
        return {
            "tabla": nombre_tabla or "unknown_table",
            "esquema": esquema or "public",
            "columnas": columnas_info,
            "llaves_foraneas": foreign_keys
        }
    except Exception as e:
        return {"error": f"Error al procesar el SQL: {e}"}