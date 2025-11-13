import pdfplumber
import re
import pandas as pd
import numpy as np
from app.model import model

# 1️⃣ Récupération liste exacte des features pour la prédiction
try:
    MODEL_FEATURES = list(model.feature_names_in_)
except AttributeError:
    try:
        MODEL_FEATURES = list(model.named_steps['model'].feature_names_in_)
    except:
        raise ValueError("Impossible de détecter les features du modèle.")

# 2️⃣ Synonymes pour détecter les features du modèle
SYNONYMS = {
    "Hemoglobine": ["Hémoglobine", "Hb", "Hemoglobine", "Hémoglobinémie"],
    "Hematocrite": ["Hématocrite", "Ht", "Hematocrite"],
    "GR": ["Globules rouges", "GR", "Érythrocytes"],
    "GB": ["Globules blancs", "Leucocytes", "GB", "Globules_Blancs"],
    "Plaquettes": ["Plaquettes", "PLT", "Plaquette"],
    "Glycemie": ["Glycémie", "Glycemie", "Glycémie à jeun", "Sucre sanguin"],
    "ASAT": ["ASAT", "TGO"],
    "ALAT": ["ALAT", "TGP"],
    "Bilirubine": ["Bilirubine", "Bilirubine totale"],
    "CRP": ["CRP", "Protéine C-Réactive", "C-Reactive Protein"],
    "Troponine": ["Troponine", "Troponin"],
    "BNP": ["BNP", "Peptide natriurétique"],
    "D_dimeres": ["D-dimères", "D_dimeres", "D-Dimer"],
    "Fibrinogene": ["Fibrinogène", "Fibrinogene"],
    "Creatinine": ["Créatinine", "Creatinine"],
    "Uree": ["Urée", "Uree", "Urea"],
    "LDH": ["LDH", "Lactate déshydrogénase"],
    "CK": ["CK", "Créatine kinase", "Creatine Kinase"]
}

# 3️⃣ Génération auto des patterns regex pour le modèle
PATTERNS = {}
for param in MODEL_FEATURES:
    names = SYNONYMS.get(param, [param])
    regex_parts = [re.escape(name) for name in names]
    regex_pattern = r"(?:{})\s*.*?([\d.,]+)".format("|".join(regex_parts))
    PATTERNS[param] = regex_pattern

# 4️⃣ Extraction depuis PDF : tous les params + features pour prédiction
def extract_features_from_pdf(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

    # Extraction des features pour le modèle (avec NaN pour manquants)
    model_features = {col: np.nan for col in MODEL_FEATURES}
    for param, pattern in PATTERNS.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            try:
                val = float(match.group(1).replace(",", "."))
                model_features[param] = val
            except:
                pass
    model_df = pd.DataFrame([model_features])

    # Extraction de TOUS les paramètres (ordre préservé, avec valeur et unité)
    all_params = []
    for match in re.finditer(r"^(.+?)\s+([\d.,]+)\s+([^\s]+)\s+(.*)$", text, re.MULTILINE):
        name = match.group(1).strip()
        if ':' in name or not re.match(r'[A-Za-zÀ-ÿ]', name, re.I):  # Ignorer infos patient ou lignes invalides
            continue
        value_str = match.group(2).replace(',', '.')
        try:
            value = float(value_str)
        except ValueError:
            value = value_str
        unit = match.group(3).strip()
        all_params.append((name, value, unit))

    return model_df, all_params

# 5️⃣ Prédiction
def predict_score(pdf_path):
    model_df, all_params = extract_features_from_pdf(pdf_path)
    score = model.predict(model_df)[0]
    return float(score), all_params