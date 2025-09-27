import pandas as pd
import numpy as np
import joblib
import os
from datetime import datetime
from django.conf import settings
from supabase import create_client, Client

class FuturePredictionService:
    def __init__(self):
        self.supabase = create_client(settings.SUPABASE_URL, settings.SUPABASE_ANON_KEY)
        self.model_loaded = False
        self.model = None
        self.features = None
        self.item_map = None
        self.item_map_df = None
        
    def load_model(self):
        """Load the trained XGBoost model"""
        try:
            # Try to load model from local file first
            model_path = os.path.join(os.path.dirname(__file__), 'item_price_model_simple.joblib')
            if os.path.exists(model_path):
                bundle = joblib.load(model_path)
                self.model = bundle['model']
                self.features = bundle['features']
                self.item_map_df = bundle['item_map']
                self.item_map = dict(zip(self.item_map_df['item_id'], self.item_map_df['item_code']))
                self.model_loaded = True
                print("Model loaded from local file")
                return True
            else:
                print("Model file not found locally")
                return False
        except Exception as e:
            print(f"Error loading model: {e}")
            return False
    
    def load_data_from_supabase(self):
        """Load future prediction data from Supabase"""
        try:
            response = self.supabase.table('future_prediction').select('*').execute()
            self.df = pd.DataFrame(response.data)
            
            # Parse timestamp
            self.df['timestamp'] = pd.to_datetime(self.df['timestamp'], dayfirst=True, errors='coerce')
            
            # Clean data
            self.df = self.df.dropna(subset=['item_id', 'timestamp', 'price']).copy()
            self.df['price'] = pd.to_numeric(self.df['price'], errors='coerce')
            self.df = self.df.dropna(subset=['price']).copy()
            
            # Sort by item_id and timestamp
            self.df = self.df.sort_values(['item_id', 'timestamp']).reset_index(drop=True)
            
            print(f"Loaded {len(self.df)} rows from future_prediction table")
            return True
        except Exception as e:
            print(f"Error loading data from Supabase: {e}")
            return False
    
    def prepare_model_data(self):
        """Prepare data for model training if model not loaded"""
        if self.model_loaded:
            return True
            
        try:
            if not hasattr(self, 'df'):
                if not self.load_data_from_supabase():
                    return False
            
            # Encode item_id -> integer code
            self.df['item_code'] = self.df['item_id'].astype('category').cat.codes
            self.item_map_df = self.df[['item_id', 'item_code']].drop_duplicates().reset_index(drop=True)
            self.item_map = dict(zip(self.item_map_df['item_id'], self.item_map_df['item_code']))
            
            # Date features
            self.df['day'] = self.df['timestamp'].dt.day
            self.df['month'] = self.df['timestamp'].dt.month
            self.df['year'] = self.df['timestamp'].dt.year
            self.df['dayofweek'] = self.df['timestamp'].dt.dayofweek
            
            # Target = next observed price for each item
            self.df['target'] = self.df.groupby('item_id')['price'].shift(-1)
            
            # Training rows: drop rows where target is missing
            train_df = self.df.dropna(subset=['target']).reset_index(drop=True)
            
            # Train model
            from sklearn.model_selection import train_test_split
            from sklearn.metrics import mean_squared_error, r2_score
            from math import sqrt
            from xgboost import XGBRegressor
            
            feature_cols = ['item_code', 'day', 'month', 'year', 'dayofweek', 'price']
            X = train_df[feature_cols]
            y = train_df['target']
            
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42)
            
            self.model = XGBRegressor(n_estimators=200, learning_rate=0.05, max_depth=6, random_state=42, n_jobs=-1)
            self.model.fit(X_train, y_train)
            
            y_pred = self.model.predict(X_test)
            rmse = sqrt(mean_squared_error(y_test, y_pred))
            r2 = r2_score(y_test, y_pred)
            
            self.features = feature_cols
            self.model_loaded = True
            
            print(f"Model trained - RMSE: {rmse:.4f}, R2: {r2:.4f}")
            return True
            
        except Exception as e:
            print(f"Error preparing model data: {e}")
            return False
    
    def predict_for_item_on_date(self, item_id, target_date_str):
        """Return dict with last_price, predicted_price, recommendation or error."""
        try:
            if not self.model_loaded:
                if not self.prepare_model_data():
                    return {"error": "model_not_available"}
            
            target_date = pd.to_datetime(target_date_str, dayfirst=True, errors='coerce')
            if pd.isna(target_date):
                return {"error": "bad_date_format"}
            
            if item_id not in self.item_map:
                return {"error": "item_not_found"}
            
            # Get item history
            item_hist = self.df[self.df['item_id'] == item_id].sort_values('timestamp')
            if item_hist.empty:
                return {"error": "no_history"}
            
            # Get last price
            last_price = float(item_hist['price'].iloc[-1])
            
            # Build feature row
            row = {
                'item_code': self.item_map[item_id],
                'day': target_date.day,
                'month': target_date.month,
                'year': target_date.year,
                'dayofweek': target_date.dayofweek,
                'price': last_price
            }
            
            X_new = pd.DataFrame([row])[self.features]
            pred_price = float(self.model.predict(X_new)[0])
            
            # Generate recommendation
            if pred_price > last_price:
                reco = "BUY_NOW (increase)"
            elif pred_price < last_price:
                reco = "WAIT (decrease)"
            else:
                reco = "HOLD (no change)"
            
            return {
                "last_price": round(last_price, 2),
                "predicted_price": round(pred_price, 2),
                "recommendation": reco,
                "price_change": round(pred_price - last_price, 2),
                "price_change_percent": round(((pred_price - last_price) / last_price) * 100, 2)
            }
            
        except Exception as e:
            return {"error": f"exception: {str(e)}"}
    
    def initialize_service(self):
        """Initialize the prediction service"""
        if self.model_loaded:
            return True
        
        # Try to load existing model first
        if self.load_model():
            return True
        
        # If no model, prepare data and train
        if self.prepare_model_data():
            return True
        
        return False

# Global instance
future_prediction_service = FuturePredictionService()
