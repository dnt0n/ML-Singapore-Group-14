import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, root_mean_squared_error
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import os
import joblib
from .data_loader import DataLoader


class ModelTrainer:
    def __init__(self, model_save_path="models/linear_regression_property_v1.joblib"):
        self.base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.model_path = os.path.join(self.base_path, model_save_path)

    def train(self, X, y):
        # --- Safety Check: Ensure no NaNs remain before training ---
        X_clean = X.dropna()
        y_clean = y.loc[X_clean.index].dropna()
        X_clean = X_clean.loc[y_clean.index]

        if len(X) != len(X_clean):
            print(len(X))
            print(
                f"Safety Check: Removed {len(X) - len(X_clean)} additional NaN rows during training."
            )
        # -----------------------------------------------------------

        # 1. Split the clean data into training and testing sets
        X_train, X_test, y_train, y_test = train_test_split(
            X_clean, y_clean, test_size=0.2, random_state=42
        )

        # 2. Setup the One-Hot Encoder and Column Transformer
        categorical_cols = ["type", "region"]

        # We use handle_unknown='ignore' so that if the model sees a brand new 'type'
        # in the future that it didn't see during training, it won't crash.
        preprocessor = ColumnTransformer(
            transformers=[
                (
                    "cat_encoder",
                    OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                    categorical_cols,
                )
            ],
            remainder="passthrough",  # 'passthrough' tells it to leave all other columns alone
        )

        # 3. Create a Pipeline bundling the encoder and the model together
        model_pipeline = Pipeline(
            steps=[("preprocessor", preprocessor), ("regressor", LinearRegression())]
        )

        # 4. Train the model
        # The pipeline automatically encodes X_train before passing it to the Linear Regression model
        print("Training Linear Regression model with One-Hot Encoding...")
        model_pipeline.fit(X_train, y_train)

        # 5. Evaluate the model using the test set
        # The pipeline automatically encodes X_test before predicting!
        y_pred = model_pipeline.predict(X_test)
        r2 = r2_score(y_test, y_pred)
        rmse = root_mean_squared_error(y_test, y_pred)

        print(f"\n--- Model Evaluation ---")
        print(f"R² Score: {r2:.4f}")
        print(f"RMSE: ${rmse:.2f} PSF")

        # 6. Save the trained pipeline (which includes both the encoder and the model)
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump(model_pipeline, self.model_path)
        print(f"\nModel and Encoder pipeline saved to: {self.model_path}")

        return model_pipeline, (X_test, y_test)


if __name__ == "__main__":
    loader = DataLoader()
    raw_df = loader.load_data()

    # # Remove rows with NaN values
    # initial_rows = len(raw_df)
    # raw_df = raw_df.dropna()
    # dropped_rows = initial_rows - len(raw_df)
    # print(f"Data Cleaning: Dropped {dropped_rows} rows containing NaN values.")

    X, y = loader.prepare_for_training(raw_df)

    trainer = ModelTrainer()
    trainer.train(X, y)
