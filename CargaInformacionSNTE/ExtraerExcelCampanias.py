import pandas as pd
from datetime import datetime
import os

def generar_calls_desde_excel(archivo_excel, hoja=0, usuario='admin'):
    """
    Genera llamadas al procedimiento almacenado desde un archivo Excel
    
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
    
    # Verificar que las columnas necesarias existan
    columnas_requeridas = ['rfc', 'nombrecampaña', 'estado', 'fechaestatus']
    columnas_df = [col.lower().strip() for col in df.columns]
    
    for col in columnas_requeridas:
        if col not in columnas_df:
            print(f"❌ Columna requerida no encontrada: '{col}'")
            print(f"📋 Columnas encontradas: {list(df.columns)}")
            return
    
    # Renombrar columnas para trabajar más fácil
    df.columns = [col.lower().strip() for col in df.columns]
    
    # Procesar cada fila
    calls_generados = []
    errores = []
    
    for idx, row in df.iterrows():
        try:
            # Obtener valores (manejar NaN)
            rfc = str(row['rfc']).strip() if pd.notna(row['rfc']) else ''
            nombre_campania = str(row['nombrecampaña']).strip() if pd.notna(row['nombrecampaña']) else ''
            estado = str(row['estado']).strip() if pd.notna(row['estado']) else ''
            fechaestatus = row['fechaestatus']
            
            # Validar datos básicos
            if not rfc or rfc.lower() == 'nan':
                errores.append(f"Fila {idx + 2}: RFC vacío")
                continue
                
            if not nombre_campania or nombre_campania.lower() == 'nan':
                errores.append(f"Fila {idx + 2}: Nombre de campaña vacío")
                continue
                
            if not estado or estado.lower() == 'nan':
                errores.append(f"Fila {idx + 2}: Estado vacío")
                continue
            
            # Formatear la fecha
            if pd.isna(fechaestatus):
                # Si no hay fecha, usar CURRENT_TIMESTAMP
                fecha_formateada = "CURRENT_TIMESTAMP"
            else:
                # Convertir a datetime si es necesario
                if isinstance(fechaestatus, (pd.Timestamp, datetime)):
                    fecha_formateada = f"'{fechaestatus.strftime('%Y-%m-%d %H:%M:%S')}'::TIMESTAMP"
                elif isinstance(fechaestatus, str):
                    # Intentar parsear la fecha
                    try:
                        fecha_parsed = pd.to_datetime(fechaestatus)
                        fecha_formateada = f"'{fecha_parsed.strftime('%Y-%m-%d %H:%M:%S')}'::TIMESTAMP"
                    except:
                        fecha_formateada = f"'{fechaestatus}'::TIMESTAMP"
                else:
                    fecha_formateada = f"'{fechaestatus}'::TIMESTAMP"
            
            # Crear el CALL statement
            call = f"""CALL catalogos.InsertarPersonalCampania(
    '{rfc}',    -- RFC
    '{nombre_campania}',       -- Nombre de campaña
    '{estado}',       -- Estatus
    {fecha_formateada},  -- Fecha específica
    '{usuario}'             -- Usuario que da de alta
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
        nombre_archivo = f"calls_campania_{datetime.now().strftime('%Y%m%d_%H%M%S')}.sql"
        with open(nombre_archivo, 'w', encoding='utf-8') as f:
            f.write("-- CALLS generados desde Excel\n")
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
    print("🔄 GENERADOR DE CALLS PARA PERSONAL CAMPANIA")
    print("=" * 80)
    
    # Solicitar archivo Excel
    while True:
        archivo = input("\n📁 Ingresa la ruta del archivo Excel (o 'salir'): ").strip()
        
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
        generar_calls_desde_excel(archivo, hoja, usuario)
        
        # Preguntar si quiere procesar otro archivo
        continuar = input("\n🔄 ¿Procesar otro archivo? (s/n): ").strip().lower()
        if continuar != 's':
            print("👋 Hasta luego!")
            break

if __name__ == "__main__":
    main()