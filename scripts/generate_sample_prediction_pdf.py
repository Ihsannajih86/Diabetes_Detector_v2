from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from pathlib import Path

def make_pdf(output_path, data):
    c = canvas.Canvas(str(output_path), pagesize=A4)
    width, height = A4
    margin_x = 2 * cm
    y = height - 2 * cm

    c.setFont("Helvetica-Bold", 16)
    c.drawString(margin_x, y, "Sample Laporan Prediksi Diabetes")
    y -= 1.2 * cm

    c.setFont("Helvetica-Bold", 12)
    c.drawString(margin_x, y, "Data Pasien:")
    y -= 0.7 * cm
    c.setFont("Helvetica", 10)
    for k, v in data.items():
        if y < 3 * cm:
            c.showPage()
            y = height - 2 * cm
            c.setFont("Helvetica", 10)
        c.drawString(margin_x, y, f"{k}: {v}")
        y -= 0.5 * cm

    c.setFont("Helvetica-Bold", 12)
    c.drawString(margin_x, y, "Hasil Prediksi:")
    y -= 0.7 * cm
    c.setFont("Helvetica", 10)
    c.drawString(margin_x, y, f"Prediction: {data.get('prediction', 'N/A')}")
    y -= 0.5 * cm
    c.drawString(margin_x, y, f"Probability: {data.get('probability', 'N/A')}")
    y -= 1.0 * cm

    c.setFont("Helvetica-Oblique", 8)
    c.drawString(margin_x, 1.5 * cm, "Contoh laporan — bukan diagnosis medis.")
    c.save()

if __name__ == '__main__':
    sample = {
        'age': 50,
        'gender': 'Male',
        'pulse_rate': 80,
        'systolic_bp': 135,
        'diastolic_bp': 87,
        'glucose': 17.04,
        'height': 1.68,
        'weight': 67.8,
        'bmi': 24.13,
        'family_diabetes': 0,
        'hypertensive': 0,
        'family_hypertension': 0,
        'cardiovascular_disease': 0,
        'stroke': 0,
        'prediction': 1,
        'probability': '56.21%'
    }
    out = Path(__file__).resolve().parents[1] / 'sample_prediction.pdf'
    make_pdf(out, sample)
    print(f"Generated sample PDF at: {out}")