import os
import pandas as pd
from typing import Tuple, Optional
from backend.app.core.logging import logger

class DataLoader:
    """Loads and standardizes raw dataset files across simulated, laboratory, and field sources."""

    def __init__(self, data_root: str = "ml/data/raw"):
        self.data_root = data_root

    def load_dataset(self, data_type: str = "simulated") -> pd.DataFrame:
        """Loads dataset from designated tier folder (simulated, laboratory, or field)."""
        target_dir = os.path.join(self.data_root, data_type)
        if not os.path.exists(target_dir):
            os.makedirs(target_dir, exist_ok=True)

        files = [f for f in os.listdir(target_dir) if f.endswith(".csv")]
        if not files:
            # Fallback to root sample data if empty
            fallback_path = "data/sample/sample_dataset.csv"
            if os.path.exists(fallback_path):
                logger.info(f"No CSV files found in {target_dir}. Loading sample dataset from {fallback_path}")
                df = pd.read_csv(fallback_path)
                df['data_source'] = data_type.upper()
                return df
            else:
                raise FileNotFoundError(f"No CSV datasets found in {target_dir} or {fallback_path}")

        dfs = []
        for file in files:
            filepath = os.path.join(target_dir, file)
            df = pd.read_csv(filepath)
            df['data_source'] = data_type.upper()
            dfs.append(df)

        combined = pd.concat(dfs, ignore_index=True)
        logger.info(f"Loaded {len(combined)} rows from {len(files)} dataset files in {data_type} tier.")
        return combined

    def load_all_tiers(self) -> pd.DataFrame:
        """Combines all dataset tiers into a single multi-tier dataset with explicit data_source labels."""
        frames = []
        for tier in ['simulated', 'laboratory', 'field']:
            try:
                df = self.load_dataset(tier)
                frames.append(df)
            except Exception as e:
                logger.warning(f"Could not load tier '{tier}': {e}")

        if frames:
            return pd.concat(frames, ignore_index=True)
        else:
            raise RuntimeError("Failed to load any datasets from any tier.")
