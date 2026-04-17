import pandas as pd
import numpy as np
import os

class DataLoader:
    def __init__(self, file_name='residential_transactions_final.xlsx'):
        self.base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.file_path = os.path.join(self.base_path, file_name)
        self.cat_features = [
            'type', 'district', 'region', 'floorl', 
            'fh_status', 'within_1km_top_school', 'lease_below_70'
        ]
        self.target = 'psf'
        
        self.cols_to_drop = [
            'project', 
            'price',
            'psf_tier',
            'lease_age_at_purchase',
            'project_target_encoded',
            'yearfrom',
            'dist_top_school_km',
            'project_avg_psf'
        ]

    def load_data(self):
        df = pd.read_excel(self.file_path)
        df = df.drop(columns=self.cols_to_drop, errors='ignore')
        df = df.replace(['N.A.', 'not applicable', 'n.a.', ' ', 'NAN', 'NaN'], np.nan)
        
        num_cols = df.select_dtypes(exclude=['object', 'category']).columns
        for col in num_cols:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        return df

    def prepare_for_training(self, df):
        df_final = df.copy()
        
        df_final['month_index'] = (df_final['year'] - df_final['year'].min()) * 12 + (df_final['month'] - 1)
        df_final['month_sin'] = np.sin(2 * np.pi * df_final['month'] / 12)
        df_final['month_cos'] = np.cos(2 * np.pi * df_final['month'] / 12)
        
        df_final = df_final.drop(columns=['month', 'year'])
        
        for col in self.cat_features:
            if col in df_final.columns:
                df_final[col] = df_final[col].astype('category')
        
        df_final = df_final.dropna(subset=[self.target])
        
        X = df_final.drop(columns=[self.target])
        y = df_final[self.target]
        
        return X, y