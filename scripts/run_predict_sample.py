import sys
from pathlib import Path
# Ensure project root is on sys.path so 'backend' package can be imported
proj_root = str(Path(__file__).resolve().parents[1])
if proj_root not in sys.path:
    sys.path.insert(0, proj_root)

from backend.model.decision_tree_model import predict_single

sample = {
    "age": 50,
    "pulse_rate": 80,
    "systolic_bp": 135,
    "diastolic_bp": 87,
    "glucose": 17.04,
    "height": 1.68,
    "weight": 67.8,
    "bmi": 24.13,
    "gender": "Male",
    "family_diabetes": 0,
    "hypertensive": 0,
    "family_hypertension": 0,
    "cardiovascular_disease": 0,
    "stroke": 0,
}

if __name__ == '__main__':
    try:
        out = predict_single(sample)
        print("PREDICTION:")
        print(out)
    except Exception as e:
        import traceback
        print("ERROR during prediction:")
        traceback.print_exc()
