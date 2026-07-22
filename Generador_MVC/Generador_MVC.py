from extractor_campos import ExtractorTablas, extraer_tabla, extraer_tabla_desde_archivo

# ============================================
# EJEMPLO 1: Uso con la clase
# ============================================
sql_ejemplo = """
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

# Crear instancia del extractor
extractor = ExtractorTablas(sql_ejemplo)

# Extraer campos
campos = extractor.extraer()

# Mostrar resultados
print("=== Campos extraídos ===")
for campo in campos:
    print(f"nombre: {campo['nombre']}, tipo: {campo['tipo']}, esnulo: {campo['esnulo']}")

# ============================================
# EJEMPLO 2: Uso con funciones auxiliares
# ============================================
# Uso simple
campos2 = extraer_tabla(sql_ejemplo)

# ============================================
# EJEMPLO 3: Exportar a diferentes formatos
# ============================================
# A JSON
json_data = extractor.exportar_json()
print("\n=== JSON ===")
print(json_data)

# A DataFrame
df = extractor.exportar_dataframe()
print("\n=== DataFrame ===")
print(df)

# ============================================
# EJEMPLO 4: Filtrar campos
# ============================================
# Obtener solo nombres
nombres = extractor.get_nombres_campos()
print(f"\nNombres de campos: {nombres}")

# Campos requeridos (NOT NULL)
requeridos = extractor.get_campos_requeridos()
print(f"\nCampos requeridos: {[c['nombre'] for c in requeridos]}")

# Campos opcionales (NULL)
opcionales = extractor.get_campos_opcionales()
print(f"Campos opcionales: {[c['nombre'] for c in opcionales]}")

# ============================================
# EJEMPLO 5: Procesar múltiples SQLs
# ============================================
sqls = [
    "CREATE TABLE usuarios (id int4 NOT NULL, nombre varchar(100))",
    "CREATE TABLE productos (id int4 NOT NULL, precio numeric(10,2))"
]

for idx, sql in enumerate(sqls):
    extractor.set_sql(sql)
    campos = extractor.extraer()
    print(f"\nTabla {idx+1}: {extractor.nombre_tabla}")
    print(f"Campos: {extractor.get_nombres_campos()}")

# ============================================
# EJEMPLO 6: Leer desde archivo
# ============================================
# Crear archivo SQL primero
with open('mi_tabla.sql', 'w', encoding='utf-8') as f:
    f.write(sql_ejemplo)

# Leer y procesar
campos_archivo = extraer_tabla_desde_archivo('mi_tabla.sql')
print(f"\nCampos desde archivo: {len(campos_archivo)} campos")