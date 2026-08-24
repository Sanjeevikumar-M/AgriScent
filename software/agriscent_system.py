# AgriScent IoT E-Nose System - Complete Prototype
# Plant stress detection using VOC sensors and ML

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import json
import time
import random
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class VOCSensorSimulator:
    """Simulates MOS sensor array (MQ-3, MQ-135, MQ-136) readings"""
    
    def __init__(self):
        self.sensors = {
            'MQ3': {'baseline': 200, 'noise': 20, 'sensitivity': {'alcohol': 0.8, 'disease': 0.3}},
            'MQ135': {'baseline': 150, 'noise': 15, 'sensitivity': {'co2': 0.9, 'stress': 0.5}},
            'MQ136': {'baseline': 180, 'noise': 18, 'sensitivity': {'h2s': 0.7, 'pest': 0.4}},
            'MQ7': {'baseline': 120, 'noise': 12, 'sensitivity': {'co': 0.8, 'ripening': 0.6}},
            'MQ138': {'baseline': 160, 'noise': 16, 'sensitivity': {'ethanol': 0.9, 'disease': 0.7}}
        }
        
    def read_sensors(self, plant_condition='healthy', temperature=25, humidity=60):
        """Simulate sensor readings based on plant condition"""
        readings = {}
        
        # Environmental effects
        temp_factor = 1 + (temperature - 25) * 0.02
        humid_factor = 1 + (humidity - 50) * 0.01
        
        for sensor, props in self.sensors.items():
            base_value = props['baseline'] * temp_factor * humid_factor
            noise = np.random.normal(0, props['noise'])
            
            # Add condition-specific responses
            if plant_condition == 'disease':
                if sensor in ['MQ3', 'MQ138']:
                    base_value += np.random.normal(80, 20)  # Disease VOCs
                elif sensor == 'MQ135':
                    base_value += np.random.normal(40, 10)  # Stress response
                    
            elif plant_condition == 'pest':
                if sensor in ['MQ136', 'MQ7']:
                    base_value += np.random.normal(60, 15)  # Pest damage VOCs
                elif sensor == 'MQ135':
                    base_value += np.random.normal(30, 8)
                    
            elif plant_condition == 'ripening':
                if sensor in ['MQ7', 'MQ3']:
                    base_value += np.random.normal(100, 25)  # Ripening esters
                elif sensor == 'MQ138':
                    base_value += np.random.normal(70, 18)
                    
            elif plant_condition == 'drought_stress':
                if sensor in ['MQ135', 'MQ136']:
                    base_value += np.random.normal(50, 12)  # Stress VOCs
                    
            readings[sensor] = max(0, base_value + noise)
            
        return readings

class EnvironmentalSensors:
    """Simulates temperature, humidity, soil moisture sensors"""
    
    def read_environment(self):
        # Simulate realistic environmental readings
        temp = np.random.normal(28, 5)  # Chennai climate
        humidity = np.random.normal(65, 15)
        soil_moisture = np.random.normal(45, 10)
        light_intensity = np.random.normal(800, 200)
        
        return {
            'temperature': max(15, min(45, temp)),
            'humidity': max(30, min(90, humidity)),
            'soil_moisture': max(10, min(80, soil_moisture)),
            'light_intensity': max(200, min(1200, light_intensity))
        }

class FeatureExtractor:
    """Extract features from sensor time series"""
    
    def extract_features(self, sensor_data, window_size=30):
        """Extract statistical and dynamic features from sensor readings"""
        features = {}
        
        # Convert to numpy array for easier processing
        data_array = np.array(list(sensor_data.values()))
        
        # Statistical features
        features['mean_all'] = np.mean(data_array)
        features['std_all'] = np.std(data_array)
        features['max_all'] = np.max(data_array)
        features['min_all'] = np.min(data_array)
        features['range_all'] = features['max_all'] - features['min_all']
        
        # Individual sensor features
        for sensor, values in sensor_data.items():
            if isinstance(values, list):
                vals = np.array(values[-window_size:])  # Last N readings
            else:
                vals = np.array([values])
                
            features[f'{sensor}_mean'] = np.mean(vals)
            features[f'{sensor}_std'] = np.std(vals) if len(vals) > 1 else 0
            features[f'{sensor}_max'] = np.max(vals)
            features[f'{sensor}_min'] = np.min(vals)
            
            # Dynamic features
            if len(vals) > 1:
                features[f'{sensor}_slope'] = np.polyfit(range(len(vals)), vals, 1)[0]
                features[f'{sensor}_trend'] = vals[-1] - vals[0]
            else:
                features[f'{sensor}_slope'] = 0
                features[f'{sensor}_trend'] = 0
                
        return features

class AgriScentML:
    """Machine Learning pipeline for plant condition classification"""
    
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()
        self.pca = PCA(n_components=0.95)  # Keep 95% variance
        self.is_trained = False
        self.feature_names = []
        
    def train(self, X, y):
        """Train the ML model"""
        print("Training AgriScent ML Model...")
        
        # Store feature names
        if isinstance(X, pd.DataFrame):
            self.feature_names = X.columns.tolist()
            X = X.values
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # PCA for dimensionality reduction
        X_train_pca = self.pca.fit_transform(X_train_scaled)
        X_test_pca = self.pca.transform(X_test_scaled)
        
        # Train model
        self.model.fit(X_train_pca, y_train)
        
        # Evaluate
        y_pred = self.model.predict(X_test_pca)
        print("Model Performance:")
        print(classification_report(y_test, y_pred))
        
        # Feature importance
        feature_importance = self.model.feature_importances_
        print(f"\nTop 5 most important PCA components:")
        for i, importance in enumerate(feature_importance[:5]):
            print(f"PC{i+1}: {importance:.3f}")
            
        self.is_trained = True
        return self.model.score(X_test_pca, y_test)
    
    def predict(self, X):
        """Predict plant condition"""
        if not self.is_trained:
            raise ValueError("Model not trained yet!")
            
        if isinstance(X, dict):
            # Convert single sample to array
            X = np.array([list(X.values())])
        elif isinstance(X, pd.DataFrame):
            X = X.values
            
        X_scaled = self.scaler.transform(X)
        X_pca = self.pca.transform(X_scaled)
        
        prediction = self.model.predict(X_pca)[0]
        probability = np.max(self.model.predict_proba(X_pca)[0])
        
        return prediction, probability

class AgriScentSystem:
    """Main AgriScent IoT system"""
    
    def __init__(self):
        self.voc_sensor = VOCSensorSimulator()
        self.env_sensor = EnvironmentalSensors()
        self.feature_extractor = FeatureExtractor()
        self.ml_model = AgriScentML()
        self.sensor_history = []
        
    def generate_training_data(self, samples_per_condition=200):
        """Generate synthetic training data"""
        print("Generating training dataset...")
        
        conditions = ['healthy', 'disease', 'pest', 'ripening', 'drought_stress']
        training_data = []
        labels = []
        
        for condition in conditions:
            print(f"Generating {samples_per_condition} samples for {condition}...")
            
            for _ in range(samples_per_condition):
                # Simulate sensor readings
                env_data = self.env_sensor.read_environment()
                voc_data = self.voc_sensor.read_sensors(
                    plant_condition=condition,
                    temperature=env_data['temperature'],
                    humidity=env_data['humidity']
                )
                
                # Combine all sensor data
                all_data = {**voc_data, **env_data}
                
                # Extract features
                features = self.feature_extractor.extract_features(all_data)
                
                training_data.append(features)
                labels.append(condition)
        
        # Convert to DataFrame
        df = pd.DataFrame(training_data)
        
        print(f"Dataset created: {len(df)} samples, {len(df.columns)} features")
        return df, labels
    
    def train_system(self):
        """Train the complete system"""
        # Generate training data
        X, y = self.generate_training_data()
        
        # Train ML model
        accuracy = self.ml_model.train(X, y)
        print(f"\nSystem trained with accuracy: {accuracy:.3f}")
        
        return accuracy
    
    def read_sensors(self, plant_condition='healthy'):
        """Read all sensors and return processed data"""
        env_data = self.env_sensor.read_environment()
        voc_data = self.voc_sensor.read_sensors(
            plant_condition=plant_condition,
            temperature=env_data['temperature'],
            humidity=env_data['humidity']
        )
        
        timestamp = datetime.now()
        reading = {
            'timestamp': timestamp,
            'voc_sensors': voc_data,
            'environmental': env_data
        }
        
        self.sensor_history.append(reading)
        return reading
    
    def predict_condition(self, sensor_reading=None):
        """Predict plant condition from sensor reading"""
        if sensor_reading is None:
            sensor_reading = self.read_sensors()
        
        # Combine all sensor data
        all_data = {**sensor_reading['voc_sensors'], **sensor_reading['environmental']}
        
        # Extract features
        features = self.feature_extractor.extract_features(all_data)
        
        # Predict
        condition, confidence = self.ml_model.predict(features)
        
        return {
            'condition': condition,
            'confidence': confidence,
            'timestamp': sensor_reading['timestamp'],
            'sensor_data': sensor_reading
        }
    
    def generate_alert(self, prediction):
        """Generate farmer alert based on prediction"""
        condition = prediction['condition']
        confidence = prediction['confidence']
        
        alert = {
            'timestamp': prediction['timestamp'],
            'alert_level': 'INFO',
            'message': f"Plant condition: {condition.upper()}",
            'confidence': f"{confidence:.1%}",
            'recommended_action': "Continue monitoring"
        }
        
        if condition != 'healthy':
            if condition == 'disease':
                alert['alert_level'] = 'HIGH'
                alert['message'] = "🚨 DISEASE DETECTED!"
                alert['recommended_action'] = "Scout the field immediately, consider fungicide application"
            elif condition == 'pest':
                alert['alert_level'] = 'HIGH' 
                alert['message'] = "🐛 PEST ACTIVITY DETECTED!"
                alert['recommended_action'] = "Check for pest damage, consider targeted pesticide"
            elif condition == 'drought_stress':
                alert['alert_level'] = 'MEDIUM'
                alert['message'] = "💧 WATER STRESS DETECTED!"
                alert['recommended_action'] = "Increase irrigation frequency"
            elif condition == 'ripening':
                alert['alert_level'] = 'INFO'
                alert['message'] = "🍎 RIPENING DETECTED!"
                alert['recommended_action'] = "Plan harvest timing"
        
        return alert
    
    def run_demo(self, duration_minutes=5):
        """Run a live demo simulation"""
        print("🌱 AgriScent Live Demo Starting...")
        print("=" * 50)
        
        conditions = ['healthy', 'healthy', 'disease', 'pest', 'healthy', 'drought_stress', 'ripening']
        
        for i in range(duration_minutes):
            condition = conditions[i % len(conditions)]
            
            print(f"\n📊 Reading {i+1}/{duration_minutes} - Simulating {condition} plant:")
            
            # Read sensors
            reading = self.read_sensors(plant_condition=condition)
            
            # Display sensor values
            print(f"🌡️  Temperature: {reading['environmental']['temperature']:.1f}°C")
            print(f"💨 Humidity: {reading['environmental']['humidity']:.1f}%")
            print(f"VOC Sensors:")
            for sensor, value in reading['voc_sensors'].items():
                print(f"   {sensor}: {value:.1f} ppm")
            
            # Predict condition
            prediction = self.predict_condition(reading)
            
            print(f"\n🤖 AI Prediction: {prediction['condition'].upper()}")
            print(f"🎯 Confidence: {prediction['confidence']:.1%}")
            
            # Generate alert
            alert = self.generate_alert(prediction)
            
            print(f"\n📱 Alert Level: {alert['alert_level']}")
            print(f"💬 Message: {alert['message']}")
            print(f"📋 Action: {alert['recommended_action']}")
            
            print("-" * 50)
            time.sleep(2)  # Simulate real-time delay
        
        print("\n✅ Demo completed!")
        
    def plot_sensor_data(self):
        """Plot recent sensor readings"""
        if len(self.sensor_history) < 2:
            print("Not enough data to plot")
            return
            
        # Extract data for plotting
        timestamps = [reading['timestamp'] for reading in self.sensor_history[-20:]]
        
        plt.figure(figsize=(15, 10))
        
        # Plot VOC sensors
        plt.subplot(2, 2, 1)
        for sensor in ['MQ3', 'MQ135', 'MQ136']:
            values = [reading['voc_sensors'][sensor] for reading in self.sensor_history[-20:]]
            plt.plot(timestamps, values, label=sensor, marker='o')
        plt.title('VOC Sensor Readings')
        plt.xlabel('Time')
        plt.ylabel('PPM')
        plt.legend()
        plt.xticks(rotation=45)
        
        # Plot environmental sensors
        plt.subplot(2, 2, 2)
        temp_values = [reading['environmental']['temperature'] for reading in self.sensor_history[-20:]]
        humid_values = [reading['environmental']['humidity'] for reading in self.sensor_history[-20:]]
        plt.plot(timestamps, temp_values, label='Temperature (°C)', marker='s')
        plt.plot(timestamps, humid_values, label='Humidity (%)', marker='^')
        plt.title('Environmental Conditions')
        plt.xlabel('Time')
        plt.legend()
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        plt.show()

# Example usage and demo
def main():
    """Main function to demonstrate AgriScent system"""
    
    print("🌱 AgriScent - Plant Stress Detection System")
    print("=" * 60)
    
    # Initialize system
    system = AgriScentSystem()
    
    # Train the system
    print("🔧 Training the system...")
    accuracy = system.train_system()
    
    print(f"\n✅ System ready! Training accuracy: {accuracy:.1%}")
    print("\n" + "=" * 60)
    
    # Run demo
    system.run_demo(duration_minutes=7)
    
    # Show system capabilities
    print("\n📊 System Capabilities:")
    print("• Real-time VOC monitoring with 5-sensor array")
    print("• Environmental condition tracking")
    print("• AI-powered plant condition classification")
    print("• Early stress detection (pre-symptomatic)")
    print("• Automated farmer alerts and recommendations")
    print("• Dashboard-ready data visualization")
    
    return system

if __name__ == "__main__":
    # Run the complete system
    agriscent_system = main()
    
    print("\n🎯 To extend this prototype:")
    print("1. Connect real MQ sensors to ESP32")
    print("2. Deploy MQTT for IoT communication")
    print("3. Add mobile app notifications")
    print("4. Implement cloud dashboard")
    print("5. Collect real field data for training")