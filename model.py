import joblib

MODEL_PATH = "best_xgboost_regressor_model_v2.pkl"

def load_model():
    model = joblib.load(MODEL_PATH)
    return model

model = load_model()