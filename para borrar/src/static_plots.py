import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def generate_plots():
    """
    Función principal para la generación de gráficos estáticos requeridos por el Examen Parcial N° 1.
    Genera un gráfico de barras estático para Mendoza en Matplotlib y un mapa de calor estático
    para todas las provincias según tipo de gestión en Seaborn. Los archivos PNG resultantes
    se almacenan en la carpeta 'graficos/'.
    """
    # Rutas de entrada de datos y almacenamiento de gráficos
    input_file = os.path.join("data", "aprender2024_matematica.csv")
    graphics_dir = "graficos"
    os.makedirs(graphics_dir, exist_ok=True)
    
    print(f"Cargando dataset limpio desde: {input_file}")
    df = pd.read_csv(input_file, sep=',', encoding='utf-8')
    
    # -------------------------------------------------------------
    # 1. Gráfico de Barras Estático (Matplotlib) — Desempeño en Mendoza
    # -------------------------------------------------------------
    print("Generando gráfico de barras de Matplotlib para la provincia de Mendoza...")
    
    # Filtramos el dataset únicamente para la jurisdicción Mendoza
    df_mza = df[df['jurisdiccion'].str.upper() == 'MENDOZA']
    
    # Definimos el orden cronológico y lógico de los niveles de desempeño en el eje X
    levels_order = ['Por debajo del básico', 'Básico', 'Satisfactorio', 'Avanzado']
    
    # Calculamos la media de los porcentajes para cada nivel de desempeño en Mendoza
    # Esto une las filas de los diferentes ámbitos y tipos de gestión de la provincia
    porcentajes = []
    for level in levels_order:
        p_mean = df_mza[df_mza['nivel_desempeno'] == level]['porcentaje'].mean()
        porcentajes.append(p_mean)
        
    # Inicialización del gráfico con tamaño definido (ancho x alto)
    plt.figure(figsize=(10, 6))
    
    # Paleta de colores seleccionada especialmente para los niveles de rendimiento (Rojo -> Verde)
    colors = ['#e74c3c', '#f39c12', '#2ecc71', '#27ae60']
    
    # Dibujamos las barras del gráfico
    bars = plt.bar(levels_order, porcentajes, color=colors, edgecolor='none', width=0.6, zorder=3)
    
    # Título y etiquetas con tipografía personalizada, tamaños y espaciados prolijos
    plt.title('Desempeño en Matemática — Mendoza — Operativo Aprender 2024', fontsize=14, fontweight='bold', pad=20, color='#1e293b')
    plt.xlabel('Nivel de desempeño', fontsize=12, labelpad=10, color='#475569')
    plt.ylabel('Porcentaje de estudiantes (%)', fontsize=12, labelpad=10, color='#475569')
    
    # Configuración estética de las grillas de fondo y bordes (spines) del gráfico
    plt.grid(axis='y', linestyle='--', alpha=0.5, zorder=0)
    ax = plt.gca()
    # Ocultamos los bordes superior y derecho para dar un diseño más limpio y moderno
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    # Coloreamos los ejes restantes con un tono gris suave
    ax.spines['left'].set_color('#cbd5e1')
    ax.spines['bottom'].set_color('#cbd5e1')
    ax.tick_params(axis='both', colors='#475569')
    plt.ylim(0, 100) # Rango fijo de 0% a 100%
    
    # Añadimos etiquetas de texto con el porcentaje exacto arriba de cada barra
    for bar in bars:
        height = bar.get_height()
        plt.text(
            bar.get_x() + bar.get_width()/2.,
            height + 2,
            f'{height:.2f}%',
            ha='center',
            va='bottom',
            fontsize=10,
            fontweight='bold',
            color='#334155'
        )
        
    plt.tight_layout() # Ajuste automático de márgenes para evitar recortes
    bar_chart_path = os.path.join(graphics_dir, "barras_desempeno_mendoza.png")
    plt.savefig(bar_chart_path, dpi=150) # Guardamos en alta definición
    plt.close()
    print(f"Gráfico de barras de Mendoza guardado en: {bar_chart_path}")
    
    # -------------------------------------------------------------
    # 2. Mapa de Calor Estático (Seaborn) — Provincia x Tipo de Gestión
    # -------------------------------------------------------------
    print("Generando mapa de calor de Seaborn por Provincia y Tipo de Gestión...")
    
    # Filtramos para quedarnos sólo con los niveles Satisfactorio y Avanzado
    niveles_ok = ['Satisfactorio', 'Avanzado']
    df_ok = df[df['nivel_desempeno'].isin(niveles_ok)].copy()
    
    # Paso 1: Sumamos los porcentajes de Satisfactorio + Avanzado para cada combinación (provincia, gestión, ámbito)
    df_pivot_prep = df_ok.groupby(['jurisdiccion', 'tipo_gestion', 'ambito'])['porcentaje'].sum().reset_index()
    
    # Paso 2: Calculamos el promedio sobre los ámbitos (Urbano/Rural) para obtener la tasa final por Gestión y Provincia
    df_resumen = df_pivot_prep.groupby(['jurisdiccion', 'tipo_gestion'])['porcentaje'].mean().reset_index()
    
    # Construimos la tabla dinámica (pivoteada) requerida por el mapa de calor:
    # Filas: provincias, Columnas: Estatal y Privado, Valores: % acumulado óptimo
    pivot = df_resumen.pivot_table(
        values='porcentaje',
        index='jurisdiccion',
        columns='tipo_gestion',
        aggfunc='sum'
    )
    
    # Ordenamos las filas (provincias) según el rendimiento promedio general para mejorar la lectura visual
    pivot['Promedio'] = pivot.mean(axis=1)
    pivot = pivot.sort_values('Promedio', ascending=False)
    pivot = pivot.drop(columns=['Promedio'])
    
    # Configuramos el tema visual limpio de Seaborn
    sns.set_theme(style='whitegrid')
    plt.figure(figsize=(10, 12))
    
    # Dibujamos el mapa de calor
    sns.heatmap(
        pivot,
        annot=True,              # Mostrar los valores numéricos dentro de cada celda
        fmt='.1f',               # Formato de un solo decimal (ej. 15.3%)
        cmap='RdYlGn',           # Paleta de colores degradados de Rojo (bajo) a Verde (alto)
        linewidths=0.5,          # Grosor de las líneas divisorias de celdas
        linecolor='#cbd5e1',     # Color gris suave para las líneas divisorias
        cbar_kws={'label': '% Satisfactorio + Avanzado'}, # Etiqueta de la barra de color lateral
        annot_kws={'fontsize': 10, 'weight': 'bold'}     # Estilo de letra dentro de las celdas
    )
    
    # Configuración de títulos, ejes y tamaños de fuente
    plt.title('Desempeño Matemática por Provincia y Tipo de Gestión\n% Nivel Satisfactorio + Avanzado — Operativo Aprender 2024',
              fontsize=13, fontweight='bold', pad=25, color='#1e293b')
    plt.xlabel('Tipo de Gestión', fontsize=11, labelpad=12, color='#475569')
    plt.ylabel('Provincia', fontsize=11, labelpad=12, color='#475569')
    plt.xticks(fontsize=10, fontweight='bold')
    plt.yticks(fontsize=9)
    
    plt.tight_layout()
    heatmap_path = os.path.join(graphics_dir, "heatmap_gestion_provincia.png")
    plt.savefig(heatmap_path, dpi=150)
    plt.close()
    print(f"Mapa de calor de Seaborn guardado en: {heatmap_path}")

if __name__ == "__main__":
    generate_plots()
