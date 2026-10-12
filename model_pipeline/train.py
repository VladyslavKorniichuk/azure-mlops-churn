import os
import urllib.request
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score, accuracy_score
import joblib

# Paths 
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
DATA_PATH = os.path.join(DATA_DIR, "churn.csv")
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.joblib")
DATA_URL = "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"

def download_data_if_not_exists():
    # If dataset is missing, download raw
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    
    if not os.path.exists(DATA_PATH):
        print(f"[*] Pobieranie zbioru danych z {DATA_URL}...")
        urllib.request.urlretrieve(DATA_URL, DATA_PATH)
        print(f"[+] Zbiór danych zapisany w: {DATA_PATH}")
    else:
        print(f"[i] Zbiór danych już istnieje: {DATA_PATH}")

def load_and_preprocess_data():
   # Download and data cleaning
    df = pd.read_csv(DATA_PATH)
    
    # Numeric column cleaning (TotalCharges could consist space ' ')
    df['TotalCharges'] = pd.to_numeric(df['TotalCharges'], errors='coerce')
    df['TotalCharges'] = df['TotalCharges'].fillna(df['MonthlyCharges'])
    
    # Converting variables to binary view
    df['Churn'] = df['Churn'].apply(lambda x: 1 if x == 'Yes' else 0)
    
    # Compact, but a representative set of features for API
    features = [
        'tenure', 'MonthlyCharges', 'TotalCharges',
        'Contract', 'InternetService', 'PaymentMethod'
    ]
    
    X = df[features]
    y = df['Churn']
    
    return X, y

def build_pipeline():
    # MLOps pipeline: Preprocessing + Classifier
    numeric_features = ['tenure', 'MonthlyCharges', 'TotalCharges']
    categorical_features = ['Contract', 'InternetService', 'PaymentMethod']
    
    # Scaling numeric features
    numeric_transformer = StandardScaler()
    
    # Coding of categorical features
    categorical_transformer = OneHotEncoder(handle_unknown='ignore')
    
    # Consolidating column processing
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', numeric_transformer, numeric_features),
            ('cat', categorical_transformer, categorical_features)
        ]
    )
    
    # Pipeline with RandomForest model
    pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('classifier', RandomForestClassifier(
            n_estimators=100, 
            max_depth=6, 
            random_state=42
        ))
    ])
    
    return pipeline

def train():
    print("[*] Rozpoczęcie procesu trenowania modelu...")
    download_data_if_not_exists()
    X, y = load_and_preprocess_data()
    
    # Splitting into training and validation sets
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"[*] Rozmiar zbioru uczącego: {X_train.shape[0]}, testowego: {X_test.shape[0]}")
    
    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)
    
    # Evaluation of results
    y_pred = pipeline.predict(X_test)
    y_pred_proba = pipeline.predict_proba(X_test)[:, 1]
    
    acc = accuracy_score(y_test, y_pred)
    roc_auc = roc_auc_score(y_test, y_pred_proba)
    
    print("\n" + "="*50)
    print("WYNIKI EWALUACJI MODELU (METRYKI)")
    print("="*50)
    print(f"Accuracy: {acc:.4f}")
    print(f"ROC-AUC:  {roc_auc:.4f}\n")
    print("Raport klasyfikacji:")
    print(classification_report(y_test, y_pred))
    print("="*50)
    
    # Saving the model artifact
    joblib.dump(pipeline, MODEL_PATH)
    file_size_mb = os.path.getsize(MODEL_PATH) / (1024 * 1024)
    print(f"[+] Model pomyślnie zserializowany do: {MODEL_PATH}")
    print(f"[+] Rozmiar pliku modelu: {file_size_mb:.2f} MB\n")

if __name__ == "__main__":
    train()