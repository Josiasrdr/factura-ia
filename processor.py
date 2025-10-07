
import io, re
import pandas as pd
import pdfplumber
from PIL import Image
import pytesseract
from sklearn.ensemble import IsolationForest
import spacy

nlp = spacy.blank("es")

# Heurística simple para extraer campos desde texto plano
def extract_fields_from_text(text):
    # Buscamos número de factura, fecha, monto y proveedor con heurísticas simples
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    text_lower = text.lower()
    invoice_no = ""
    date = ""
    amount = ""
    supplier = ""

    # número factura (buscar keywords)
    for l in lines:
        if re.search(r"ord(en)?\s*[:#]|factura\s*[:#]|nro\.?\s*[:#]|invoice\s*[:#]", l.lower()):
            invoice_no = l
            break
    # fecha (buscar formatos de fecha)
    m = re.search(r"(\d{2}[\-/]\d{2}[\-/]\d{2,4})|(\d{4}[\-/]\d{2}[\-/]\d{2})", text)
    if m:
        date = m.group(0)
    # montos (buscar líneas con $ o cifras)
    amounts = re.findall(r"\d+[\.,]?\d{0,2}", text.replace(',', '.'))
    if amounts:
        # tomamos la cifra mayor como monto de la factura (heurística)
        nums = [float(a) for a in amounts if re.match(r"^\d+[\.]?\d*$", a)]
        if nums:
            amount = max(nums)
    # proveedor: primera línea o línea con "Proveedor" keyword
    for l in lines[:8]:
        if "proveedor" in l.lower() or "supplier" in l.lower():
            supplier = l
            break
    if not supplier and lines:
        supplier = lines[0]

    return {
        "invoice_no": str(invoice_no),
        "date": str(date),
        "amount": amount,
        "supplier": str(supplier),
        "raw_text": text
    }

def ocr_pdf(file_stream):
    text = ""
    with pdfplumber.open(file_stream) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text += page_text + "\n"
            # si no hay texto, intentar imagen OCR con PIL
            if not page_text or len(page_text.strip()) < 10:
                try:
                    im = page.to_image(resolution=200).original
                    text += pytesseract.image_to_string(im, lang='spa') + "\n"
                except Exception:
                    pass
    return text

def ocr_image(file_stream):
    img = Image.open(file_stream).convert('RGB')
    return pytesseract.image_to_string(img, lang='spa')

def process_file(uploaded_file):
    filename = uploaded_file.name.lower()
    if filename.endswith('.pdf'):
        text = ocr_pdf(uploaded_file)
    elif filename.endswith(('.png', '.jpg', '.jpeg', '.tiff')):
        uploaded_file.seek(0)
        text = ocr_image(uploaded_file)
    elif filename.endswith(('.xls', '.xlsx', '.csv')):
        uploaded_file.seek(0)
        try:
            df = pd.read_excel(uploaded_file) if filename.endswith(('.xls','.xlsx')) else pd.read_csv(uploaded_file)
            # Convertir filas a registros simples
            records = []
            for _, row in df.iterrows():
                records.append({
                    "invoice_no": row.get('invoice_no') or row.get('nro') or '',
                    "date": row.get('date') or row.get('fecha') or '',
                    "amount": row.get('amount') or row.get('monto') or 0,
                    "supplier": row.get('supplier') or row.get('proveedor') or '',
                    "raw_text": str(row.to_dict())
                })
            return pd.DataFrame(records)
        except Exception as e:
            return pd.DataFrame([{"error": str(e)}])
    else:
        text = uploaded_file.read().decode(errors='ignore')

    fields = extract_fields_from_text(text)
    df = pd.DataFrame([fields])
    return df

def detect_anomalies(df, amount_col='amount'):
    df2 = df.copy()
    try:
        nums = df2[amount_col].fillna(0).astype(float)
        if len(nums) >= 5:
            iso = IsolationForest(contamination=0.05, random_state=42)
            preds = iso.fit_predict(nums.values.reshape(-1,1))
            df2['anomaly'] = preds == -1
        else:
            df2['anomaly'] = False
    except Exception:
        df2['anomaly'] = False
    return df2
