import pandas as pd
from datetime import datetime
import os

def generar_calls_tramites_desde_excel(archivo_excel, hoja=0, usuario='admin'):
    """
    Genera llamadas al procedimiento almacenado de trámites desde un archivo Excel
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
    
    # Verificar columnas requeridas
    columnas_requeridas = ['rfc', 'nombretramite', 'estado', 'fechaestatus']
    columnas_faltantes = [col for col in columnas_requeridas if col not in df.columns]
    
    if columnas_faltantes:
        print(f"❌ Columnas faltantes: {columnas_faltantes}")
        print("Las columnas deben llamarse exactamente: rfc, nombretramite, estado, fechaestatus")
        return
    
    # Procesar cada fila
    calls_generados = []
    errores = []
    
    for idx, row in df.iterrows():
        try:
            # Obtener valores
            rfc = str(row['rfc']).strip() if pd.notna(row['rfc']) else ''
            tramite = str(row['nombretramite']).strip() if pd.notna(row['nombretramite']) else ''
            estado = str(row['estado']).strip() if pd.notna(row['estado']) else ''
            fecha = row['fechaestatus']
            
            # Validar datos básicos
            if not rfc or rfc.lower() == 'nan':
                errores.append(f"Fila {idx + 2}: RFC vacío")
                continue
                
            if not tramite or tramite.lower() == 'nan':
                errores.append(f"Fila {idx + 2}: Nombre de trámite vacío")
                continue
                
            if not estado or estado.lower() == 'nan':
                errores.append(f"Fila {idx + 2}: Estado vacío")
                continue
            
            # Formatear la fecha
            if pd.isna(fecha):
                fecha_str = "CURRENT_TIMESTAMP"
            else:
                try:
                    if isinstance(fecha, (pd.Timestamp, datetime)):
                        fecha_str = f"'{fecha.strftime('%Y-%m-%d %H:%M:%S')}'::TIMESTAMP"
                    else:
                        fecha_dt = pd.to_datetime(fecha)
                        fecha_str = f"'{fecha_dt.strftime('%Y-%m-%d %H:%M:%S')}'::TIMESTAMP"
                except:
                    fecha_str = f"'{fecha}'::TIMESTAMP"
            
            # Crear el CALL statement para trámites
            call = f"""CALL catalogos.InsertarPersonalTramite(
    '{rfc}',    -- RFC
    '{tramite}',       -- Nombre del trámite
    '{estado}',       -- Estatus
    {fecha_str},  -- Fecha
    '{usuario}'             -- Usuario
);"""
            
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
    
    # Instrucciones
    print("\n📋 El Excel debe tener las columnas:")
    print("   - rfc")
    print("   - nombretramite")
    print("   - estado")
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