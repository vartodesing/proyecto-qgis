import os
import pandas as pd

def generate_qgis_data():
    """
    Lee el dataset limpio en formato largo (data/aprender2024_matematica.csv),
    consolida los porcentajes a nivel provincial promediando las combinaciones
    de ámbito y gestión (consistente con los cálculos de main.py),
    y genera archivos CSV de formato ancho (una fila por provincia) ideales para QGIS.
    Genera dos versiones: una estándar con acentos y otra normalizada (sin acentos
    y con nombres de provincia simplificados) para evitar fallos de unión.
    """
    input_file = os.path.join("data", "aprender2024_matematica.csv")
    output_file = os.path.join("data", "aprender2024_qgis_provincias.csv")
    output_norm_file = os.path.join("data", "aprender2024_qgis_provincias_sin_acentos.csv")
    
    if not os.path.exists(input_file):
        print(f"Error: No se encontró el archivo de entrada en {input_file}")
        return
        
    print(f"Cargando datos desde: {input_file}")
    df = pd.read_csv(input_file)
    
    # 1. Agrupamos por jurisdicción y nivel de desempeño para calcular el promedio de porcentaje
    # de cada nivel. Esto consolida los ámbitos (Rural/Urbano) y gestiones (Estatal/Privado).
    df_grouped = df.groupby(['jurisdiccion', 'nivel_desempeno'])['porcentaje'].mean().reset_index()
    
    # 2. Pivotamos la tabla para tener las columnas de desempeño por fila de provincia
    df_pivot = df_grouped.pivot(index='jurisdiccion', columns='nivel_desempeno', values='porcentaje').reset_index()
    
    # Reordenamos y renombramos las columnas para que sean claras
    df_pivot = df_pivot.rename(columns={
        'Por debajo del básico': 'porcentaje_bajo_basico',
        'Básico': 'porcentaje_basico',
        'Satisfactorio': 'porcentaje_satisfactorio',
        'Avanzado': 'porcentaje_avanzado'
    })
    
    # 3. Calculamos la columna de desempeño óptimo (Satisfactorio + Avanzado)
    df_pivot['porcentaje_satisfactorio_avanzado'] = df_pivot['porcentaje_satisfactorio'] + df_pivot['porcentaje_avanzado']
    
    # Redondeamos a 2 decimales para prolijidad
    cols_to_round = [
        'porcentaje_bajo_basico', 
        'porcentaje_basico', 
        'porcentaje_satisfactorio', 
        'porcentaje_avanzado', 
        'porcentaje_satisfactorio_avanzado'
    ]
    df_pivot[cols_to_round] = df_pivot[cols_to_round].round(2)
    
    # Guardamos la versión estándar
    df_pivot.to_csv(output_file, index=False, sep=',', encoding='utf-8')
    print(f"Archivo estándar guardado en: {output_file}")
    
    # 4. Creamos la versión normalizada sin acentos y simplificada
    normalization_map = {
        'Ciudad Autónoma de Buenos Aires': 'Ciudad Autonoma de Buenos Aires',
        'Córdoba': 'Cordoba',
        'Entre Ríos': 'Entre Rios',
        'Neuquén': 'Neuquen',
        'Río Negro': 'Rio Negro',
        'Tierra del Fuego, Antártida e Islas del Atlántico Sur': 'Tierra del Fuego',
        'Tucumán': 'Tucuman'
    }
    
    df_norm = df_pivot.copy()
    df_norm['jurisdiccion'] = df_norm['jurisdiccion'].replace(normalization_map)
    
    df_norm.to_csv(output_norm_file, index=False, sep=',', encoding='utf-8')
    print(f"Archivo normalizado (sin acentos) guardado en: {output_norm_file}")

if __name__ == "__main__":
    generate_qgis_data()
