===================================================
 MANUAL DE USUARIO - GENERADORES DE CALLS
===================================================

DESCRIPCION:
------------
Estos scripts en Python leen archivos Excel y generan automaticamente los comandos 
CALL para insertar registros en las tablas de Campanas y Tramites de la base de datos.

ARCHIVOS INCLUIDOS:
-------------------
- ExtraerExcelCampanias.py - Genera CALLS para InsertarPersonalCampania
- ExtraerExcelTramites.py - Genera CALLS para InsertarPersonalTramite


===================================================
 PASO 1: INSTALAR PYTHON (WINDOWS)
===================================================

1. Descargar Python:
   - Ve a: https://www.python.org/downloads/
   - Haz clic en el boton amarillo "Download Python"

2. Instalar Python:
   - Ejecuta el archivo descargado (.exe)
   - IMPORTANTE: Marca la casilla "Add Python to PATH"
   - Haz clic en "Install Now"
   - Espera que termine y haz clic en "Close"

3. Verificar instalacion:
   - Abre PowerShell (Windows + R, escribe "powershell")
   - Escribe: python --version
   - Debe mostrar algo como: Python 3.12.0


===================================================
 PASO 2: INSTALAR LIBRERIAS NECESARIAS
===================================================

En PowerShell, ejecuta:

python -m pip install pandas openpyxl

Si el comando falla, prueba con:
py -m pip install pandas openpyxl

Verificar instalacion:
python -c "import pandas; print('OK')"
python -c "import openpyxl; print('OK')"


===================================================
 PASO 3: PREPARAR EL ARCHIVO EXCEL
===================================================

FORMATO PARA CAMPANIAS (ExtraerExcelCampanias.py):
--------------------------------------------------
El Excel debe tener estas columnas EXACTAMENTE:

| rfc          | nombrecampania | estado     | fechaestatus      |
|--------------|---------------|------------|-------------------|
| SAPE580821JD0| CAMPAMENTO    | Solicitado | 2026-03-10 10:30  |
| ABCD123456XYZ| CURSO VERANO  | Aprobado   | 2026-03-15 14:00  |

FORMATO PARA TRAMITES (ExtraerExcelTramites.py):
------------------------------------------------
El Excel debe tener estas columnas EXACTAMENTE:

| rfc          | nombretramite | estado     | fechaestatus      |
|--------------|--------------|------------|-------------------|
| SAPE580821JD0| LICENCIA     | Solicitado | 2026-03-10 10:30  |
| ABCD123456XYZ| PERMISO      | Aprobado   | 2026-03-15 14:00  |

NOTAS IMPORTANTES:
- Guardar el archivo como .xlsx (no .xls)
- Los nombres de columnas deben ser exactamente iguales (minusculas)
- La columna fechaestatus puede estar vacia (usara CURRENT_TIMESTAMP)
- Puedes tener mas columnas, solo se ignoraran


===================================================
 PASO 4: EJECUTAR EL SCRIPT
===================================================

METODO 1: Doble clic (si Python esta asociado)
-----------------------------------------------
- Haz doble clic en ExtraerExcelCampanias.py o ExtraerExcelTramites.py
- Se abrira una ventana de comandos

METODO 2: Desde PowerShell (RECOMENDADO)
-----------------------------------------
1. Abre PowerShell en la carpeta de los scripts:
   cd C:\Users\TU_USUARIO\Desktop\CARPETA_DESCRIPCIÓN

2. Ejecuta:
   python ExtraerExcelCampanias.py
   O
   python ExtraerExcelTramites.py


===================================================
 PASO 5: SEGUIR LAS INSTRUCCIONES EN PANTALLA
===================================================

El programa pedira:

1. ARCHIVO EXCEL:
   - Escribe la ruta: C:\Users\...\archivo.xlsx
   - O arrastra el archivo a la ventana
   - O solo el nombre si esta en la misma carpeta

2. HOJA DEL EXCEL:
   - Presiona Enter para usar la primera hoja
   - O escribe el nombre/numero de hoja

3. USUARIO:
   - Presiona Enter para usar 'admin'
   - O escribe otro usuario


===================================================
 PASO 6: RESULTADOS
===================================================

El programa generara:

1. En PANTALLA:
   - Los CALLS generados uno por uno
   - Resumen de registros procesados
   - Errores si los hay

2. Un ARCHIVO .sql:
   - Nombre: calls_campania_20260310_143022.sql
   - Se guarda en la misma carpeta
   - Contiene todos los CALLS para ejecutar en BD

EJEMPLO DE SALIDA:
------------------
CALL catalogos.InsertarPersonalCampania(
    'SAPE580821JD0',    -- RFC
    'CAMPAMENTO',       -- Nombre de campania
    'Solicitado',       -- Estatus
    '2026-03-10 10:30:00'::TIMESTAMP,  -- Fecha
    'admin'             -- Usuario
);


===================================================
 SOLUCION DE PROBLEMAS COMUNES
===================================================

PROBLEMA: "python no se reconoce como comando"
SOLUCION: Usar 'py' en lugar de 'python'
   py ExtraerExcelCampanias.py

PROBLEMA: "No module named pandas"
SOLUCION: Instalar las librerias
   python -m pip install pandas openpyxl

PROBLEMA: Error al leer el Excel
SOLUCION: 
   - Cierra el Excel si esta abierto
   - Verifica nombres de columnas (minusculas)
   - Guarda como .xlsx (no .xls)

PROBLEMA: Script se cierra inmediatamente
SOLUCION: Ejecutar desde PowerShell para ver error
   python ExtraerExcelCampanias.py


===================================================
 COMANDOS RAPIDOS (RESUMEN)
===================================================

# 1. Instalar Python (www.python.org) - Marcar "Add to PATH"

# 2. Instalar librerias (PowerShell)
python -m pip install pandas openpyxl

# 3. Ejecutar script
python ExtraerExcelCampanias.py

# 4. Usar archivo .sql generado en la base de datos


===================================================
 NOTAS FINALES
===================================================

- Los scripts NO modifican la base de datos
- Solo GENERAN los comandos SQL
- Debes ejecutar los CALLS en tu gestor de BD
- El usuario por defecto es 'admin'

===================================================