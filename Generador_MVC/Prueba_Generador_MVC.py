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
nombreTabla = extractor._extraer_nombre_tabla();

print("== Clase entidad == ")
par_izq = "{"
par_der = "}"

print(f"public class {nombreTabla}")
print("{")
for campo in campos:
    print(f"\tpublic {campo['tipo']} {campo['nombre']} {par_izq} get; set; {par_der}")

print("}")