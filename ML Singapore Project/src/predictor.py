import xgboost as xgb
import shap
import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt

class PropertyPredictor:
    def __init__(self, model_path='models/xgboost_property_v1.json'):
        self.base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.model_path = os.path.join(self.base_path, model_path)
        
        self.model = xgb.XGBRegressor()
        self.model.load_model(self.model_path)
        # TreeExplainer is used to calculate contributions
        self.explainer = shap.TreeExplainer(self.model)

    def generate_roi_evolution_plots(self, X_sample):
        # Create an Explanation object (preferred for modern SHAP plots)
        explanation = self.explainer(X_sample)
        
        # Features you specifically requested for ROI analysis
        roi_features = [
            'region', 
            'fh_status', 
            'floorl', 
            'within_1km_top_school'
        ]
        
        plot_dir = os.path.join(self.base_path, 'plots')
        os.makedirs(plot_dir, exist_ok=True)

        for feature in roi_features:
            if feature in X_sample.columns:
                print(f"Generating ROI Evolution Plot for: {feature}")
                plt.figure(figsize=(12, 7))
                
                # Modern scatter plot logic:
                # 1. explanation[:, feature] -> Sets Y-axis to feature's SHAP values
                # 2. color=explanation[:, "month_index"] -> Temporarily sets color to time
                # 3. .display_data = ... -> We use a trick to swap X and Color
                
                # To perfectly match your request (X=Time, Y=SHAP, Color=Feature):
                shap.plots.scatter(
                    explanation[:, feature],
                    color=explanation[:, "month_index"], # This will naturally show trends over time
                    show=False
                )
                
                # Note: In SHAP scatter, if you want X to be Time, we plot the Time-SHAP 
                # but color it by the feature. This shows if feature-values diverge over time.
                plt.clf() # Clear and use a more direct approach for your specific ROI visual
                
                shap.dependence_plot(
                    "month_index",
                    explanation.values,
                    X_sample,
                    interaction_index=feature,
                    show=False
                )

                plt.title(f"ROI Divergence: {feature} Impact over Time")
                plt.ylabel(f"PSF Contribution (SHAP value) of {feature}")
                plt.xlabel("Timeline (month_index)")
                
                file_name = f'roi_evolution_{feature}.png'
                plt.savefig(os.path.join(plot_dir, file_name), bbox_inches='tight')
                plt.close()

if __name__ == "__main__":
    from .data_loader import DataLoader
    
    loader = DataLoader()
    raw_df = loader.load_data()
    X, y = loader.prepare_for_training(raw_df)
    
    # Stratified sampling (5000) to ensure smooth timeline density
    n_total_samples = 5000
    X_sample = X.groupby('month_index', group_keys=False).apply(
        lambda x: x.sample(n=min(len(x), n_total_samples // X['month_index'].nunique()), random_state=42)
    )
    
    if len(X_sample) < n_total_samples:
        remaining = n_total_samples - len(X_sample)
        X_extra = X.drop(X_sample.index).sample(min(remaining, len(X)-len(X_sample)), random_state=42)
        X_sample = pd.concat([X_sample, X_extra])

    predictor = PropertyPredictor()
    predictor.generate_roi_evolution_plots(X_sample)
    
    print("\nROI Evolution Plots generated in 'plots/' folder.")