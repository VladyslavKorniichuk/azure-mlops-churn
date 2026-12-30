import os
import urllib.request
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
DATA_PATH = os.path.join(DATA_DIR, "churn.csv")
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.joblib")
DATA_URL = "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"


def download_data():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(DATA_PATH):
        print(f"[*] Downloading dataset from {DATA_URL}...")
        urllib.request.urlretrieve(DATA_URL, DATA_PATH)
        print(f"[+] Dataset saved to: {DATA_PATH}")
    else:
        print(f"[i] Using local dataset: {DATA_PATH}")


def load_data():
    df = pd.read_csv(DATA_PATH)

    # TotalCharges contains blank spaces for new customers, coerce to NaN and fill
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    df["TotalCharges"] = df["TotalCharges"].fillna(df["MonthlyCharges"])
    df["Churn"] = df["Churn"].map({"Yes": 1, "No": 0})

    features = [
        "tenure", "MonthlyCharges", "TotalCharges",
        "Contract", "InternetService", "PaymentMethod"
    ]
    return df[features], df["Churn"]


def build_pipeline(classifier):
    numeric_features = ["tenure", "MonthlyCharges", "TotalCharges"]
    categorical_features = ["Contract", "InternetService", "PaymentMethod"]

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numeric_features),
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
        ]
    )

    return Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("classifier", classifier),
    ])


def train():
    print("[*] Starting ML training and model selection pipeline...")
    download_data()
    X, y = load_data()

    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"[*] Train samples: {len(X_train)}, Test samples: {len(X_test)}\n")

    models = {
        "LogisticRegression": LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42),
        "RandomForest": RandomForestClassifier(n_estimators=100, max_depth=6, class_weight="balanced", random_state=42),
        "GradientBoosting": GradientBoostingClassifier(n_estimators=100, learning_rate=0.05, max_depth=3, random_state=42),
    }

    best_model = None
    best_name = ""
    best_roc_auc = 0.0
    best_y_pred = None

    print("=" * 62)
    print(f"{'Model':<22} {'Accuracy':>10} {'F1-Score':>10} {'ROC-AUC':>10}")
    print("-" * 62)

    for name, clf in models.items():
        pipeline = build_pipeline(clf)
        pipeline.fit(X_train, y_train)

        y_pred = pipeline.predict(X_test)
        y_proba = pipeline.predict_proba(X_test)[:, 1]

        acc = accuracy_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        roc_auc = roc_auc_score(y_test, y_proba)

        print(f"{name:<22} {acc:>10.4f} {f1:>10.4f} {roc_auc:>10.4f}")

        # Select the best model by ROC-AUC
        if roc_auc > best_roc_auc:
            best_roc_auc = roc_auc
            best_model = pipeline
            best_name = name
            best_y_pred = y_pred

    print("=" * 62)
    print(f"\n[+] Best model selected: {best_name} (ROC-AUC: {best_roc_auc:.4f})\n")
    print("Classification report (The Best Model):")
    print(classification_report(y_test, best_y_pred))

    joblib.dump(best_model, MODEL_PATH)
    size_mb = os.path.getsize(MODEL_PATH) / (1024 * 1024)
    print(f"[+] Model serialized to: {MODEL_PATH}")
    print(f"[+] Artifact size: {size_mb:.2f} MB")


if __name__ == "__main__":
    train()