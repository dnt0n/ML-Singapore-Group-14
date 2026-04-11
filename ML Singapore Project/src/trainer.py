import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, root_mean_squared_error
import os
from .data_loader import DataLoader

class ModelTrainer:
    def __init__(self, model_save_path='models/xgboost_property_v1.json'):
        self.base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.model_path = os.path.join(self.base_path, model_save_path)

    def train(self, X, y):
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        params = {
            'n_estimators': 1000,
            'max_depth': 7,
            'learning_rate': 0.05,
            'tree_method': 'hist',
            'enable_categorical': True,
            'n_jobs': -1,
            'random_state': 42,
            'reg_lambda': 10
        }

        model = xgb.XGBRegressor(**params)

        model.fit(
            X_train, y_train,
            eval_set=[(X_test, y_test)],
            verbose=100
        )

        y_pred = model.predict(X_test)
        r2 = r2_score(y_test, y_pred)
        rmse = root_mean_squared_error(y_test, y_pred)
        
        print(f"\n--- Model Evaluation ---")
        print(f"R² Score: {r2:.4f}")
        print(f"RMSE: ${rmse:.2f} PSF")

        model.save_model(self.model_path)
        print(f"\nModel saved to: {self.model_path}")

        return model, (X_test, y_test)

if __name__ == "__main__":
    loader = DataLoader()
    raw_df = loader.load_data()
    X, y = loader.prepare_for_training(raw_df)
    
    trainer = ModelTrainer()
    trainer.train(X, y)