import pandas as pd
import numpy as np
import os
from sklearn.linear_model import LinearRegression


class ROIAnalyzer:
    def __init__(self, predictor, X_full):
        self.predictor = predictor
        self.X_full = X_full
        self.base_path = predictor.base_path
        self.output_dir = os.path.join(self.base_path, "roi_tables")
        os.makedirs(self.output_dir, exist_ok=True)

        # Calculate SHAP for full dataset
        self.shap_values = predictor.explainer.shap_values(X_full)
        self.feature_names = X_full.columns.tolist()

    def analyze_all_slopes(self):
        configs = {
            "floorl": {
                "bins": [0, 10, 20, 30, 100],
                "labels": ["1-10", "10-20", "20-30", "30+"],
            },
            "dist_cbd_km": {
                "bins": [0, 5, 10, 500],
                "labels": ["0-5km", "5-10km", "10km+"],
            },
            "dist_mrt_km": {
                "bins": [0, 0.5, 1, 2, 500],
                "labels": ["0-0.5km", "0.5-1km", "1-2km", "2km+"],
            },
            "dist_region_main_malls": {
                "bins": [0, 1, 2, 3, 500],
                "labels": ["0-1km", "1-2km", "2-3km", "3km+"],
            },
            "fh_status": {"mapping": {1: "Freehold", 0: "Leasehold"}},
            "within_1km_top_school": {"mapping": {1: "Top School", 0: "No Top School"}},
            "region": {"is_categorical": True},
        }

        for feature, cfg in configs.items():
            if feature not in self.feature_names:
                continue

            f_idx = self.feature_names.index(feature)
            df = pd.DataFrame(
                {
                    "month": self.X_full["month_index"].values,
                    "shap": self.shap_values[:, f_idx],
                }
            )

            if "bins" in cfg:
                df["category"] = pd.cut(
                    self.X_full[feature], bins=cfg["bins"], labels=cfg["labels"]
                )
            elif "mapping" in cfg:
                df["category"] = self.X_full[feature].map(cfg["mapping"])
            else:
                df["category"] = self.X_full[feature].astype(str)

            report = []
            for cat in df["category"].unique():
                if pd.isna(cat):
                    continue

                subset = df[df["category"] == cat]
                if len(subset) < 10:
                    continue

                model = LinearRegression()
                X_reg = subset[["month"]]
                y_reg = subset["shap"]
                model.fit(X_reg, y_reg)

                report.append(
                    {
                        "Category": cat,
                        "Growth_Slope_PSF_per_Month": round(model.coef_[0], 4),
                        "Intercept": round(model.intercept_, 2),
                        "Sample_Size": len(subset),
                    }
                )

            res_df = pd.DataFrame(report).sort_values(
                "Growth_Slope_PSF_per_Month", ascending=False
            )
            file_path = os.path.join(self.output_dir, f"roi_slope_{feature}.csv")
            res_df.to_csv(file_path, index=False)
            print(f"Processed: {feature}")


if __name__ == "__main__":
    from .data_loader import DataLoader
    from .predictor import PropertyPredictor

    loader = DataLoader()
    raw_df = loader.load_data()
    raw_df = raw_df.dropna()
    X, y = loader.prepare_for_training(raw_df)

    print("Running Predictor")
    predictor = PropertyPredictor()
    print("sss")
    analyzer = ROIAnalyzer(predictor, X)
    print("Running Analyzer")
    analyzer.analyze_all_slopes()
