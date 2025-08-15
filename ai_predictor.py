import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import joblib
import os
import warnings
warnings.filterwarnings('ignore')

# Machine Learning imports
from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import xgboost as xgb

# Binance API for historical data
from binance.client import Client

class AITradingPredictor:
    def __init__(self, api_key, api_secret, symbol='BTCUSDT'):
        self.client = Client(api_key, api_secret, testnet=True)
        self.symbol = symbol
        self.model = None
        self.scaler = StandardScaler()
        self.feature_columns = []
        self.model_path = f'models/ai_trading_model_{symbol.lower()}.joblib'
        self.scaler_path = f'models/scaler_{symbol.lower()}.joblib'
        
        # Create models directory
        os.makedirs('models', exist_ok=True)
        
        # Model parameters
        self.lookback_periods = [5, 10, 20, 50]  # Different timeframes for features
        self.prediction_horizon = 1  # Predict next period (1 = next candle)
        
    def fetch_historical_data(self, days_back=365):
        """Fetch historical kline data from Binance"""
        try:
            print(f"📊 Fetching {days_back} days of historical data for {self.symbol}...")
            
            # Get historical klines (1 hour intervals)
            klines = self.client.get_historical_klines(
                self.symbol, 
                Client.KLINE_INTERVAL_1HOUR,
                f"{days_back} days ago UTC"
            )
            
            # Convert to DataFrame
            df = pd.DataFrame(klines, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_volume', 'trades', 'taker_buy_base',
                'taker_buy_quote', 'ignore'
            ])
            
            # Convert to proper data types
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # Set timestamp as index
            df.set_index('timestamp', inplace=True)
            
            print(f"✅ Successfully fetched {len(df)} data points")
            return df[['open', 'high', 'low', 'close', 'volume']]
            
        except Exception as e:
            print(f"❌ Error fetching historical data: {e}")
            return None
    
    def calculate_technical_indicators(self, df):
        """Calculate comprehensive technical indicators for ML features"""
        try:
            print("🔧 Calculating technical indicators...")
            
            # Price-based features
            df['returns'] = df['close'].pct_change()
            df['log_returns'] = np.log(df['close'] / df['close'].shift(1))
            
            # RSI for multiple periods
            for period in [14, 21, 30]:
                df[f'rsi_{period}'] = self.calculate_rsi(df['close'], period)
            
            # Moving averages
            for period in [5, 10, 20, 50, 200]:
                df[f'sma_{period}'] = df['close'].rolling(window=period).mean()
                df[f'ema_{period}'] = df['close'].ewm(span=period).mean()
            
            # Bollinger Bands
            for period in [20, 50]:
                sma = df['close'].rolling(window=period).mean()
                std = df['close'].rolling(window=period).std()
                df[f'bb_upper_{period}'] = sma + (std * 2)
                df[f'bb_lower_{period}'] = sma - (std * 2)
                df[f'bb_middle_{period}'] = sma
                df[f'bb_width_{period}'] = df[f'bb_upper_{period}'] - df[f'bb_lower_{period}']
                df[f'bb_position_{period}'] = (df['close'] - df[f'bb_lower_{period}']) / df[f'bb_width_{period}']
            
            # MACD
            df['macd'], df['macd_signal'], df['macd_histogram'] = self.calculate_macd(df['close'])
            
            # Volume indicators
            df['volume_sma_20'] = df['volume'].rolling(window=20).mean()
            df['volume_ratio'] = df['volume'] / df['volume_sma_20']
            
            # Volatility
            for period in [10, 20, 30]:
                df[f'volatility_{period}'] = df['returns'].rolling(window=period).std()
            
            # Price position within recent range
            for period in [10, 20, 50]:
                df[f'price_position_{period}'] = (df['close'] - df['low'].rolling(window=period).min()) / (
                    df['high'].rolling(window=period).max() - df['low'].rolling(window=period).min()
                )
            
            # Momentum indicators
            for period in [5, 10, 20]:
                df[f'momentum_{period}'] = df['close'] / df['close'].shift(period) - 1
            
            # Support/Resistance levels (simplified)
            for period in [20, 50]:
                df[f'support_{period}'] = df['low'].rolling(window=period).min()
                df[f'resistance_{period}'] = df['high'].rolling(window=period).max()
                df[f'support_distance_{period}'] = (df['close'] - df[f'support_{period}']) / df['close']
                df[f'resistance_distance_{period}'] = (df[f'resistance_{period}'] - df['close']) / df['close']
            
            print(f"✅ Calculated {len([col for col in df.columns if col not in ['open', 'high', 'low', 'close', 'volume']])} technical indicators")
            return df
            
        except Exception as e:
            print(f"❌ Error calculating indicators: {e}")
            return df
    
    def calculate_rsi(self, prices, period=14):
        """Calculate RSI indicator"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def calculate_macd(self, prices, fast=12, slow=26, signal=9):
        """Calculate MACD indicator"""
        exp1 = prices.ewm(span=fast).mean()
        exp2 = prices.ewm(span=slow).mean()
        macd = exp1 - exp2
        macd_signal = macd.ewm(span=signal).mean()
        macd_histogram = macd - macd_signal
        return macd, macd_signal, macd_histogram
    
    def create_labels(self, df, prediction_horizon=1, threshold=0.002):
        """Create trading labels based on future price movements"""
        try:
            print(f"🎯 Creating prediction labels (horizon={prediction_horizon}, threshold={threshold:.3f})...")
            
            # Calculate future returns
            df['future_return'] = df['close'].shift(-prediction_horizon) / df['close'] - 1
            
            # Create multi-class labels
            conditions = [
                df['future_return'] > threshold,      # Strong BUY (1)
                df['future_return'] < -threshold,     # Strong SELL (0)
            ]
            choices = [1, 0]
            df['label'] = np.select(conditions, choices, default=2)  # HOLD (2)
            
            # Add confidence based on magnitude of price change
            df['label_confidence'] = np.abs(df['future_return'])
            
            print(f"✅ Label distribution:")
            print(f"   SELL (0): {(df['label'] == 0).sum()} samples ({(df['label'] == 0).mean()*100:.1f}%)")
            print(f"   BUY (1): {(df['label'] == 1).sum()} samples ({(df['label'] == 1).mean()*100:.1f}%)")
            print(f"   HOLD (2): {(df['label'] == 2).sum()} samples ({(df['label'] == 2).mean()*100:.1f}%)")
            
            return df
            
        except Exception as e:
            print(f"❌ Error creating labels: {e}")
            return df
    
    def prepare_features(self, df):
        """Prepare feature matrix for machine learning"""
        try:
            print("🔧 Preparing feature matrix...")
            
            # Select feature columns (exclude raw OHLCV and target variables)
            exclude_columns = ['open', 'high', 'low', 'close', 'volume', 'future_return', 'label', 'label_confidence']
            feature_columns = [col for col in df.columns if col not in exclude_columns]
            
            # Remove columns with too many NaN values
            feature_columns = [col for col in feature_columns if df[col].notna().sum() > len(df) * 0.7]
            
            self.feature_columns = feature_columns
            print(f"✅ Selected {len(feature_columns)} features for training")
            
            # Create feature matrix
            X = df[feature_columns].copy()
            
            # Handle infinite values
            X.replace([np.inf, -np.inf], np.nan, inplace=True)
            
            # Forward fill and backward fill NaN values
            X.fillna(method='ffill', inplace=True)
            X.fillna(method='bfill', inplace=True)
            
            # Final NaN check - replace remaining with 0
            X.fillna(0, inplace=True)
            
            return X
            
        except Exception as e:
            print(f"❌ Error preparing features: {e}")
            return None
    
    def train_model(self, X, y, test_size=0.2, random_state=42):
        """Train the AI trading model"""
        try:
            print("🧠 Training AI trading model...")
            
            # Split the data chronologically (important for time series)
            split_idx = int(len(X) * (1 - test_size))
            X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
            y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]
            
            print(f"📊 Training set: {len(X_train)} samples")
            print(f"📊 Test set: {len(X_test)} samples")
            
            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Try different models and select the best
            models = {
                'XGBoost': xgb.XGBClassifier(
                    n_estimators=200,
                    max_depth=6,
                    learning_rate=0.1,
                    subsample=0.8,
                    colsample_bytree=0.8,
                    random_state=random_state,
                    eval_metric='mlogloss'
                ),
                'RandomForest': RandomForestClassifier(
                    n_estimators=200,
                    max_depth=10,
                    min_samples_split=5,
                    min_samples_leaf=2,
                    random_state=random_state
                )
            }
            
            best_model = None
            best_score = 0
            best_name = ""
            
            for name, model in models.items():
                print(f"🔧 Training {name}...")
                model.fit(X_train_scaled, y_train)
                
                # Evaluate model
                train_score = model.score(X_train_scaled, y_train)
                test_score = model.score(X_test_scaled, y_test)
                
                print(f"   📈 {name} - Train accuracy: {train_score:.4f}, Test accuracy: {test_score:.4f}")
                
                if test_score > best_score:
                    best_score = test_score
                    best_model = model
                    best_name = name
            
            self.model = best_model
            print(f"🏆 Best model: {best_name} (Accuracy: {best_score:.4f})")
            
            # Detailed evaluation on test set
            y_pred = self.model.predict(X_test_scaled)
            print("\n📊 Detailed Test Set Performance:")
            print(classification_report(y_test, y_pred, target_names=['SELL', 'BUY', 'HOLD']))
            
            # Feature importance (if available)
            if hasattr(self.model, 'feature_importances_'):
                feature_importance = pd.DataFrame({
                    'feature': self.feature_columns,
                    'importance': self.model.feature_importances_
                }).sort_values('importance', ascending=False)
                
                print("\n🎯 Top 10 Most Important Features:")
                for i, row in feature_importance.head(10).iterrows():
                    print(f"   {row['feature']}: {row['importance']:.4f}")
            
            return best_score
            
        except Exception as e:
            print(f"❌ Error training model: {e}")
            return None
    
    def save_model(self):
        """Save the trained model and scaler"""
        try:
            joblib.dump(self.model, self.model_path)
            joblib.dump(self.scaler, self.scaler_path)
            joblib.dump(self.feature_columns, self.model_path.replace('.joblib', '_features.joblib'))
            print(f"✅ Model saved to {self.model_path}")
            return True
        except Exception as e:
            print(f"❌ Error saving model: {e}")
            return False
    
    def load_model(self):
        """Load a previously trained model"""
        try:
            if os.path.exists(self.model_path):
                self.model = joblib.load(self.model_path)
                self.scaler = joblib.load(self.scaler_path)
                self.feature_columns = joblib.load(self.model_path.replace('.joblib', '_features.joblib'))
                print(f"✅ Model loaded from {self.model_path}")
                return True
            else:
                print(f"⚠️ No saved model found at {self.model_path}")
                return False
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            return False
    
    def predict(self, current_data):
        """Make prediction on current market data"""
        try:
            if self.model is None:
                print("❌ No model available for prediction")
                return None, None
            
            # Prepare features
            X = current_data[self.feature_columns].copy()
            
            # Handle missing values
            X.fillna(method='ffill', inplace=True)
            X.fillna(0, inplace=True)
            
            # Scale features
            X_scaled = self.scaler.transform(X.values.reshape(1, -1))
            
            # Make prediction
            prediction = self.model.predict(X_scaled)[0]
            
            # Get prediction probabilities for confidence
            if hasattr(self.model, 'predict_proba'):
                probabilities = self.model.predict_proba(X_scaled)[0]
                confidence = np.max(probabilities)
            else:
                confidence = 0.5
            
            # Convert prediction to action
            action_map = {0: 'SELL', 1: 'BUY', 2: 'HOLD'}
            action = action_map.get(prediction, 'HOLD')
            
            return action, confidence
            
        except Exception as e:
            print(f"❌ Error making prediction: {e}")
            return 'HOLD', 0.0
    
    def train_full_pipeline(self, days_back=365):
        """Complete training pipeline"""
        print("🚀 Starting AI Trading Model Training Pipeline...")
        print("="*60)
        
        # Step 1: Fetch data
        df = self.fetch_historical_data(days_back)
        if df is None:
            return False
        
        # Step 2: Calculate indicators
        df = self.calculate_technical_indicators(df)
        
        # Step 3: Create labels
        df = self.create_labels(df)
        
        # Step 4: Prepare features
        X = self.prepare_features(df)
        if X is None:
            return False
        
        # Step 5: Get valid samples (remove NaN labels)
        valid_idx = df['label'].notna()
        X_valid = X[valid_idx]
        y_valid = df.loc[valid_idx, 'label']
        
        print(f"📊 Final dataset: {len(X_valid)} valid samples")
        
        # Step 6: Train model
        accuracy = self.train_model(X_valid, y_valid)
        if accuracy is None:
            return False
        
        # Step 7: Save model
        if self.save_model():
            print(f"\n🎉 AI Trading Model Training Complete!")
            print(f"   📊 Final Accuracy: {accuracy:.4f}")
            print(f"   🎯 Model ready for live trading predictions")
            return True
        
        return False

# Example usage and testing
if __name__ == "__main__":
    import config
    
    # Initialize AI predictor
    ai_predictor = AITradingPredictor(
        config.TESTNET_API_KEY,
        config.TESTNET_API_SECRET,
        symbol='BTCUSDT'
    )
    
    # Train the model
    success = ai_predictor.train_full_pipeline(days_back=180)  # 6 months of data
    
    if success:
        print("\n🧠 AI Model is ready for integration with your trading bot!")
        print("📊 Use ai_predictor.predict(current_data) to get AI predictions")
    else:
        print("\n❌ Training failed. Check the logs above.")
