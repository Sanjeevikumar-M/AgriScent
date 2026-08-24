import os
import json
import joblib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.decomposition import PCA
from ml.src.data_loader import DataLoader
from backend.app.ml.feature_extraction import FeatureExtractor
from backend.app.core.logging import logger

def evaluate_production_model():
    """Evaluates active production model and exports report artifacts & PCA plots."""
    logger.info("Running AgriScent ML Evaluation Suite...")

    prod_dir = "ml/models/production"
    model_path = os.path.join(prod_dir, "model.joblib")
    scaler_path = os.path.join(prod_dir, "scaler.joblib")
    meta_path = os.path.join(prod_dir, "metadata.json")

    if not os.path.exists(model_path):
        from ml.src.train import train_and_register_models
        train_and_register_models()

    model = joblib.load(model_path)
    scaler = joblib.load(scaler_path)
    with open(meta_path, 'r') as f:
        meta = json.load(f)

    loader = DataLoader()
    raw_df = loader.load_dataset("simulated")
    y = raw_df['condition'].astype(str)

    extractor = FeatureExtractor()
    X_df = extractor.extract_from_dataframe(raw_df)
    X_scaled = scaler.transform(X_df)

    y_pred = model.predict(X_scaled)
    report_dict = classification_report(y, y_pred, output_dict=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    reports_dir = "ml/reports"
    os.makedirs(reports_dir, exist_ok=True)

    # 1. Save Report JSON
    eval_summary = {
        "evaluation_timestamp": timestamp,
        "model_id": meta.get("model_id"),
        "algorithm": meta.get("algorithm"),
        "overall_accuracy": report_dict.get("accuracy"),
        "per_class_metrics": {k: v for k, v in report_dict.items() if k not in ['accuracy', 'macro avg', 'weighted avg']}
    }

    report_json_path = os.path.join(reports_dir, f"evaluation_report_{timestamp}.json")
    with open(report_json_path, 'w') as f:
        json.dump(eval_summary, f, indent=2)

    # 2. Generate Confusion Matrix Plot
    cm = confusion_matrix(y, y_pred, labels=model.classes_)
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=model.classes_, yticklabels=model.classes_)
    plt.title(f"AgriScent Confusion Matrix - {meta.get('algorithm')}")
    plt.xlabel("Predicted Condition")
    plt.ylabel("Actual Condition")
    plt.tight_layout()
    plt.savefig(os.path.join(reports_dir, f"confusion_matrix_{timestamp}.png"))
    plt.close()

    # 3. PCA Visualization of VOC Feature Space
    pca = PCA(n_components=2)
    X_pca = pca.fit_transform(X_scaled)
    pca_df = pd.DataFrame(X_pca, columns=['PC1', 'PC2'])
    pca_df['condition'] = y.values

    plt.figure(figsize=(9, 7))
    sns.scatterplot(data=pca_df, x='PC1', y='PC2', hue='condition', style='condition', s=80, alpha=0.8)
    plt.title(f"AgriScent Sensor Feature Space PCA Projection (Explained Var: {sum(pca.explained_variance_ratio_):.2%})")
    plt.xlabel(f"PC1 ({pca.explained_variance_ratio_[0]:.1%} var)")
    plt.ylabel(f"PC2 ({pca.explained_variance_ratio_[1]:.1%} var)")
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(reports_dir, f"pca_feature_space_{timestamp}.png"))
    plt.close()

    logger.info(f"Evaluation complete. Reports saved to {reports_dir}/")
    print(f"[OK] Evaluation Report saved to: {report_json_path}")
    print(f"[ACC] Accuracy: {report_dict['accuracy']:.4f}")

if __name__ == "__main__":
    evaluate_production_model()
