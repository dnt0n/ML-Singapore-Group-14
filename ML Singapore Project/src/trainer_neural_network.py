import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import r2_score, root_mean_squared_error
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import os
import joblib
from .data_loader import DataLoader


class ModelTrainer:
    def __init__(self, model_save_path="models/neural_network_property_v1.joblib"):
        self.base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.model_path = os.path.join(self.base_path, model_save_path)

    def train(self, X, y):
        # --- Safety Check: Ensure no NaNs remain before training ---
        X_clean = X.dropna()
        y_clean = y.loc[X_clean.index].dropna()
        X_clean = X_clean.loc[y_clean.index]

        if len(X) != len(X_clean):
            print(f"Safety Check: Removed {len(X) - len(X_clean)} additional NaN rows.")
        # -----------------------------------------------------------

        # 1. Split the clean data into training and testing sets
        X_train, X_test, y_train, y_test = train_test_split(
            X_clean, y_clean, test_size=0.2, random_state=42
        )

        # 2. Identify column types for the preprocessor
        categorical_cols = ["type", "region"]
        # Dynamically find all numerical columns (everything except type and region)
        numeric_cols = [col for col in X_clean.columns if col not in categorical_cols]

        # 3. Setup the Preprocessor
        # Neural Networks strictly require numeric data to be scaled!
        preprocessor = ColumnTransformer(
            transformers=[
                ("num_scaler", StandardScaler(), numeric_cols),
                (
                    "cat_encoder",
                    OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                    categorical_cols,
                ),
            ]
        )

        # 4. Create a Pipeline bundling the preprocessor and the Neural Network
        # hidden_layer_sizes=(100, 50) means two hidden layers with 100 and 50 neurons respectively.
        # max_iter=500 gives the network enough epochs to converge on a solution.
        model_pipeline = Pipeline(
            steps=[
                ("preprocessor", preprocessor),
                (
                    "regressor",
                    MLPRegressor(
                        hidden_layer_sizes=(100, 50),
                        activation="relu",
                        solver="adam",
                        max_iter=800,
                        random_state=42,
                        verbose=True,  # Prints progress during training
                    ),
                ),
            ]
        )

        # 5. Train the model
        print("Training Neural Network model...")
        model_pipeline.fit(X_train, y_train)

        # 6. Evaluate the model using the test set
        y_pred = model_pipeline.predict(X_test)
        r2 = r2_score(y_test, y_pred)
        rmse = root_mean_squared_error(y_test, y_pred)

        print(f"\n--- Model Evaluation ---")
        print(f"R² Score: {r2:.4f}")
        print(f"RMSE: ${rmse:.2f} PSF")

        # 7. Save the trained pipeline
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump(model_pipeline, self.model_path)
        print(f"\nNeural Network pipeline saved to: {self.model_path}")

        return model_pipeline, (X_test, y_test)


if __name__ == "__main__":
    loader = DataLoader()
    raw_df = loader.load_data()

    # Remove rows with NaN values
    initial_rows = len(raw_df)
    raw_df = raw_df.dropna()
    dropped_rows = initial_rows - len(raw_df)
    print(f"Data Cleaning: Dropped {dropped_rows} rows containing NaN values.")

    X, y = loader.prepare_for_training(raw_df)

    trainer = ModelTrainer()
    trainer.train(X, y)
