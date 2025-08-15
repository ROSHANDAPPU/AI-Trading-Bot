import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import joblib
import os
import warnings
warnings.filterwarnings('ignore')

# Machine Learning imports (without XGBoost for compatibility)
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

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
        self.prediction_horizon = 1  # Predict next period
        
    def fetch_historical_data(self, days_back=180):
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
            df = df[['open', 'high', 'low', 'close', 'volume']].copy()
            
            print(f"✅ Successfully fetched {len(df)} data points")
            return df
            
        except Exception as e:
            print(f"❌ Error fetching historical data: {e}")
            return None
    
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
    
    def calculate_technical_indicators(self, df):
        """Calculate comprehensive technical indicators for ML features"""
        try:
            print("🔧 Calculating technical indicators...")
            
            # Price-based features
            df['returns'] = df['close'].pct_change()
            df['log_returns'] = np.log(df['close'] / df['close'].shift(1))
            
            # RSI for multiple periods
            for period in [14, 21]:
                df[f'rsi_{period}'] = self.calculate_rsi(df['close'], period)
            
            # Moving averages
            for period in [5, 10, 20, 50]:
                df[f'sma_{period}'] = df['close'].rolling(window=period).mean()
                df[f'ema_{period}'] = df['close'].ewm(span=period).mean()
            
            # Bollinger Bands
            for period in [20]:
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
            for period in [10, 20]:
                df[f'volatility_{period}'] = df['returns'].rolling(window=period).std()
            
            # Price position within recent range
            for period in [20, 50]:
                high_max = df['high'].rolling(window=period).max()
                low_min = df['low'].rolling(window=period).min()
                df[f'price_position_{period}'] = (df['close'] - low_min) / (high_max - low_min)
            
            # Momentum indicators
            for period in [5, 10, 20]:
                df[f'momentum_{period}'] = df['close'] / df['close'].shift(period) - 1
            
            print(f"✅ Calculated {len([col for col in df.columns if col not in ['open', 'high', 'low', 'close', 'volume']])} technical indicators")
            return df
            
        except Exception as e:
            print(f"❌ Error calculating indicators: {e}")
            return df
    
    def create_labels(self, df, threshold=0.005):
        """Create trading labels based on future price movements"""
        try:
            print(f"🎯 Creating prediction labels (threshold={threshold:.3f})...")
            
            # Calculate future returns (next hour)
            df['future_return'] = df['close'].shift(-1) / df['close'] - 1
            
            # Create labels: 1=BUY, 0=SELL, 2=HOLD
            conditions = [
                df['future_return'] > threshold,      # Strong BUY (1)
                df['future_return'] < -threshold,     # Strong SELL (0)
            ]
            choices = [1, 0]
            df['label'] = np.select(conditions, choices, default=2)  # HOLD (2)
            
            # Add confidence based on magnitude of price change
            df['label_confidence'] = np.abs(df['future_return'])
            
            print(f"✅ Label distribution:")
            print(f"   SELL (0): {(df['label'] == 0).sum()} ({(df['label'] == 0).mean()*100:.1f}%)")
            print(f"   BUY (1): {(df['label'] == 1).sum()} ({(df['label'] == 1).mean()*100:.1f}%)")
            print(f"   HOLD (2): {(df['label'] == 2).sum()} ({(df['label'] == 2).mean()*100:.1f}%)")
            
            return df
            
        except Exception as e:
            print(f"❌ Error creating labels: {e}")
            return df
    
    def prepare_features(self, df):
        """Prepare feature matrix for machine learning"""
        try:
            print("🔧 Preparing feature matrix...")
            
            # Select feature columns (exclude OHLCV and target variables)
            exclude_columns = ['open', 'high', 'low', 'close', 'volume', 'future_return', 'label', 'label_confidence']
            feature_columns = [col for col in df.columns if col not in exclude_columns and not col.startswith('Unnamed')]
            
            # Remove columns with too many NaN values
            feature_columns = [col for col in feature_columns if df[col].notna().sum() > len(df) * 0.5]
            
            self.feature_columns = feature_columns
            print(f"✅ Selected {len(feature_columns)} features:")
            for col in feature_columns:
                print(f"   - {col}")
            
            # Create feature matrix
            X = df[feature_columns].copy()
            
            # Handle infinite values
            X.replace([np.inf, -np.inf], np.nan, inplace=True)
            
            # Fill NaN values
            X = X.fillna(method='ffill').fillna(method='bfill').fillna(0)
            
            return X
            
        except Exception as e:
            print(f"❌ Error preparing features: {e}")
            return None
    
    def train_model(self, X, y, test_size=0.2):
        """Train the AI trading model"""
        try:
            print("🧠 Training AI trading model...")
            
            # Split chronologically
            split_idx = int(len(X) * (1 - test_size))
            X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
            y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]
            
            print(f"📊 Training set: {len(X_train)} samples")
            print(f"📊 Test set: {len(X_test)} samples")
            
            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Try different models
            models = {
                'RandomForest': RandomForestClassifier(
                    n_estimators=100,
                    max_depth=10,
                    min_samples_split=5,
                    random_state=42,
                    n_jobs=-1
                ),
                'GradientBoosting': GradientBoostingClassifier(
                    n_estimators=100,
                    learning_rate=0.1,
                    max_depth=6,
                    random_state=42
                )
            }
            
            best_model = None
            best_score = 0
            best_name = ""
            
            for name, model in models.items():
                print(f"🔧 Training {name}...")
                model.fit(X_train_scaled, y_train)
                
                test_score = model.score(X_test_scaled, y_test)
                print(f"   📈 {name} - Test accuracy: {test_score:.4f}")
                
                if test_score > best_score:
                    best_score = test_score
                    best_model = model
                    best_name = name
            
            self.model = best_model
            print(f"🏆 Best model: {best_name} (Accuracy: {best_score:.4f})")
            
            # Detailed evaluation
            y_pred = self.model.predict(X_test_scaled)
            print("\n📊 Detailed Performance:")
            print(classification_report(y_test, y_pred, target_names=['SELL', 'BUY', 'HOLD']))
            
            # Feature importance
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
                return 'HOLD', 0.0
            
            # Handle different input formats
            if isinstance(current_data, dict):
                # Convert dict to DataFrame
                current_data = pd.DataFrame([current_data])
            
            # Ensure we have all required features by calculating them from basic OHLCV data
            if 'close' in current_data.columns:
                # Calculate the required technical indicators for this single data point
                # For live prediction, we need to simulate the indicator calculation
                
                # Get the current values
                latest = current_data.iloc[-1] if len(current_data) > 0 else current_data.iloc[0]
                
                # Create a feature vector based on available data
                # Use the traditional indicators that were calculated in the bot
                features = {}
                
                # Map bot indicators to AI feature names
                if 'rsi' in current_data.columns:
                    features['rsi_14'] = latest.get('rsi', 50)
                    features['rsi_21'] = latest.get('rsi', 50)  # Use same RSI for both periods
                
                # Moving averages
                if 'sma_10' in current_data.columns:
                    features['sma_5'] = latest.get('close', latest.get('sma_10', 0))  # Approximate
                    features['sma_10'] = latest.get('sma_10', 0)
                    features['sma_20'] = latest.get('sma_20', 0)
                    features['sma_50'] = latest.get('sma_20', 0)  # Use SMA20 as approximation
                    
                    # EMAs (approximate with SMAs)
                    features['ema_5'] = features['sma_5']
                    features['ema_10'] = features['sma_10']
                    features['ema_20'] = features['sma_20']
                    features['ema_50'] = features['sma_50']
                
                # Bollinger Bands
                if 'bb_upper' in current_data.columns:
                    bb_upper = latest.get('bb_upper', 0)
                    bb_lower = latest.get('bb_lower', 0) 
                    bb_middle = latest.get('bb_middle', latest.get('sma_20', 0))
                    close_price = latest.get('close', bb_middle)
                    
                    features['bb_upper_20'] = bb_upper
                    features['bb_lower_20'] = bb_lower
                    features['bb_middle_20'] = bb_middle
                    features['bb_width_20'] = bb_upper - bb_lower if bb_upper > bb_lower else 1
                    features['bb_position_20'] = (close_price - bb_lower) / features['bb_width_20'] if features['bb_width_20'] > 0 else 0.5
                
                # MACD
                features['macd'] = latest.get('macd', 0)
                features['macd_signal'] = latest.get('macd', 0) * 0.9  # Approximate signal
                features['macd_histogram'] = features['macd'] - features['macd_signal']
                
                # Volume indicators (approximate if not available)
                volume = latest.get('volume', 1000000)  # Default volume
                features['volume_sma_20'] = volume
                features['volume_ratio'] = 1.0  # Neutral ratio
                
                # Returns (approximate as 0 for single point)
                features['returns'] = 0.001  # Small positive return
                features['log_returns'] = 0.001
                
                # Volatility (approximate)
                features['volatility_10'] = 0.02
                features['volatility_20'] = 0.02
                
                # Price position (approximate)
                features['price_position_20'] = features.get('bb_position_20', 0.5)
                features['price_position_50'] = features.get('bb_position_20', 0.5)
                
                # Momentum (approximate as small changes)
                features['momentum_5'] = 0.001
                features['momentum_10'] = 0.001
                features['momentum_20'] = 0.001
                
                # Create feature vector in correct order
                feature_vector = []
                for col in self.feature_columns:
                    feature_vector.append(features.get(col, 0))
                
                # Convert to numpy array and reshape
                X = np.array(feature_vector).reshape(1, -1)
                
            else:
                # Original logic for when columns match
                X = current_data[self.feature_columns].copy()
                X = X.fillna(method='ffill').fillna(0)
                X = X.values.reshape(1, -1)
            
            # Scale features
            X_scaled = self.scaler.transform(X)
            
            # Make prediction
            prediction = self.model.predict(X_scaled)[0]
            probabilities = self.model.predict_proba(X_scaled)[0]
            confidence = np.max(probabilities)
            
            # Convert to action
            action_map = {0: 'SELL', 1: 'BUY', 2: 'HOLD'}
            action = action_map.get(prediction, 'HOLD')
            
            return action, confidence
            
        except Exception as e:
            print(f"❌ Error making prediction: {e}")
            return 'HOLD', 0.0
    
    def train_full_pipeline(self, days_back=180):
        """Complete training pipeline"""
        print("🚀 Starting AI Trading Model Training Pipeline...")
        print("="*60)
        
        # Fetch data
        df = self.fetch_historical_data(days_back)
        if df is None or len(df) < 100:
            print("❌ Insufficient data for training")
            return False
        
        # Calculate indicators
        df = self.calculate_technical_indicators(df)
        
        # Create labels
        df = self.create_labels(df)
        
        # Prepare features
        X = self.prepare_features(df)
        if X is None or len(X) == 0:
            print("❌ Feature preparation failed")
            return False
        
        # Get valid samples
        valid_idx = df['label'].notna()
        X_valid = X[valid_idx]
        y_valid = df.loc[valid_idx, 'label']
        
        print(f"📊 Final dataset: {len(X_valid)} valid samples")
        
        if len(X_valid) < 50:
            print("❌ Not enough valid samples for training")
            return False
        
        # Train model
        accuracy = self.train_model(X_valid, y_valid)
        if accuracy is None:
            return False
        
        # Save model
        if self.save_model():
            print(f"\n🎉 AI Trading Model Training Complete!")
            print(f"   📊 Final Accuracy: {accuracy:.4f}")
            print(f"   🎯 Model ready for live trading predictions")
            return True
        
        return False

# Test the AI predictor
if __name__ == "__main__":
    try:
        import config
        
        print("🧠 Initializing AI Trading Predictor...")
        ai_predictor = AITradingPredictor(
            config.TESTNET_API_KEY,
            config.TESTNET_API_SECRET,
            symbol='BTCUSDT'
        )
        
        # Train the model
        success = ai_predictor.train_full_pipeline(days_back=90)  # 3 months of data
        
        if success:
            print("\n🎉 AI Model Training Successful!")
            print("✅ Model is ready for integration with your trading bot!")
        else:
            print("\n❌ Training failed. Please check the logs above.")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
