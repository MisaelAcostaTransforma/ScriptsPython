from mapear_tipo_sql_a_csharp import mapear_tipo_sql_a_csharp

def generar_configuracion_entity(metadatos):
    """Genera la configuración del Entity en Fluent API"""
    nombre_tabla = metadatos["tabla"]
    esquema = metadatos["esquema"]
    columnas = metadatos["columnas"]
    llaves_foraneas = metadatos.get("llaves_foraneas", [])
    
    # Formatear nombre de la clase
    nombre_clase = "".join(part.capitalize() for part in nombre_tabla.split('_'))
    
    lineas = [f'modelBuilder.Entity<{nombre_clase}>(entity =>', '{']
    
    # Configurar tabla y esquema
    lineas.append(f'\tentity.ToTable("{nombre_tabla}", "{esquema}");')
    lineas.append('')
    
    # Configurar llave primaria
    pk_columns = [col["columna"] for col in columnas if col["llave_primaria"]]
    if pk_columns:
        if len(pk_columns) == 1:
            lineas.append(f'\tentity.HasKey(x => x.{formatear_nombre_propiedad(pk_columns[0])});')
        else:
            pk_props = ", ".join([f"x.{formatear_nombre_propiedad(col)}" for col in pk_columns])
            lineas.append(f'\tentity.HasKey(x => new {{ {pk_props} }});')
        lineas.append('')
    
    # Configurar cada propiedad
    for col in columnas:
        nombre_prop = formatear_nombre_propiedad(col["columna"])
        nombre_columna = col["columna"]
        tipo_sql = col["tipo"]
        es_nulo = col["es_nulo"]
        es_pk = col["llave_primaria"]
        es_autoincrement = col.get("es_autoincrementable", False)
        longitud = col.get("longitud")
        precision = col.get("precision")
        escala = col.get("escala")
        
        lineas.append(f'\tentity.Property(x => x.{nombre_prop})')
        lineas.append(f'\t\t.HasColumnName("{nombre_columna}")')
        
        # Configurar tipo de columna
        tipo_columna = obtener_tipo_columna(tipo_sql, longitud, precision, escala)
        lineas.append(f'\t\t.HasColumnType("{tipo_columna}")')
        
        # Configurar longitud máxima para strings
        if tipo_sql in ["VARCHAR", "CHAR", "NVARCHAR", "NCHAR"] and longitud:
            lineas.append(f'\t\t.HasMaxLength({longitud})')
        
        # Configurar precisión para decimales
        if tipo_sql in ["NUMERIC", "DECIMAL"] and precision is not None:
            if escala is not None:
                lineas.append(f'\t\t.HasPrecision({precision}, {escala})')
            else:
                lineas.append(f'\t\t.HasPrecision({precision})')
        
        # Configurar si es requerido o no
        if not es_nulo:
            lineas.append(f'\t\t.IsRequired()')
        elif es_pk:
            lineas.append(f'\t\t.IsRequired()')
        
        # Configurar autoincrementable
        if es_autoincrement:
            lineas.append(f'\t\t.ValueGeneratedOnAdd()')
        
        lineas.append(';')
        lineas.append('')
    
    # Configurar relaciones (Foreign Keys)
    for fk in llaves_foraneas:
        if fk["columnas"] and fk["tabla_referencia"]:
            columna_fk = fk["columnas"][0]
            tabla_ref = fk["tabla_referencia"]
            nombre_prop_fk = formatear_nombre_propiedad(columna_fk)
            nombre_prop_navegacion = formatear_nombre_propiedad(tabla_ref)
            
            # Nombre de la propiedad de navegación
            if columna_fk.lower().startswith("id"):
                prop_navegacion = nombre_prop_fk.replace("Id", "")
            
            lineas.append(f'\tentity.HasOne(d => d.{prop_navegacion})')
            lineas.append(f'\t\t.WithMany(p => p.{nombre_clase}s)')
            lineas.append(f'\t\t.HasForeignKey(d => d.{nombre_prop_fk})')
            lineas.append(f'\t\t.HasConstraintName("fk_{nombre_tabla}_{tabla_ref}");')
            lineas.append('')
    
    lineas.append('});')
    
    return "\n".join(lineas)

def formatear_nombre_propiedad(nombre_columna):
    """Convierte nombre_columna a nombre de propiedad C#"""
    # Manejar casos especiales
    if nombre_columna.lower() == "id":
        return "Id"
    
    # Separar por guiones bajos y capitalizar
    partes = nombre_columna.split('_')
    nombre_formateado = "".join(parte.capitalize() for parte in partes)
    
    return nombre_formateado

def obtener_tipo_columna(tipo_sql, longitud=None, precision=None, escala=None):
    """Obtiene el tipo de columna para Entity Framework"""
    tipo_sql = tipo_sql.upper()
    
    tipos_mapeo = {
        "INT": "integer",
        "INT4": "integer",
        "INT8": "bigint",
        "INTEGER": "integer",
        "BIGINT": "bigint",
        "SMALLINT": "smallint",
        "VARCHAR": f"varchar({longitud})" if longitud else "varchar",
        "CHAR": f"char({longitud})" if longitud else "char",
        "TEXT": "text",
        "NVARCHAR": f"nvarchar({longitud})" if longitud else "nvarchar",
        "NCHAR": f"nchar({longitud})" if longitud else "nchar",
        "BOOL": "boolean",
        "BOOLEAN": "boolean",
        "BIT": "bit",
        "TIMESTAMP": "timestamp",
        "DATETIME": "datetime",
        "DATE": "date",
        "TIME": "time",
        "NUMERIC": f"numeric({precision},{escala})" if precision else "numeric",
        "DECIMAL": f"decimal({precision},{escala})" if precision else "decimal",
        "FLOAT": "float",
        "FLOAT8": "double precision",
        "REAL": "real",
        "MONEY": "money",
        "UUID": "uuid",
        "JSON": "json",
        "JSONB": "jsonb"
    }
    
    return tipos_mapeo.get(tipo_sql, tipo_sql.lower())

def generar_clase_dbcontext(nombre_contexto, metadatos_lista):
    """Genera la clase DbContext completa"""
    lineas = [
        "using Microsoft.EntityFrameworkCore;",
        "using Microsoft.EntityFrameworkCore.Metadata.Builders;",
        "",
        "namespace TuProyecto.Data",
        "{",
        f'    public class {nombre_contexto} : DbContext',
        "    {",
        f'        public {nombre_contexto}(DbContextOptions<{nombre_contexto}> options) : base(options)',
        "        { }",
        "",
        "        protected override void OnModelCreating(ModelBuilder modelBuilder)",
        "        {"
    ]
    
    # Agregar configuraciones para cada tabla
    for metadatos in metadatos_lista:
        nombre_clase = "".join(part.capitalize() for part in metadatos["tabla"].split('_'))
        lineas.append(f'            modelBuilder.ApplyConfiguration(new {nombre_clase}Configuration());')
    
    lineas.extend([
        "            base.OnModelCreating(modelBuilder);",
        "        }",
        "    }",
        "",
        "    // Configuraciones de cada entidad"
    ])
    
    # Generar clases de configuración
    for metadatos in metadatos_lista:
        nombre_clase = "".join(part.capitalize() for part in metadatos["tabla"].split('_'))
        lineas.append(f"")
        lineas.append(f"    public class {nombre_clase}Configuration : IEntityTypeConfiguration<{nombre_clase}>")
        lineas.append("    {")
        lineas.append("        public void Configure(EntityTypeBuilder<Epica> builder)")
        lineas.append("        {")
        
        # Agregar la configuración generada
        config = generar_configuracion_entity(metadatos)
        for linea in config.split('\n'):
            lineas.append(f"            {linea}")
        
        lineas.append("        }")
        lineas.append("    }")
    
    lineas.append("}")
    
    return "\n".join(lineas)