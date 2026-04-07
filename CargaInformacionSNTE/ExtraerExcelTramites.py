import pandas as pd
from datetime import datetime
import os

def generar_calls_tramites_desde_excel(archivo_excel, hoja=0, usuario='admin'):
    """
    Genera llamadas al procedimiento almacenado de trámites desde un archivo Excel
    
    Args:
        archivo_excel (str): Ruta al archivo Excel
        hoja (int/str): Número de hoja (0) o nombre de la hoja
        usuario (str): Usuario que da de alta (default: 'admin')
    """
    
    # Leer el archivo Excel
    try:
        df = pd.read_excel(archivo_excel, sheet_name=hoja)
        print(f"✅ Archivo leído: {archivo_excel}")
        print(f"📊 Total de registros: {len(df)}")
        print("-" * 80)
    except Exception as e:
        print(f"❌ Error al leer el archivo: {e}")
        return
    
    # Normalizar nombres de columnas (minúsculas y sin espacios)
    df.columns = [col.strip().lower() for col in df.columns]
    print(f"📋 Columnas encontradas: {list(df.columns)}")
    
    # Verificar columnas requeridas (nuevo formato)
    columnas_requeridas = ['rfc', 'nombre', 'nombre del trámite', 'estatus', 
                          'delegacion', 'region', 'sector', 'año']
    columnas_faltantes = [col for col in columnas_requeridas if col not in df.columns]
    
    if columnas_faltantes:
        print(f"❌ Columnas faltantes: {columnas_faltantes}")
        print("Las columnas deben llamarse exactamente: rfc, nombre, nombre del trámite, estatus, delegacion, region, sector, año")
        return
    
    # Procesar cada fila
    calls_generados = []
    errores = []
    contador = 1

    for idx, row in df.iterrows():
        try:
            # Obtener valores
            rfc = str(row['rfc']).strip() if pd.notna(row['rfc']) else ''
            nombre = str(row['nombre']).strip() if pd.notna(row['nombre']) else ''
            nombre_tramite = str(row['nombre del trámite']).strip() if pd.notna(row['nombre del trámite']) else ''
            estatus = str(row['estatus']).strip() if pd.notna(row['estatus']) else ''
            delegacion = str(row['delegacion']).strip() if pd.notna(row['delegacion']) else ''
            region = str(row['region']).strip() if pd.notna(row['region']) else ''
            sector = str(row['sector']).strip() if pd.notna(row['sector']) else ''
            plazas = str(row['plazas']).strip() if pd.notna(row['plazas']) else ''
            año = str(row['año']).strip() if pd.notna(row['año']) else ''
            
            # Validar datos básicos (campos obligatorios)
            if not rfc or rfc.lower() == 'nan':
                errores.append(f"Fila {idx + 2}: RFC vacío")
                continue
                
            if not nombre_tramite or nombre_tramite.lower() == 'nan':
                errores.append(f"Fila {idx + 2}: Nombre del trámite vacío")
                continue
                
            if not estatus or estatus.lower() == 'nan':
                errores.append(f"Fila {idx + 2}: Estatus vacío")
                continue
            
            if not delegacion or delegacion.lower() == 'nan':
                errores.append(f"Fila {idx + 2}: Delegación vacía")
                continue
            
            if not region or region.lower() == 'nan':
                errores.append(f"Fila {idx + 2}: Región vacía")
                continue
            
            # Campos opcionales con valor por defecto
            if not nombre or nombre.lower() == 'nan':
                nombre = 'NO ESPECIFICADO'
            
            if not sector or sector.lower() == 'nan':
                sector = 'NO ESPECIFICADO'
            
            if not plazas or plazas.lower() == 'nan':
                plazas = '0'
            
            if not año or año.lower() == 'nan':
                año = str(datetime.now().year)
            
            # Crear el CALL statement para trámites (nuevo formato)
            call = f"""CALL catalogos.InsertarPersonalTramite(
                '{rfc}',           -- RFC
                '{nombre}',        -- Nombre del personal
                '{nombre_tramite}', -- Nombre del trámite
                '{estatus}',       -- Estatus
                '{delegacion}',    -- Delegación
                '{region}',        -- Región
                '{sector}',        -- Sector
                '{plazas}',          -- Plazas
                '{año}',             -- Año
                '{usuario}',        -- Usuario que da de alta
                '{contador}'
            );"""
            
            contador = contador + 1
            calls_generados.append(call)
            
        except Exception as e:
            errores.append(f"Fila {idx + 2}: Error inesperado - {str(e)}")
    
    # Mostrar resultados
    print(f"\n📝 CALLS GENERADOS ({len(calls_generados)}):")
    print("=" * 80)
    
    for i, call in enumerate(calls_generados, 1):
        print(f"\n-- Registro {i}")
        print(call)
    
    if errores:
        print("\n⚠️  ERRORES ENCONTRADOS:")
        print("-" * 40)
        for error in errores:
            print(f"  {error}")
    
    # Guardar en archivo de texto
    if calls_generados:
        nombre_archivo = f"calls_tramites_{datetime.now().strftime('%Y%m%d_%H%M%S')}.sql"
        with open(nombre_archivo, 'w', encoding='utf-8') as f:
            f.write("-- CALLS para InsertarPersonalTramite\n")
            f.write(f"-- Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"-- Total registros: {len(calls_generados)}\n")
            f.write("=" * 80 + "\n\n")
            
            for i, call in enumerate(calls_generados, 1):
                f.write(f"-- Registro {i}\n")
                f.write(call + "\n\n")
        
        print(f"\n💾 Archivo guardado: {nombre_archivo}")
    
    print(f"\n📊 Resumen:")
    print(f"  ✅ Registros procesados: {len(calls_generados)}")
    print(f"  ❌ Errores: {len(errores)}")

def main():
    """Función principal"""
    print("=" * 80)
    print("🔄 GENERADOR DE CALLS PARA TRÁMITES PERSONALES")
    print("=" * 80)
    
    # Instrucciones actualizadas
    print("\n📋 El Excel debe tener las columnas:")
    print("   - RFC")
    print("   - Nombre")
    print("   - Nombre del trámite")
    print("   - Estatus")
    print("   - Delegacion")
    print("   - Region")
    print("   - Sector")
    print("   - fechaestatus")
    print("-" * 80)
    
    # Solicitar archivo Excel
    while True:
        archivo = input("\n📁 Ingresa la ruta del archivo Excel (o 'salir'): ").strip().strip('"')
        
        if archivo.lower() == 'salir':
            print("👋 Hasta luego!")
            return
        
        if not os.path.exists(archivo):
            print(f"❌ El archivo '{archivo}' no existe. Intenta de nuevo.")
            continue
        
        # Preguntar por la hoja (opcional)
        hoja = input("📑 Nombre o número de hoja (Enter para primera hoja): ").strip()
        if not hoja:
            hoja = 0
        else:
            try:
                hoja = int(hoja)
            except ValueError:
                pass  # Mantener como string (nombre de hoja)
        
        # Preguntar por el usuario (opcional)
        usuario = input("👤 Usuario (Enter para 'admin'): ").strip()
        if not usuario:
            usuario = 'admin'
        
        print("\n" + "=" * 80)
        generar_calls_tramites_desde_excel(archivo, hoja, usuario)
        
        # Preguntar si quiere procesar otro archivo
        continuar = input("\n🔄 ¿Procesar otro archivo? (s/n): ").strip().lower()
        if continuar != 's':
            print("👋 Hasta luego!")
            break

if __name__ == "__main__":
    main()