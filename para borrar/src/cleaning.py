import os
import pandas as pd

def clean_data():
    """
    Función principal para la limpieza y transformación de los datos del Operativo Aprender 2024.
    Carga el archivo crudo original, corrige encodigs y BOM, convierte valores decimales con coma a punto,
    realiza la agregación ponderada correcta por grupos y transforma el dataset de un formato ancho
    (wide) a uno largo (long) con las 8 columnas requeridas por el checklist.
    """
    # Rutas de los archivos de entrada (original) y salida (limpio)
    input_file = "2024 Base APRENDER - Censal - Secundaria 5-6 año - Agregada - Desempeños de Matematica(in).csv"
    output_file = os.path.join("data", "aprender2024_matematica.csv")
    
    print(f"Cargando datos crudos desde: {input_file}")
    # Carga del dataset original usando delimitador punto y coma (;) y codificación UTF-8
    df = pd.read_csv(input_file, sep=';', encoding='utf-8')
    
    # Normalización de los nombres de columnas iniciales clave:
    # - Renombramos 'sector' a 'tipo_gestion' tal como se solicita.
    # - Tratamos de remover caracteres ocultos BOM que a veces se cargan al inicio de la variable 'jurisdiccion'.
    df = df.rename(columns={
        'sector': 'tipo_gestion',
        'ï»¿jurisdiccion': 'jurisdiccion'
    })
    
    # Si la limpieza del BOM anterior falló por la forma en que Python leyó la cabecera,
    # identificamos la primera columna (columna 0) y forzamos su renombrado a 'jurisdiccion'.
    if 'jurisdiccion' not in df.columns:
        first_col = df.columns[0]
        df = df.rename(columns={first_col: 'jurisdiccion'})
        
    print(f"Dimensiones iniciales del dataset crudo: {df.shape}")
    
    # Mapeo de las columnas de rendimiento en el CSV original a etiquetas legibles y prolijas
    perf_cols = {
        'mdesemp_Por_debajo_del_nivel_básico': 'Por debajo del básico',
        'mdesemp_Básico': 'Básico',
        'mdesemp_Satisfactorio': 'Satisfactorio',
        'mdesemp_Avanzado': 'Avanzado'
    }
    
    # Procesamiento y conversión de tipos para las columnas de desempeño:
    # Las columnas se leen como texto (object) porque traen comas decimales (ej. '628,90').
    # Hacemos una limpieza celda por celda: convertimos a texto, reemplazamos la coma por punto,
    # quitamos espacios vacíos y forzamos el cambio a tipo de dato numérico (float).
    for col in perf_cols.keys():
        df[col] = df[col].astype(str).str.replace(',', '.').str.strip()
        df[col] = pd.to_numeric(df[col], errors='coerce')
        
    # Eliminamos las filas donde todos los valores de rendimiento estén vacíos (sin registros evaluados)
    df = df.dropna(subset=list(perf_cols.keys()), how='all')
    print(f"Dimensiones del dataset tras eliminar nulos de rendimiento: {df.shape}")
    
    # AGREGACIÓN PONDERADA CORRECTA:
    # Agrupamos por provincia, ámbito y tipo de gestión, sumando los conteos estimados de estudiantes.
    # Esto es crucial para respetar el peso censal de cada jurisdicción al calcular porcentajes agregados.
    df_agg = df.groupby(['jurisdiccion', 'ambito', 'tipo_gestion'])[list(perf_cols.keys())].sum().reset_index()
    
    # Obtenemos la sumatoria total de estudiantes evaluados para cada fila agrupada
    df_agg['total_estudiantes'] = df_agg[list(perf_cols.keys())].sum(axis=1)
    
    # Transformación del DataFrame de formato ancho a formato largo (melt)
    # Colapsamos las columnas de niveles de desempeño en filas independientes por grupo.
    df_melted = pd.melt(
        df_agg,
        id_vars=['jurisdiccion', 'ambito', 'tipo_gestion', 'total_estudiantes'],
        value_vars=list(perf_cols.keys()),
        var_name='nivel_desempeno_raw',
        value_name='cantidad_estudiantes'
    )
    
    # Mapeamos los nombres técnicos de las columnas originales a los nombres amigables de rendimiento
    df_melted['nivel_desempeno'] = df_melted['nivel_desempeno_raw'].map(perf_cols)
    
    # Calculamos el porcentaje real para cada nivel dentro de su respectivo grupo
    df_melted['porcentaje'] = (df_melted['cantidad_estudiantes'] / df_melted['total_estudiantes']) * 100
    
    # Filtramos únicamente las columnas definitivas requeridas por el diccionario de datos
    df_final = df_melted[[
        'jurisdiccion',
        'ambito',
        'tipo_gestion',
        'nivel_desempeno',
        'porcentaje'
    ]].copy()
    
    # Agregamos las columnas de metadatos estáticos requeridos por el parcial
    df_final['anio_evaluacion'] = 2024
    df_final['nivel_educativo'] = 'Secundario'
    df_final['anio_escolar'] = '5to año / 6to año'
    
    # Eliminamos cualquier registro que haya quedado con porcentaje NaN (por ejemplo, grupos con total de estudiantes = 0)
    df_final = df_final.dropna(subset=['porcentaje'])
    
    print(f"Dimensiones del dataset limpio final (formato largo): {df_final.shape}")
    
    # Guardamos el resultado en la ruta data/aprender2024_matematica.csv
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    df_final.to_csv(output_file, index=False, sep=',', encoding='utf-8')
    print(f"Dataset procesado guardado exitosamente en: {output_file}")

if __name__ == "__main__":
    clean_data()
