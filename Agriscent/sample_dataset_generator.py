# AgriScent Sample Dataset Generator
# Creates realistic sensor data for testing and demo purposes

import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta
import random

def generate_sample_dataset(samples_per_condition=500, save_format='csv'):
    """
    Generate comprehensive sample dataset for AgriScent system
    
    Args:
        samples_per_condition: Number of samples per plant condition
        save_format: 'csv', 'json', or 'both'
    """
    
    print("🌱 Generating AgriScent Sample Dataset...")
    print("=" * 50)
    
    # Plant conditions to simulate
    conditions = ['healthy', 'disease', 'pest', 'drought_stress', 'ripening']
    
    # Sensor baseline values (normal conditions)
    sensor_baselines = {
        'MQ3_alcohol': 200,      # Alcohol/VOC sensor
        'MQ135_air_quality': 150, # Air quality/CO2
        'MQ136_h2s': 180,        # Hydrogen sulfide
        'MQ7_co': 120,           # Carbon monoxide
        'MQ138_ethanol': 160,    # Ethanol specific
        'temperature': 28,        # Celsius (Chennai climate)
        'humidity': 65,          # Percentage
        'soil_moisture': 45,     # Percentage
        'light_intensity': 800,  # Lux
        'soil_ph': 6.5,         # pH value
        'wind_speed': 2.5,       # m/s
    }
    
    # Generate dataset
    dataset = []
    
    for condition in conditions:
        print(f"📊 Generating {samples_per_condition} samples for '{condition}' condition...")
        
        for sample_id in range(samples_per_condition):
            # Generate timestamp (last 30 days)
            base_time = datetime.now() - timedelta(days=30)
            sample_time = base_time + timedelta(
                days=random.randint(0, 30),
                hours=random.randint(6, 18),  # Daylight hours
                minutes=random.randint(0, 59)
            )
            
            # Start with baseline values
            sample_data = sensor_baselines.copy()
            
            # Add environmental variation
            sample_data['temperature'] += np.random.normal(0, 3)  # ±3°C variation
            sample_data['humidity'] += np.random.normal(0, 10)    # ±10% variation
            sample_data['soil_moisture'] += np.random.normal(0, 8) # ±8% variation
            sample_data['light_intensity'] += np.random.normal(0, 150) # ±150 lux
            sample_data['soil_ph'] += np.random.normal(0, 0.3)    # ±0.3 pH
            sample_data['wind_speed'] += np.random.normal(0, 0.8) # ±0.8 m/s
            
            # Add sensor noise (all MOS sensors have inherent noise)
            noise_levels = {
                'MQ3_alcohol': 15,
                'MQ135_air_quality': 12,
                'MQ136_h2s': 18,
                'MQ7_co': 10,
                'MQ138_ethanol': 14
            }
            
            for sensor, noise in noise_levels.items():
                sample_data[sensor] += np.random.normal(0, noise)
            
            # Apply condition-specific modifications
            if condition == 'disease':
                # Disease produces alcohols, esters, and other VOCs
                sample_data['MQ3_alcohol'] += np.random.normal(80, 25)      # Strong alcohol response
                sample_data['MQ138_ethanol'] += np.random.normal(70, 20)    # Ethanol from fermentation
                sample_data['MQ135_air_quality'] += np.random.normal(40, 15) # General stress response
                sample_data['MQ136_h2s'] += np.random.normal(20, 10)        # Some sulfur compounds
                sample_data['temperature'] += np.random.normal(1, 0.5)      # Slight temp increase
                sample_data['humidity'] += np.random.normal(5, 2)           # Higher humidity around infection
                
            elif condition == 'pest':
                # Pest damage releases different VOC profile
                sample_data['MQ136_h2s'] += np.random.normal(60, 20)        # Sulfur compounds from damage
                sample_data['MQ7_co'] += np.random.normal(50, 15)           # CO from cell damage
                sample_data['MQ135_air_quality'] += np.random.normal(30, 12) # General stress
                sample_data['MQ3_alcohol'] += np.random.normal(20, 10)      # Minor alcohol production
                sample_data['wind_speed'] += np.random.normal(0.5, 0.2)     # Pest activity affects microclimate
                
            elif condition == 'drought_stress':
                # Water stress changes metabolic VOC production
                sample_data['MQ135_air_quality'] += np.random.normal(50, 18) # Strong stress response
                sample_data['MQ136_h2s'] += np.random.normal(35, 15)        # Sulfur metabolism changes
                sample_data['MQ7_co'] += np.random.normal(25, 10)           # Cellular stress
                sample_data['soil_moisture'] = max(5, sample_data['soil_moisture'] - 25) # Low soil moisture
                sample_data['temperature'] += np.random.normal(3, 1)        # Higher temp stress
                sample_data['humidity'] -= np.random.normal(10, 3)          # Lower humidity
                
            elif condition == 'ripening':
                # Ripening produces characteristic fruit VOCs
                sample_data['MQ7_co'] += np.random.normal(100, 30)          # Strong ripening signature
                sample_data['MQ3_alcohol'] += np.random.normal(60, 20)      # Fruit alcohols
                sample_data['MQ138_ethanol'] += np.random.normal(80, 25)    # Ethanol from fruit sugars
                sample_data['MQ135_air_quality'] += np.random.normal(20, 10) # Slight increase
                sample_data['temperature'] += np.random.normal(0.5, 0.3)    # Metabolic heat
                
            # Ensure realistic bounds
            sample_data['temperature'] = np.clip(sample_data['temperature'], 15, 45)
            sample_data['humidity'] = np.clip(sample_data['humidity'], 20, 95)
            sample_data['soil_moisture'] = np.clip(sample_data['soil_moisture'], 0, 100)
            sample_data['light_intensity'] = np.clip(sample_data['light_intensity'], 100, 1200)
            sample_data['soil_ph'] = np.clip(sample_data['soil_ph'], 4.0, 8.5)
            sample_data['wind_speed'] = np.clip(sample_data['wind_speed'], 0, 10)
            
            # Ensure positive sensor values
            for sensor in noise_levels.keys():
                sample_data[sensor] = max(0, sample_data[sensor])
            
            # Create complete sample record
            record = {
                'timestamp': sample_time.strftime('%Y-%m-%d %H:%M:%S'),
                'sample_id': f"{condition}_{sample_id:04d}",
                'condition': condition,
                'location_id': f"Field_{random.randint(1, 5)}",
                'crop_type': random.choice(['tomato', 'rice', 'wheat', 'cotton']),
                'plant_age_days': random.randint(30, 120),
                
                # VOC Sensor readings (ppm)
                'MQ3_alcohol_ppm': round(sample_data['MQ3_alcohol'], 2),
                'MQ135_air_quality_ppm': round(sample_data['MQ135_air_quality'], 2),
                'MQ136_h2s_ppm': round(sample_data['MQ136_h2s'], 2),
                'MQ7_co_ppm': round(sample_data['MQ7_co'], 2),
                'MQ138_ethanol_ppm': round(sample_data['MQ138_ethanol'], 2),
                
                # Environmental readings
                'temperature_celsius': round(sample_data['temperature'], 1),
                'humidity_percent': round(sample_data['humidity'], 1),
                'soil_moisture_percent': round(sample_data['soil_moisture'], 1),
                'light_intensity_lux': round(sample_data['light_intensity'], 0),
                'soil_ph': round(sample_data['soil_ph'], 2),
                'wind_speed_ms': round(sample_data['wind_speed'], 2),
                
                # Derived features
                'voc_total': round(sum([sample_data[s] for s in noise_levels.keys()]), 2),
                'stress_index': round(np.random.uniform(0.1, 0.9) if condition != 'healthy' else np.random.uniform(0.0, 0.2), 3),
                'confidence_score': round(np.random.uniform(0.85, 0.98), 3)
            }
            
            dataset.append(record)
    
    # Convert to DataFrame
    df = pd.DataFrame(dataset)
    
    # Shuffle the dataset
    df = df.sample(frac=1).reset_index(drop=True)
    
    print(f"\n✅ Dataset generated successfully!")
    print(f"📊 Total samples: {len(df)}")
    print(f"📋 Features: {len(df.columns)}")
    print(f"🏷️ Conditions: {df['condition'].value_counts().to_dict()}")
    
    # Save dataset
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    if save_format in ['csv', 'both']:
        csv_filename = f"agriscent_dataset_{timestamp}.csv"
        df.to_csv(csv_filename, index=False)
        print(f"💾 CSV saved: {csv_filename}")
    
    if save_format in ['json', 'both']:
        json_filename = f"agriscent_dataset_{timestamp}.json"
        df.to_json(json_filename, orient='records', indent=2)
        print(f"💾 JSON saved: {json_filename}")
    
    # Generate summary statistics
    print(f"\n📈 Dataset Summary:")
    print("=" * 40)
    
    # Condition distribution
    print("Condition Distribution:")
    for condition in conditions:
        count = len(df[df['condition'] == condition])
        percentage = (count / len(df)) * 100
        print(f"  {condition:15s}: {count:4d} ({percentage:5.1f}%)")
    
    # Sensor value ranges by condition
    print(f"\nSensor Ranges by Condition:")
    voc_sensors = ['MQ3_alcohol_ppm', 'MQ135_air_quality_ppm', 'MQ136_h2s_ppm', 'MQ7_co_ppm', 'MQ138_ethanol_ppm']
    
    for condition in conditions:
        condition_data = df[df['condition'] == condition]
        print(f"\n{condition.upper()}:")
        for sensor in voc_sensors:
            mean_val = condition_data[sensor].mean()
            std_val = condition_data[sensor].std()
            print(f"  {sensor:20s}: {mean_val:6.1f} ± {std_val:5.1f}")
    
    return df

def create_test_scenarios():
    """Create specific test scenarios for demo purposes"""
    
    print("\n🎯 Creating Test Scenarios...")
    
    scenarios = []
    
    # Scenario 1: Healthy plant progression
    base_time = datetime.now()
    for i in range(10):
        scenarios.append({
            'timestamp': (base_time + timedelta(minutes=i*5)).strftime('%Y-%m-%d %H:%M:%S'),
            'scenario': 'healthy_progression',
            'condition': 'healthy',
            'MQ3_alcohol_ppm': 200 + np.random.normal(0, 10),
            'MQ135_air_quality_ppm': 150 + np.random.normal(0, 8),
            'MQ136_h2s_ppm': 180 + np.random.normal(0, 12),
            'MQ7_co_ppm': 120 + np.random.normal(0, 8),
            'MQ138_ethanol_ppm': 160 + np.random.normal(0, 10),
            'temperature_celsius': 28 + np.random.normal(0, 1),
            'humidity_percent': 65 + np.random.normal(0, 3),
            'soil_moisture_percent': 45 + np.random.normal(0, 2)
        })
    
    # Scenario 2: Disease onset
    for i in range(10):
        disease_progress = i / 9  # 0 to 1
        scenarios.append({
            'timestamp': (base_time + timedelta(hours=i*2)).strftime('%Y-%m-%d %H:%M:%S'),
            'scenario': 'disease_onset',
            'condition': 'disease' if disease_progress > 0.3 else 'healthy',
            'MQ3_alcohol_ppm': 200 + (disease_progress * 80) + np.random.normal(0, 15),
            'MQ135_air_quality_ppm': 150 + (disease_progress * 40) + np.random.normal(0, 10),
            'MQ136_h2s_ppm': 180 + (disease_progress * 20) + np.random.normal(0, 12),
            'MQ7_co_ppm': 120 + np.random.normal(0, 8),
            'MQ138_ethanol_ppm': 160 + (disease_progress * 70) + np.random.normal(0, 15),
            'temperature_celsius': 28 + (disease_progress * 1) + np.random.normal(0, 0.5),
            'humidity_percent': 65 + (disease_progress * 5) + np.random.normal(0, 2),
            'soil_moisture_percent': 45 + np.random.normal(0, 2)
        })
    
    scenarios_df = pd.DataFrame(scenarios)
    scenarios_filename = f"agriscent_test_scenarios_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    scenarios_df.to_csv(scenarios_filename, index=False)
    print(f"💾 Test scenarios saved: {scenarios_filename}")
    
    return scenarios_df

def load_and_test_dataset(filename):
    """Load dataset and run basic tests"""
    
    print(f"\n🔍 Loading and testing dataset: {filename}")
    
    try:
        if filename.endswith('.csv'):
            df = pd.read_csv(filename)
        elif filename.endswith('.json'):
            df = pd.read_json(filename)
        else:
            print("❌ Unsupported file format. Use .csv or .json")
            return None
        
        print(f"✅ Dataset loaded successfully!")
        print(f"📊 Shape: {df.shape}")
        print(f"📋 Columns: {list(df.columns)}")
        
        # Basic data quality checks
        print(f"\n🔍 Data Quality Checks:")
        print(f"  Missing values: {df.isnull().sum().sum()}")
        print(f"  Duplicate rows: {df.duplicated().sum()}")
        
        # Condition distribution
        print(f"\n📊 Condition Distribution:")
        print(df['condition'].value_counts())
        
        # Sample records
        print(f"\n📋 Sample Records:")
        print(df.head(3))
        
        return df
        
    except Exception as e:
        print(f"❌ Error loading dataset: {e}")
        return None

# Main execution
if __name__ == "__main__":
    print("🌱 AgriScent Sample Dataset Generator")
    print("=" * 60)
    
    # Generate comprehensive dataset
    dataset = generate_sample_dataset(
        samples_per_condition=400,  # 400 samples per condition = 2000 total
        save_format='both'  # Save as both CSV and JSON
    )
    
    # Create test scenarios
    test_scenarios = create_test_scenarios()
    
    print("\n🎉 Sample dataset generation complete!")
    print("\n📁 Files created:")
    print("  1. agriscent_dataset_YYYYMMDD_HHMMSS.csv - Main dataset")
    print("  2. agriscent_dataset_YYYYMMDD_HHMMSS.json - JSON format")  
    print("  3. agriscent_test_scenarios_YYYYMMDD_HHMMSS.csv - Test scenarios")
    
    print("\n🚀 Next steps:")
    print("  1. Use CSV file with the main AgriScent system")
    print("  2. Load in pandas: df = pd.read_csv('filename.csv')")
    print("  3. Train ML model with this realistic data")
    print("  4. Test different scenarios for demo")
    
    # Quick demo of dataset usage
    print(f"\n💡 Quick usage example:")
    print("""
    # Load the dataset
    import pandas as pd
    df = pd.read_csv('agriscent_dataset_YYYYMMDD_HHMMSS.csv')
    
    # Prepare features and labels
    feature_columns = [col for col in df.columns if 'ppm' in col or 'celsius' in col or 'percent' in col]
    X = df[feature_columns]
    y = df['condition']
    
    # Train model
    from sklearn.ensemble import RandomForestClassifier
    model = RandomForestClassifier()
    model.fit(X, y)
    
    print("Model trained successfully!")
    """)