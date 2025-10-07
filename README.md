
# Sistema de Auditoría Automática de Facturas (Prototipo)

**Descripción:**  
Este repositorio contiene un prototipo local (Streamlit) que permite subir facturas en PDF/imagen o Excel, extraer datos básicos (número de factura, fecha, proveedor, monto), aplicar una detección simple de anomalías (IsolationForest) y descargar los resultados en Excel o CSV.

**Características principales del prototipo:**
- Subir archivos PDF, imágenes (JPG/PNG) o archivos Excel (.xlsx/.xls).
- Extracción de texto usando **pdfplumber** + **pytesseract** (OCR para PDFs escaneados/imágenes).
- Procesamiento básico de NLP con **spaCy** (tokenización/normalización) para intentar identificar campos relevantes.
- Detección de anomalías con **scikit-learn** (IsolationForest) sobre montos.
- Exportar resultados a Excel/CSV.

**Requisitos del sistema (sencillo):**
- Python 3.10+.
- Tesseract OCR instalado en el sistema:
  - En Debian/Ubuntu: `sudo apt install tesseract-ocr`
  - En macOS (brew): `brew install tesseract`
- (Opcional) Docker para contenerizar.

**Instalación rápida (virtualenv):**
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

**Archivos principales:**
- `streamlit_app.py` : Interfaz web local con subida de archivos y extracción.
- `processor.py` : Funciones de extracción y detección de anomalías.
- `requirements.txt` : Dependencias Python.
- `Dockerfile` : Imagen base sugerida (requiere instalación de tesseract en la imagen).

**Limitaciones del prototipo:**
- Es un MVP: la extracción de campos se basa en heurísticas y puede requerir ajustes para tus facturas reales.
- Para alta precisión recomiendamos entrenar modelos específicos y mapear los formatos de facturas más comunes.
- Integraciones con QuickBooks/Xero no están implementadas en este prototipo; solo se ofrecen puntos de extensión en `processor.py`.

