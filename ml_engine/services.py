from datetime import date
from pathlib import Path
import pickle
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from django.conf import settings


BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "ml_engine" / "expiry_model.pkl"
DATASET_PATH = BASE_DIR / "ml_engine" / "datasets" / "food_shelf_life_dataset_expanded.csv"


def rule_based_category(expiry_date):
    days_left = (expiry_date - date.today()).days
    if days_left <= 0:
        return "Expired"
    if days_left <= 5:
        return "Expiring Soon"
    return "Fresh"


def train_model():
    dataset = pd.read_csv(DATASET_PATH)
    features = dataset[["product_type", "storage_type", "days_since_purchase", "original_shelf_life"]]
    labels = dataset["label"]

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), ["product_type", "storage_type"]),
            ("num", "passthrough", ["days_since_purchase", "original_shelf_life"]),
        ]
    )

    model = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("classifier", RandomForestClassifier(n_estimators=220, random_state=42)),
        ]
    )
    model.fit(features, labels)

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(MODEL_PATH, "wb") as fp:
        pickle.dump(model, fp)


def ml_predict_category(product_type, storage_type, days_since_purchase, original_shelf_life):
    if not MODEL_PATH.exists():
        return None
    try:
        with open(MODEL_PATH, "rb") as fp:
            model = pickle.load(fp)
        sample = pd.DataFrame(
            [
                {
                    "product_type": product_type,
                    "storage_type": storage_type,
                    "days_since_purchase": days_since_purchase,
                    "original_shelf_life": original_shelf_life,
                }
            ]
        )
        return model.predict(sample)[0]
    except Exception:
        return None


def get_average_shelf_life(product_type):
    """Get average shelf life for a product type from the dataset"""
    try:
        dataset = pd.read_csv(DATASET_PATH)
        # Filter by product_type and get unique original_shelf_life values
        shelf_lives = dataset[dataset['product_type'] == product_type]['original_shelf_life'].unique()
        if len(shelf_lives) > 0:
            return int(shelf_lives[0])  # Return the first (should be the same for all)
        return None
    except Exception:
        return None


def get_recipe_suggestions(product_name):
    """Get recipe suggestions for a product using OpenAI API"""
    if not settings.OPENAI_API_KEY:
        return None
    
    try:
        import openai
        openai.api_key = settings.OPENAI_API_KEY
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {
                    "role": "user",
                    "content": f"Suggest 2-3 quick and simple recipes using {product_name}. Be concise, format as a numbered list."
                }
            ],
            max_tokens=200,
            temperature=0.7
        )
        
        return response.choices[0].message.content.strip()
    except Exception:
        return None
