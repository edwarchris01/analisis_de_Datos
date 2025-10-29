from flask import Flask, render_template, request
import pandas as pd

app = Flask(__name__)

# Cargar datos CSV
df = pd.read_csv("datos.csv")

# Convertir columnas numéricas y fechas
df['TOTAL ACTIVOS'] = pd.to_numeric(df['TOTAL ACTIVOS'].astype(str).str.replace(',', ''), errors='coerce')
df['AÑO'] = pd.to_datetime(df['FEC INICIO'], errors='coerce').dt.year
df = df.dropna(subset=['MUNICIPIO', 'TOTAL ACTIVOS'])

# Página principal
@app.route('/')
def index():
    return render_template('index.html')
@app.route('/informacion')
def informacion():
    return render_template('informacion.html')

#  Página de Comercio
@app.route('/comercio')
def comercio():
    #Total de activos por año
    data = df.groupby('AÑO')['TOTAL ACTIVOS'].sum().reset_index()
    años_data = data['AÑO'].apply(int).tolist()            # Convertido a int nativo
    activos_data = data['TOTAL ACTIVOS'].apply(int).tolist()  # Convertido a int nativo

    # Tendencia de empleo (último año)
    df['MES'] = pd.to_datetime(df['FEC INICIO'], errors='coerce').dt.month
    año_max = df['AÑO'].max()
    df_ultimo = df[df['AÑO'] == año_max]
    data_empleo = df_ultimo.groupby('MES')['CANTIDAD DE EMPLEADOS'].sum().reset_index()
    empleos_data = [0] * 12
    for _, row in data_empleo.iterrows():
        empleos_data[int(row['MES']) - 1] = int(row['CANTIDAD DE EMPLEADOS'])

    # Datos para gráfico de pastel
    df_pie = df.groupby('MUNICIPIO')['TOTAL ACTIVOS'].sum().reset_index()
    municipios_pie = df_pie['MUNICIPIO'].tolist()
    establecimientos_pie = df_pie['TOTAL ACTIVOS'].apply(int).tolist()  # Convertido a int nativo

    return render_template(
        'comercio.html',
        municipios=sorted(df['MUNICIPIO'].dropna().unique()),
        subcategorias=sorted(df['DESCRIPCION CIIU 1'].dropna().unique()),
        años=sorted(df['AÑO'].dropna().unique(), reverse=True),
        años_data=años_data,
        activos_data=activos_data,
        empleos_data=empleos_data,
        municipios_pie=municipios_pie,
        establecimientos_pie=establecimientos_pie
    )


# Ruta para filtrar los datos
@app.route('/filtrar_comercio', methods=['POST'])
def filtrar_comercio():
    municipio = request.form.get('municipio')
    subcategoria = request.form.get('subcategoria')
    año = request.form.get('año')

    filtrado = df.copy()

    if municipio and municipio != "Todos":
        filtrado = filtrado[filtrado['MUNICIPIO'] == municipio]

    if subcategoria and subcategoria != "Todas":
        filtrado = filtrado[filtrado['DESCRIPCION CIIU 1'] == subcategoria]

    if año and año != "Todos":
        filtrado = filtrado[filtrado['AÑO'] == int(año)]

    if filtrado.empty:
        return render_template(
            'comercio.html',
            mensaje="No se encontraron datos para el filtro seleccionado.",
            municipios=sorted(df['MUNICIPIO'].dropna().unique()),
            subcategorias=sorted(df['DESCRIPCION CIIU 1'].dropna().unique()),
            años=sorted(df['AÑO'].dropna().unique(), reverse=True),
            años_data=[],
            activos_data=[],
            empleos_data=[],
            municipios_pie=[],
            establecimientos_pie=[]
        )

    # Recalcular datos para gráficos
    data = filtrado.groupby('AÑO')['TOTAL ACTIVOS'].sum().reset_index()
    años_data = data['AÑO'].apply(int).tolist()            # Convertido a int nativo
    activos_data = data['TOTAL ACTIVOS'].apply(int).tolist()  # Convertido a int nativo

    # Recalcular tendencia de empleo
    filtrado['MES'] = pd.to_datetime(filtrado['FEC INICIO'], errors='coerce').dt.month
    año_max = filtrado['AÑO'].max()
    df_ultimo = filtrado[filtrado['AÑO'] == año_max]
    data_empleo = df_ultimo.groupby('MES')['CANTIDAD DE EMPLEADOS'].sum().reset_index()
    empleos_data = [0] * 12
    for _, row in data_empleo.iterrows():
        empleos_data[int(row['MES']) - 1] = int(row['CANTIDAD DE EMPLEADOS'])

    # Datos para gráfico de pastel
    df_pie = filtrado.groupby('MUNICIPIO')['TOTAL ACTIVOS'].sum().reset_index()
    municipios_pie = df_pie['MUNICIPIO'].tolist()
    establecimientos_pie = df_pie['TOTAL ACTIVOS'].apply(int).tolist()  # Convertido a int nativo

    return render_template(
        'comercio.html',
        municipios=sorted(df['MUNICIPIO'].dropna().unique()),
        subcategorias=sorted(df['DESCRIPCION CIIU 1'].dropna().unique()),
        años=sorted(df['AÑO'].dropna().unique(), reverse=True),
        años_data=años_data,
        activos_data=activos_data,
        empleos_data=empleos_data,
        municipios_pie=municipios_pie,
        establecimientos_pie=establecimientos_pie
    )


@app.route('/turismo', methods=['GET', 'POST'])
def turismo():
    # Copiar el DataFrame original
    filtrado = df.copy()

    # Obtener filtros del formulario (POST)
    municipio = request.form.get('municipio')
    subcategoria = request.form.get('subcategoria')
    año = request.form.get('año')

    # === Aplicar filtros si se envió el formulario ===
    if request.method == 'POST':
        if municipio and municipio != "Todos":
            filtrado = filtrado[filtrado['MUNICIPIO'] == municipio]
        if subcategoria and subcategoria != "Todas":
            filtrado = filtrado[filtrado['DESCRIPCION CIIU 1'] == subcategoria]
        if año and año != "Todos":
            filtrado = filtrado[filtrado['AÑO'] == int(año)]

    # Si no hay datos después del filtro, mostrar mensaje y vaciar gráficas
    if filtrado.empty:
        return render_template(
            'turismo.html',
            mensaje="No se encontraron datos para el filtro seleccionado." if request.method == 'POST' else "",
            municipios=sorted(df['MUNICIPIO'].dropna().unique()),
            subcategorias=sorted(df['DESCRIPCION CIIU 1'].dropna().unique()),
            años=sorted(df['AÑO'].dropna().unique(), reverse=True),
            flujo_mensual=[0]*12,
            radar_labels=[],
            radar_data=[],
            ocupacion_data=[0]*12,
            tendencia_data=[0]*12
        )

    # === Preparar columnas numéricas y mes ===
    filtrado['MES'] = pd.to_datetime(filtrado['FEC INICIO'], errors='coerce').dt.month
    for col in ['CANTIDAD DE ESTABLECIMIENTO', 'TOTAL ACTIVOS', 'CANTIDAD DE EMPLEADOS']:
        if col in filtrado.columns:
            filtrado[col] = pd.to_numeric(filtrado[col], errors='coerce').fillna(0)

    # === Filtrar actividades turísticas ===
    palabras_turismo = [
        'hotel', 'restaurante', 'agencia', 'viaje', 'transporte', 'turismo',
        'hospedaje', 'alojamiento', 'recreación', 'bar', 'comida'
    ]
    filtrado_turismo = filtrado[
        filtrado['DESCRIPCION CIIU 1'].str.contains('|'.join(palabras_turismo), case=False, na=False)
    ]
    if filtrado_turismo.empty:
        filtrado_turismo = filtrado

    # === Flujo mensual ===
    flujo_mensual = (
        filtrado_turismo.groupby('MES')['CANTIDAD DE ESTABLECIMIENTO']
        .sum().reindex(range(1,13), fill_value=0).tolist()
    )

    # === Radar de activos ===
    radar_df = (
        filtrado_turismo.groupby('DESCRIPCION CIIU 1')['TOTAL ACTIVOS']
        .sum().reset_index().sort_values('TOTAL ACTIVOS', ascending=False).head(5)
    )
    total_activos = radar_df['TOTAL ACTIVOS'].sum()
    radar_df['PORCENTAJE'] = (radar_df['TOTAL ACTIVOS'] / total_activos * 100).round(2) if total_activos > 0 else 0
    radar_labels = radar_df['DESCRIPCION CIIU 1'].tolist()
    radar_data = radar_df['PORCENTAJE'].tolist()

    # === Ocupación y tendencia ===
    ocupacion_data = (
        filtrado_turismo.groupby('MES')['CANTIDAD DE EMPLEADOS']
        .sum().reindex(range(1,13), fill_value=0).tolist()
    )
    tendencia_data = pd.Series(ocupacion_data).rolling(3, min_periods=1).mean().round(2).tolist()

    # === Renderizar template ===
    return render_template(
        'turismo.html',
        municipios=sorted(df['MUNICIPIO'].dropna().unique()),
        subcategorias=sorted(df['DESCRIPCION CIIU 1'].dropna().unique()),
        años=sorted(df['AÑO'].dropna().unique(), reverse=True),
        flujo_mensual=flujo_mensual,
        radar_labels=radar_labels,
        radar_data=radar_data,
        ocupacion_data=ocupacion_data,
        tendencia_data=tendencia_data,
        mensaje=""
    )

print(df.columns.tolist())


@app.route('/industria')
def industria():
    filtrado = df.copy()

    # Convertir columnas numéricas
    for col in ['CANTIDAD DE EMPLEADOS', 'CANTIDAD DE ESTABLECIMIENTO', 'TOTAL ACTIVOS']:
        filtrado[col] = pd.to_numeric(filtrado[col], errors='coerce').fillna(0)

    # === Obtener filtros desde la URL ===
    municipio = request.args.get('municipio')
    industria = request.args.get('industria')

    # Aplicar filtros si existen
    if municipio:
        filtrado = filtrado[filtrado['MUNICIPIO'] == municipio]
    if industria:
        filtrado = filtrado[filtrado['DESCRIPCION CIIU 1'] == industria]

    # === Opciones disponibles ===
    municipios = sorted(df['MUNICIPIO'].dropna().unique())
    industrias = sorted(df['DESCRIPCION CIIU 1'].dropna().unique())

    # === 1️⃣ Producción por Municipio ===
    prod_df = (
        filtrado.groupby('MUNICIPIO')['TOTAL ACTIVOS']
        .sum()
        .reset_index()
        .sort_values(by='TOTAL ACTIVOS', ascending=False)
        .head(5)
    )
    prod_labels = prod_df['MUNICIPIO'].tolist()
    prod_data = (prod_df['TOTAL ACTIVOS'] / 1_000_000_000).round(2).tolist()

    # === 2️⃣ Evolución del Empleo Industrial ===
    empleo_df = (
        filtrado.groupby('AÑO')['CANTIDAD DE EMPLEADOS']
        .sum()
        .reset_index()
        .sort_values(by='AÑO')
    )
    empleo_labels = empleo_df['AÑO'].astype(str).tolist()
    empleo_data = empleo_df['CANTIDAD DE EMPLEADOS'].astype(float).tolist()

    # === 3️⃣ Número de Empresas por Sector ===
    empresas_df = (
        filtrado.groupby('DESCRIPCION CIIU 1')['CANTIDAD DE ESTABLECIMIENTO']
        .sum()
        .reset_index()
        .sort_values(by='CANTIDAD DE ESTABLECIMIENTO', ascending=False)
        .head(5)
    )
    empresas_labels = empresas_df['DESCRIPCION CIIU 1'].tolist()
    empresas_data = empresas_df['CANTIDAD DE ESTABLECIMIENTO'].astype(int).tolist()

    # === 4️⃣ Comparativa de Productividad ===
    productividad_df = (
        filtrado.groupby('MUNICIPIO')[['TOTAL ACTIVOS', 'CANTIDAD DE EMPLEADOS']]
        .sum()
        .reset_index()
        .sort_values(by='TOTAL ACTIVOS', ascending=False)
        .head(5)
    )
    prod_municipios = productividad_df['MUNICIPIO'].tolist()
    prod_activos = (productividad_df['TOTAL ACTIVOS'] / 1_000_000_000).round(2).tolist()
    prod_empleo = (productividad_df['CANTIDAD DE EMPLEADOS'] / 10).round(2).tolist()

    return render_template(
        'industria.html',
        municipios=municipios,
        industrias=industrias,
        prod_labels=prod_labels,
        prod_data=prod_data,
        empleo_labels=empleo_labels,
        empleo_data=empleo_data,
        empresas_labels=empresas_labels,
        empresas_data=empresas_data,
        prod_municipios=prod_municipios,
        prod_activos=prod_activos,
        prod_empleo=prod_empleo,
        municipio_actual=municipio,
        industria_actual=industria
    )


if __name__ == '__main__':
    app.run(debug=True)
