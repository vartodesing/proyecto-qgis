import os
import base64
import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

# Inicialización de la aplicación Dash y carga de fuentes desde Google Fonts:
# Cargamos 'Outfit' para títulos pesados y llamativos, e 'Inter' para textos de lectura.
external_stylesheets = [
    'https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Inter:wght@300;400;500;600;700&display=swap'
]
app = Dash(__name__, external_stylesheets=external_stylesheets)
app.title = "Dashboard Aprender 2024 — Desempeño en Matemática"

# Ruta de carga para el dataset limpio en formato largo
file_path = os.path.join("data", "aprender2024_matematica.csv")
df = pd.read_csv(file_path)

# Filtramos los datos para quedarnos con los niveles Satisfactorio y Avanzado
# Esto nos servirá para computar el porcentaje de desempeño óptimo
df_ok = df[df['nivel_desempeno'].isin(['Satisfactorio', 'Avanzado'])].copy()

def get_base64_image(image_filename):
    """
    Función utilitaria para leer una imagen del disco en formato binario
    y devolver una cadena codificada en Base64. Esto permite inyectar
    gráficos de Matplotlib y Seaborn de forma robusta directamente en el HTML
    sin depender de rutas relativas de archivos en el servidor Flask.
    """
    image_path = os.path.join("graficos", image_filename)
    if os.path.exists(image_path):
        with open(image_path, "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")
        return f"data:image/png;base64,{encoded}"
    return ""

# -------------------------------------------------------------
# CÁLCULOS PRECOMPUTADOS PARA LAS TARJETAS DE KPIS
# -------------------------------------------------------------
# 1. Total de registros/combinaciones almacenados en el dataset
total_rows = len(df)

# 2. Promedio Nacional de Desempeño Óptimo (Satisfactorio + Avanzado):
# Agrupamos por provincia, gestión y ámbito, sumamos el desempeño óptimo de cada grupo
# y obtenemos el promedio matemático consolidado de todos los grupos.
df_nat_prep = df_ok.groupby(['jurisdiccion', 'tipo_gestion', 'ambito'])['porcentaje'].sum().reset_index()
national_avg = df_nat_prep['porcentaje'].mean()

# 3. Promedio Mendoza (Satisfactorio + Avanzado):
# Realizamos el mismo proceso de agregación pero únicamente para las combinaciones de Mendoza.
df_mza_prep = df_ok[df_ok['jurisdiccion'] == 'Mendoza'].groupby(['tipo_gestion', 'ambito'])['porcentaje'].sum().reset_index()
mendoza_avg = df_mza_prep['porcentaje'].mean()

# 4. Provincia Líder y su Porcentaje Máximo:
# Agrupamos por jurisdicción, tipo de gestión y ámbito para obtener los promedios totales,
# ordenamos de forma descendente y tomamos el registro de la provincia con mayor desempeño.
df_prov_prep = df_ok.groupby(['jurisdiccion', 'tipo_gestion', 'ambito'])['porcentaje'].sum().reset_index()
df_prov_avg = df_prov_prep.groupby('jurisdiccion')['porcentaje'].mean().reset_index()
best_prov_row = df_prov_avg.sort_values('porcentaje', ascending=False).iloc[0]
best_prov_name = best_prov_row['jurisdiccion']
best_prov_pct = best_prov_row['porcentaje']

# -------------------------------------------------------------
# OPCIONES PARA EL SELECTOR DROPDOWN
# -------------------------------------------------------------
# Definimos la lista de opciones agregando la opción general 'Todos' al inicio.
opciones_gestion = [{'label': 'Todos', 'value': 'Todos'}] + [
    {'label': g, 'value': g} for g in sorted(df['tipo_gestion'].unique())
]

# Helper para crear tarjetas de KPIs de forma DRY:
def crear_tarjeta_kpi(titulo, valor, descripcion, color_valor):
    """
    Función utilitaria (DRY) para estandarizar la creación de tarjetas de KPI.
    Reutiliza la estructura HTML, las clases CSS y expone solo las variables dinámicas.
    """
    return html.Div(
        className="kpi-card",
        children=[
            html.P(titulo, className="kpi-title"),
            html.H2(valor, className="kpi-value", style={'color': color_valor}),
            html.P(descripcion, className="kpi-desc")
        ]
    )

# -------------------------------------------------------------
# ESTRUCTURA DE DISEÑO DEL DASHBOARD (HTML5 Semántico y CSS clases)
# -------------------------------------------------------------
app.layout = html.Div(
    style={
        'backgroundColor': '#0f172a',
        'color': '#f8fafc',
        'fontFamily': '"Inter", sans-serif',
        'minHeight': '100vh',
        'padding': '30px 40px',
        'margin': '0'
    },
    children=[
        # Cabecera principal del Dashboard (Semántica HTML5 <header>)
        html.Header(
            className="dashboard-header",
            children=[
                html.Div(children=[
                    html.H1(
                        "Desempeño en Matemática — Operativo Aprender 2024",
                        style={
                            'fontFamily': '"Outfit", sans-serif',
                            'fontSize': '28px',
                            'fontWeight': '700',
                            'margin': '0 0 5px 0',
                            'background': 'linear-gradient(to right, #06b6d4, #10b981)',
                            '-webkit-background-clip': 'text',
                            '-webkit-text-fill-color': 'transparent'
                        }
                    ),
                    html.P(
                        "Instituto Superior Manuel Belgrano | Tecnicatura en Ciencia de Datos e IA",
                        style={'fontSize': '14px', 'color': '#94a3b8', 'margin': '0'}
                    )
                ]),
                # Etiqueta de la materia en la esquina superior derecha
                html.Div(
                    className="materia-badge",
                    children=[
                        html.Span("Materia: ", style={'fontWeight': 'bold', 'color': '#06b6d4'}),
                        "Programación Orientada al Análisis de Datos"
                    ]
                )
            ]
        ),
        
        # Bloque principal del contenido (Semántica HTML5 <main>)
        html.Main(
            children=[
                # Fila de Indicadores Clave (Sección semántica HTML5 <section>)
                html.Section(
                    className="grid-kpis",
                    children=[
                        crear_tarjeta_kpi(
                            "PROMEDIO NACIONAL (SATISF. + AVANZ.)",
                            f"{national_avg:.2f}%",
                            "Estudiantes con desempeño óptimo en el país",
                            "#38bdf8"
                        ),
                        crear_tarjeta_kpi(
                            "PROMEDIO MENDOZA (SATISF. + AVANZ.)",
                            f"{mendoza_avg:.2f}%",
                            "Estudiantes con desempeño óptimo en la provincia",
                            "#34d399"
                        ),
                        crear_tarjeta_kpi(
                            "PROVINCIA LÍDER",
                            f"{best_prov_pct:.2f}%",
                            best_prov_name,
                            "#f43f5e"
                        )
                    ]
                ),
                
                # Contenedor Principal: Filtro Dropdown e Histograma Plotly (Sección semántica HTML5 <section>)
                html.Section(
                    className="main-panel",
                    children=[
                        html.Div(
                            style={
                                'display': 'flex',
                                'justifyContent': 'space-between',
                                'alignItems': 'center',
                                'flexWrap': 'wrap',
                                'gap': '15px',
                                'marginBottom': '20px'
                            },
                            children=[
                                html.Div(children=[
                                    html.H3("Ranking Nacional por Nivel de Desempeño", style={'fontSize': '18px', 'fontWeight': '600', 'margin': '0 0 5px 0', 'fontFamily': '"Outfit", sans-serif'}),
                                    html.P("Compara el porcentaje de estudiantes en los niveles Satisfactorio y Avanzado.", style={'fontSize': '13px', 'color': '#94a3b8', 'margin': '0'})
                                ]),
                                # Selector Dropdown para el filtrado de datos en tiempo real
                                html.Div(
                                    style={'width': '260px'},
                                    children=[
                                        html.Label("Filtrar por tipo de gestión:", style={'fontSize': '12px', 'fontWeight': '500', 'color': '#94a3b8', 'display': 'block', 'marginBottom': '6px'}),
                                        dcc.Dropdown(
                                            id='filtro-gestion',
                                            options=opciones_gestion,
                                            value='Todos',
                                            clearable=False,
                                            className='dash-dropdown'
                                        )
                                    ]
                                )
                            ]
                        ),
                        
                        # Gráfico interactivo (Plotly Graph)
                        dcc.Graph(
                            id='ranking-provincias',
                            config={'displayModeBar': False},
                            style={'height': '650px'}
                        )
                    ]
                ),
                
                # Fila Inferior: Gráficos Estáticos (Sección semántica HTML5 <section>)
                html.Section(
                    className="grid-static-plots",
                    children=[
                        # Tarjeta de Matplotlib (Mendoza)
                        html.Div(
                            className="main-panel",
                            style={'marginBottom': '0'},
                            children=[
                                html.H3("Mendoza: Distribución de Desempeño", style={'fontSize': '16px', 'fontWeight': '600', 'margin': '0 0 10px 0', 'fontFamily': '"Outfit", sans-serif'}),
                                html.P("Gráfico estático generado con Matplotlib que muestra el promedio de estudiantes en cada nivel en la provincia de Mendoza.", style={'fontSize': '12px', 'color': '#94a3b8', 'marginBottom': '20px'}),
                                html.Div(
                                    id='matplotlib-container',
                                    style={'display': 'flex', 'justifyContent': 'center'},
                                    children=[
                                        html.Img(
                                            id='matplotlib-img',
                                            style={'maxWidth': '100%', 'borderRadius': '10px', 'boxShadow': '0 4px 15px rgba(0,0,0,0.2)'}
                                        )
                                    ]
                                )
                            ]
                        ),
                        # Tarjeta de Seaborn (Heatmap comparativo)
                        html.Div(
                            className="main-panel",
                            style={'marginBottom': '0'},
                            children=[
                                html.H3("Comparativa por Gestión (Provincia x Sector)", style={'fontSize': '16px', 'fontWeight': '600', 'margin': '0 0 10px 0', 'fontFamily': '"Outfit", sans-serif'}),
                                html.P("Mapa de calor estático generado con Seaborn que compara el porcentaje Satisfactorio + Avanzado según el sector estatal y privado.", style={'fontSize': '12px', 'color': '#94a3b8', 'marginBottom': '20px'}),
                                html.Div(
                                    id='seaborn-container',
                                    style={'display': 'flex', 'justifyContent': 'center'},
                                    children=[
                                        html.Img(
                                            id='seaborn-img',
                                            style={'maxWidth': '100%', 'borderRadius': '10px', 'boxShadow': '0 4px 15px rgba(0,0,0,0.2)'}
                                        )
                                    ]
                                )
                            ]
                        )
                    ]
                )
            ]
        ),
        
        # Pie de página (Semántica HTML5 <footer>)
        html.Footer(
            className="dashboard-footer",
            children=[
                html.P("Examen Parcial N° 1 — Programación Orientada al Análisis de Datos (POAD)"),
                html.P("Datos oficiales del Operativo Aprender 2024 (datos.gob.ar)", style={'fontSize': '10px', 'marginTop': '5px'})
            ]
        )
    ]
)

# -------------------------------------------------------------
# CALLBACK DE DASH PARA CONTROL DE INTERACTIVIDAD Y ACTUALIZACIÓN
# -------------------------------------------------------------
@app.callback(
    [
        Output('ranking-provincias', 'figure'),
        Output('matplotlib-img', 'src'),
        Output('seaborn-img', 'src')
    ],
    [Input('filtro-gestion', 'value')]
)
def update_dashboard(gestion):
    """
    Función de callback ejecutada por Dash. Recibe el tipo de gestión seleccionado
    y actualiza en consecuencia el ranking de provincias interactivo de Plotly,
    además de refrescar la visualización de los gráficos estáticos inyectados.
    """
    # 1. Aplicación del filtro seleccionado y ordenamiento de provincias
    if not gestion or gestion == 'Todos':
        df_filtered = df_ok
        title_suffix = " (Gestión Pública y Privada)"
        group_cols = ['jurisdiccion', 'tipo_gestion', 'ambito']
    else:
        df_filtered = df_ok[df_ok['tipo_gestion'] == gestion]
        title_suffix = f" (Gestión: {gestion})"
        group_cols = ['jurisdiccion', 'ambito']
        
    # Agrupamos sumando el rendimiento óptimo por subgrupo, y luego promediamos sobre ellos por provincia (DRY simplificado)
    df_rank = df_filtered.groupby(group_cols)['porcentaje'].sum().reset_index()
    df_rank = df_rank.groupby('jurisdiccion')['porcentaje'].mean().reset_index()
    
    # Ordenamos el dataframe resultante por el porcentaje de rendimiento acumulado para el gráfico
    df_rank = df_rank.sort_values('porcentaje', ascending=True)
    
    # 2. Creación del gráfico de barras horizontal interactivo en Plotly Express
    fig = px.bar(
        df_rank,
        x='porcentaje',
        y='jurisdiccion',
        orientation='h',
        color='porcentaje',
        color_continuous_scale='RdYlGn', # Degradado de rojo a verde
        range_color=[0, 45], # Rango de la escala basado en los máximos observados (CABA ~34%)
        labels={'porcentaje': '% Estudiantes (Satisf. + Avanz.)', 'jurisdiccion': 'Provincia'},
        title=f"Ranking de Provincias — % Nivel Satisfactorio + Avanzado{title_suffix}"
    )
    
    # Personalización visual detallada del layout de Plotly para que armonice con el diseño oscuro:
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)', # Fondo exterior transparente para acoplar al div
        plot_bgcolor='rgba(0,0,0,0)',  # Fondo del gráfico transparente
        font_family='"Inter", sans-serif',
        font_color='#cbd5e1',
        title_font_family='"Outfit", sans-serif',
        title_font_size=15,
        title_font_color='#f8fafc',
        margin=dict(l=10, r=10, t=40, b=10),
        xaxis=dict(
            gridcolor='rgba(255,255,255,0.05)', # Líneas de grilla muy suaves
            zerolinecolor='rgba(255,255,255,0.1)',
            ticksuffix='%',
            range=[0, 45]
        ),
        yaxis=dict(
            gridcolor='rgba(255,255,255,0.05)',
            categoryorder='total ascending' # Forzar ordenamiento de las barras de menor a mayor
        ),
        coloraxis_colorbar=dict(
            title='% Desempeño',
            thicknessmode="pixels", thickness=15,
            lenmode="pixels", len=300,
            yanchor="middle", y=0.5
        )
    )
    
    # Ajuste de las etiquetas flotantes (tooltip) al hacer hover sobre las barras
    fig.update_traces(
        hovertemplate="<b>%{y}</b><br>%{x:.2f}% de los estudiantes<extra></extra>"
    )
    
    # 3. Carga en Base64 de las imágenes de Matplotlib y Seaborn
    matplotlib_src = get_base64_image("barras_desempeno_mendoza.png")
    seaborn_src = get_base64_image("heatmap_gestion_provincia.png")
    
    return fig, matplotlib_src, seaborn_src

if __name__ == '__main__':
    # Lanzamos el servidor de Flask en modo de depuración activa sobre el puerto 8050
    app.run(debug=True, port=8050)

