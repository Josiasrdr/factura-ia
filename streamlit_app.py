
import streamlit as st
import pandas as pd
from processor import process_file, detect_anomalies
import io

st.set_page_config(page_title='Auditoría Automática de Facturas - Prototipo', layout='wide')
st.title("Sistema de Auditoría Automática de Facturas (Prototipo)")

st.markdown("""Sube tus facturas (PDF/imagen/Excel). El sistema intentará extraer campos básicos y detectar anomalías en montos.""")

uploaded = st.file_uploader("Sube un archivo (PDF, JPG, PNG, XLSX, CSV)", type=['pdf','png','jpg','jpeg','tiff','xlsx','xls','csv'])

if uploaded is not None:
    with st.spinner('Procesando...'):
        df = process_file(uploaded)
        df = detect_anomalies(df, amount_col='amount' if 'amount' in df.columns else df.columns[0])

    st.success('Procesamiento completado')
    st.dataframe(df)

    # Descargar resultados
    to_download = df.copy()
    # Excel
    buffer = io.BytesIO()
    to_download.to_excel(buffer, index=False)
    buffer.seek(0)
    st.download_button('Descargar resultados (Excel)', data=buffer, file_name='resultados_facturas.xlsx', mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

    # CSV
    csv_buf = to_download.to_csv(index=False).encode('utf-8')
    st.download_button('Descargar resultados (CSV)', data=csv_buf, file_name='resultados_facturas.csv', mime='text/csv')

    st.markdown('### Texto extraído (preview)')
    if 'raw_text' in df.columns:
        st.text_area('Raw text', value='\n\n'.join(df['raw_text'].astype(str).tolist()), height=300)

st.sidebar.markdown("""### Notas técnicas\n- Requiere Tesseract OCR instalado en el sistema.\n- Ajusta las heurísticas en processor.py para tus formatos de factura.""")
