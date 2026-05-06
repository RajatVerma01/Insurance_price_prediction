"""
Insurance Cost Prediction API
Flask application for predicting insurance charges based on customer attributes
"""

from flask import Flask, request, jsonify, render_template
import pandas as pd
import joblib
import numpy as np
import os

app = Flask(__name__)

# Load the trained model
MODEL_PATH = 'best_insurance_model.pkl'

try:
    model = joblib.load(MODEL_PATH)
    print(f"✓ Model loaded successfully from {MODEL_PATH}")
except Exception as e:
    print(f"✗ Error loading model: {e}")
    model = None


# Define valid values for categorical features
VALID_VALUES = {
    'sex': ['male', 'female'],
    'smoker': ['yes', 'no'],
    'region': ['southwest', 'southeast', 'northwest', 'northeast']
}


@app.route('/')
def home():
    """Home page with API documentation"""
    return render_template('index.html')


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'model_path': MODEL_PATH
    }), 200


@app.route('/predict', methods=['POST'])
def predict():
    """
    Predict insurance charges
    
    Expected JSON input:
    {
        "age": 35,
        "sex": "female",
        "bmi": 20.9,
        "children": 4,
        "smoker": "yes",
        "region": "southwest"
    }
    """
    try:
        # Check if model is loaded
        if model is None:
            return jsonify({
                'error': 'Model not loaded',
                'message': 'The prediction model could not be loaded'
            }), 500
        
        # Get JSON data from request
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': 'No data provided',
                'message': 'Please provide JSON data in the request body'
            }), 400
        
        # Validate required fields
        required_fields = ['age', 'sex', 'bmi', 'children', 'smoker', 'region']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return jsonify({
                'error': 'Missing required fields',
                'missing_fields': missing_fields,
                'required_fields': required_fields
            }), 400
        
        # Validate data types and ranges
        validation_errors = validate_input(data)
        if validation_errors:
            return jsonify({
                'error': 'Validation failed',
                'validation_errors': validation_errors
            }), 400
        
        # Create DataFrame with the input data
        input_df = pd.DataFrame({
            'age': [int(data['age'])],
            'sex': [data['sex'].lower()],
            'bmi': [float(data['bmi'])],
            'children': [int(data['children'])],
            'smoker': [data['smoker'].lower()],
            'region': [data['region'].lower()]
        })
        
        # Make prediction
        prediction = model.predict(input_df)
        predicted_charge = round(float(prediction[0]), 2)
        
        # Return prediction result
        return jsonify({
            'success': True,
            'input_data': {
                'age': int(data['age']),
                'sex': data['sex'].lower(),
                'bmi': float(data['bmi']),
                'children': int(data['children']),
                'smoker': data['smoker'].lower(),
                'region': data['region'].lower()
            },
            'prediction': {
                'insurance_charge': predicted_charge,
                'currency': 'USD',
                'formatted': f"${predicted_charge:,.2f}"
            }
        }), 200
        
    except ValueError as ve:
        return jsonify({
            'error': 'Invalid data type',
            'message': str(ve)
        }), 400
    except Exception as e:
        return jsonify({
            'error': 'Prediction failed',
            'message': str(e)
        }), 500


@app.route('/predict/batch', methods=['POST'])
def predict_batch():
    """
    Predict insurance charges for multiple records
    
    Expected JSON input:
    {
        "records": [
            {"age": 35, "sex": "female", "bmi": 20.9, "children": 4, "smoker": "yes", "region": "southwest"},
            {"age": 28, "sex": "male", "bmi": 33.0, "children": 3, "smoker": "no", "region": "southeast"}
        ]
    }
    """
    try:
        # Check if model is loaded
        if model is None:
            return jsonify({
                'error': 'Model not loaded',
                'message': 'The prediction model could not be loaded'
            }), 500
        
        # Get JSON data from request
        data = request.get_json()
        
        if not data or 'records' not in data:
            return jsonify({
                'error': 'No records provided',
                'message': 'Please provide a "records" array in the request body'
            }), 400
        
        records = data['records']
        
        if not isinstance(records, list) or len(records) == 0:
            return jsonify({
                'error': 'Invalid records format',
                'message': 'Records must be a non-empty array'
            }), 400
        
        # Validate and process each record
        results = []
        errors = []
        
        for idx, record in enumerate(records):
            try:
                # Validate required fields
                required_fields = ['age', 'sex', 'bmi', 'children', 'smoker', 'region']
                missing_fields = [field for field in required_fields if field not in record]
                
                if missing_fields:
                    errors.append({
                        'record_index': idx,
                        'error': 'Missing required fields',
                        'missing_fields': missing_fields
                    })
                    continue
                
                # Validate data
                validation_errors = validate_input(record)
                if validation_errors:
                    errors.append({
                        'record_index': idx,
                        'error': 'Validation failed',
                        'validation_errors': validation_errors
                    })
                    continue
                
                # Create DataFrame
                input_df = pd.DataFrame({
                    'age': [int(record['age'])],
                    'sex': [record['sex'].lower()],
                    'bmi': [float(record['bmi'])],
                    'children': [int(record['children'])],
                    'smoker': [record['smoker'].lower()],
                    'region': [record['region'].lower()]
                })
                
                # Make prediction
                prediction = model.predict(input_df)
                predicted_charge = round(float(prediction[0]), 2)
                
                results.append({
                    'record_index': idx,
                    'input_data': {
                        'age': int(record['age']),
                        'sex': record['sex'].lower(),
                        'bmi': float(record['bmi']),
                        'children': int(record['children']),
                        'smoker': record['smoker'].lower(),
                        'region': record['region'].lower()
                    },
                    'prediction': {
                        'insurance_charge': predicted_charge,
                        'formatted': f"${predicted_charge:,.2f}"
                    }
                })
                
            except Exception as e:
                errors.append({
                    'record_index': idx,
                    'error': str(e)
                })
        
        return jsonify({
            'success': True,
            'total_records': len(records),
            'successful_predictions': len(results),
            'failed_predictions': len(errors),
            'results': results,
            'errors': errors if errors else None
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': 'Batch prediction failed',
            'message': str(e)
        }), 500


def validate_input(data):
    """Validate input data"""
    errors = []
    
    # Validate age
    try:
        age = int(data['age'])
        if age < 18 or age > 100:
            errors.append('Age must be between 18 and 100')
    except (ValueError, TypeError):
        errors.append('Age must be a valid integer')
    
    # Validate sex
    if data['sex'].lower() not in VALID_VALUES['sex']:
        errors.append(f"Sex must be one of: {', '.join(VALID_VALUES['sex'])}")
    
    # Validate BMI
    try:
        bmi = float(data['bmi'])
        if bmi < 10 or bmi > 60:
            errors.append('BMI must be between 10 and 60')
    except (ValueError, TypeError):
        errors.append('BMI must be a valid number')
    
    # Validate children
    try:
        children = int(data['children'])
        if children < 0 or children > 10:
            errors.append('Children must be between 0 and 10')
    except (ValueError, TypeError):
        errors.append('Children must be a valid integer')
    
    # Validate smoker
    if data['smoker'].lower() not in VALID_VALUES['smoker']:
        errors.append(f"Smoker must be one of: {', '.join(VALID_VALUES['smoker'])}")
    
    # Validate region
    if data['region'].lower() not in VALID_VALUES['region']:
        errors.append(f"Region must be one of: {', '.join(VALID_VALUES['region'])}")
    
    return errors


@app.route('/api/info', methods=['GET'])
def api_info():
    """Get API information and valid values"""
    return jsonify({
        'api_version': '1.0.0',
        'model': 'Insurance Cost Prediction',
        'endpoints': {
            '/': 'Home page with documentation',
            '/health': 'Health check endpoint',
            '/predict': 'Single prediction endpoint (POST)',
            '/predict/batch': 'Batch prediction endpoint (POST)',
            '/api/info': 'API information'
        },
        'required_fields': ['age', 'sex', 'bmi', 'children', 'smoker', 'region'],
        'valid_values': VALID_VALUES,
        'data_ranges': {
            'age': '18-100',
            'bmi': '10-60',
            'children': '0-10'
        }
    }), 200


if __name__ == '__main__':
    # Check if model file exists
    if not os.path.exists(MODEL_PATH):
        print(f"⚠ Warning: Model file '{MODEL_PATH}' not found!")
        print("Please ensure the model is trained and saved before running the API.")
    
    # Run the Flask app
    PORT = 5001  # Changed from 5000 to avoid conflict with AirPlay
    print("\n" + "="*50)
    print("🚀 Insurance Cost Prediction API")
    print("="*50)
    print(f"Model: {MODEL_PATH}")
    print(f"Status: {'✓ Loaded' if model else '✗ Not Loaded'}")
    print(f"URL: http://localhost:{PORT}")
    print("="*50 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=PORT)
