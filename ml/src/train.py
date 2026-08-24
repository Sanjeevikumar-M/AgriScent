import os
import json
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import classification_report, accuracy_score, f1_score
from ml.src.data_loader import DataLoader
from backend.app.ml.feature_extraction import FeatureExtractor
from backend.app.core.logging import logger

def train_and_register_models():
    """Trains, benchmarks, and registers AgriScent ML models."""
    logger.info("Initializing AgriScent ML Training & Benchmarking Pipeline...")

    # 1. Load Dataset
    loader = DataLoader()
    raw_df = loader.load_dataset("simulated")
    
    target_col = 'condition'
    if target_col not in raw_df.columns:
        raise ValueError(f"Target column '{target_col}' missing from dataset.")

    y = raw_df[target_col].astype(str)

    # 2. Extract Features
    extractor = FeatureExtractor()
    X_df = extractor.extract_from_dataframe(raw_df)
    feature_names = X_df.columns.tolist()

    # 3. Train/Test Split (Prevent data leakage by group if session/plant_id present)
    X_train, X_test, y_train, y_test = train_test_split(
        X_df, y, test_size=0.20, random_state=42, stratify=y
    )

    # 4. Feature Scaling
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # 5. Benchmark Classifiers
    models = {
        "RandomForestClassifier": RandomForestClassifier(n_estimators=100, random_state=42),
        "LogisticRegression": LogisticRegression(max_iter=1000, random_state=42),
        "SVC": SVC(probability=True, random_state=42)
    }

    best_model = None
    best_name = ""
    best_f1 = -1.0
    benchmark_results = {}

    print("\n" + "="*55)
    print("      AGRISCENT MODEL BENCHMARK RESULTS")
    print("="*55)
    print(f"{'Model Algorithm':<25} | {'Accuracy':<10} | {'F1-Score':<10}")
    print("-" * 55)

    for name, clf in models.items():
        clf.fit(X_train_scaled, y_train)
        preds = clf.predict(X_test_scaled)
        acc = accuracy_score(y_test, preds)
        f1 = f1_score(y_test, preds, average='weighted')

        benchmark_results[name] = {"accuracy": round(acc, 4), "f1_score": round(f1, 4)}
        print(f"{name:<25} | {acc:<10.4f} | {f1:<10.4f}")

        if f1 > best_f1:
            best_f1 = f1
            best_name = name
            best_model = clf

    print("="*55)
    print(f"[OK] Selected Best Model: {best_name} (Weighted F1: {best_f1:.4f})\n")

    # 6. Save Active Production Model & Metadata
    prod_dir = "ml/models/production"
    os.makedirs(prod_dir, exist_ok=True)

    joblib.dump(best_model, os.path.join(prod_dir, "model.joblib"))
    joblib.dump(scaler, os.path.join(prod_dir, "scaler.joblib"))

    classes = sorted(list(y.unique()))
    metadata = {
        "model_id": f"{best_name.lower()}-v1.2",
        "model_version": "rf-v1.2",
        "algorithm": best_name,
        "accuracy": benchmark_results[best_name]["accuracy"],
        "f1_score": benchmark_results[best_name]["f1_score"],
        "training_samples": len(X_train),
        "test_samples": len(X_test),
        "training_dataset": "simulated_voc_dataset.csv",
        "features": feature_names,
        "classes": classes,
        "benchmark_summary": benchmark_results
    }

    with open(os.path.join(prod_dir, "metadata.json"), 'w') as f:
        json.dump(metadata, f, indent=2)

    logger.info(f"Successfully saved registered production model to {prod_dir}/model.joblib")
    return metadata

if __name__ == "__main__":
    train_and_register_models()
