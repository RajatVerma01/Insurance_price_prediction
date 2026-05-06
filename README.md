# 🏥 Insurance Cost Prediction API

A Flask-based REST API for predicting insurance costs using machine learning. This project uses a trained model to predict insurance charges based on customer attributes.

## 📋 Features

- ✅ Single prediction endpoint
- ✅ Batch prediction endpoint
- ✅ Input validation
- ✅ Interactive web interface
- ✅ Comprehensive API documentation
- ✅ Health check endpoint
- ✅ Error handling

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip

### Installation

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Ensure the model file exists:**
Make sure `best_insurance_model.pkl` is in the project root directory.

3. **Run the Flask API:**
```bash
python app.py
```

The API will start on `http://localhost:5001`

> **Note:** Port changed from 5000 to 5001 to avoid conflicts with macOS AirPlay Receiver.

### Access the Web Interface

Open your browser and navigate to:
```
http://localhost:5001
```

> **Note:** Port 5001 is used instead of 5000 to avoid conflicts with macOS AirPlay Receiver.

## 📡 API Endpoints

### 1. Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_path": "best_insurance_model.pkl"
}
```

### 2. Single Prediction
```http
POST /predict
Content-Type: application/json
```

**Request Body:**
```json
{
  "age": 35,
  "sex": "female",
  "bmi": 20.9,
  "children": 4,
  "smoker": "yes",
  "region": "southwest"
}
```

**Response:**
```json
{
  "success": true,
  "input_data": {
    "age": 35,
    "sex": "female",
    "bmi": 20.9,
    "children": 4,
    "smoker": "yes",
    "region": "southwest"
  },
  "prediction": {
    "insurance_charge": 12345.67,
    "currency": "USD",
    "formatted": "$12,345.67"
  }
}
```

### 3. Batch Prediction
```http
POST /predict/batch
Content-Type: application/json
```

**Request Body:**
```json
{
  "records": [
    {
      "age": 35,
      "sex": "female",
      "bmi": 20.9,
      "children": 4,
      "smoker": "yes",
      "region": "southwest"
    },
    {
      "age": 28,
      "sex": "male",
      "bmi": 33.0,
      "children": 3,
      "smoker": "no",
      "region": "southeast"
    }
  ]
}
```

**Response:**
```json
{
  "success": true,
  "total_records": 2,
  "successful_predictions": 2,
  "failed_predictions": 0,
  "results": [
    {
      "record_index": 0,
      "input_data": {...},
      "prediction": {
        "insurance_charge": 12345.67,
        "formatted": "$12,345.67"
      }
    },
    ...
  ],
  "errors": null
}
```

### 4. API Information
```http
GET /api/info
```

**Response:**
```json
{
  "api_version": "1.0.0",
  "model": "Insurance Cost Prediction",
  "endpoints": {...},
  "required_fields": ["age", "sex", "bmi", "children", "smoker", "region"],
  "valid_values": {
    "sex": ["male", "female"],
    "smoker": ["yes", "no"],
    "region": ["southwest", "southeast", "northwest", "northeast"]
  },
  "data_ranges": {
    "age": "18-100",
    "bmi": "10-60",
    "children": "0-10"
  }
}
```

## 🧪 Testing

Run the test suite to verify all endpoints:

```bash
python test_api.py
```

This will test:
- Health check endpoint
- API info endpoint
- Single prediction
- Batch prediction
- Validation errors
- Different prediction scenarios

## 📊 Input Features

| Feature | Type | Valid Values | Description |
|---------|------|--------------|-------------|
| age | integer | 18-100 | Age of the person |
| sex | string | male, female | Gender |
| bmi | float | 10-60 | Body Mass Index |
| children | integer | 0-10 | Number of children |
| smoker | string | yes, no | Smoking status |
| region | string | southwest, southeast, northwest, northeast | US region |

## 🔧 Using cURL

### Single Prediction
```bash
curl -X POST http://localhost:5001/predict \
  -H "Content-Type: application/json" \
  -d '{
    "age": 35,
    "sex": "female",
    "bmi": 20.9,
    "children": 4,
    "smoker": "yes",
    "region": "southwest"
  }'
```

### Batch Prediction
```bash
curl -X POST http://localhost:5001/predict/batch \
  -H "Content-Type: application/json" \
  -d '{
    "records": [
      {
        "age": 35,
        "sex": "female",
        "bmi": 20.9,
        "children": 4,
        "smoker": "yes",
        "region": "southwest"
      },
      {
        "age": 28,
        "sex": "male",
        "bmi": 33.0,
        "children": 3,
        "smoker": "no",
        "region": "southeast"
      }
    ]
  }'
```

## 🐍 Using Python

```python
import requests
import json

# Single prediction
url = "http://localhost:5001/predict"
data = {
    "age": 35,
    "sex": "female",
    "bmi": 20.9,
    "children": 4,
    "smoker": "yes",
    "region": "southwest"
}

response = requests.post(url, json=data)
result = response.json()

if result['success']:
    print(f"Predicted Cost: {result['prediction']['formatted']}")
else:
    print(f"Error: {result['message']}")
```

## ⚠️ Error Handling

The API provides detailed error messages for:

- Missing required fields
- Invalid data types
- Out-of-range values
- Invalid categorical values
- Model loading errors

**Example Error Response:**
```json
{
  "error": "Validation failed",
  "validation_errors": [
    "Age must be between 18 and 100",
    "Sex must be one of: male, female"
  ]
}
```

## 📁 Project Structure

```
.
├── app.py                          # Flask API application
├── test_api.py                     # API test suite
├── best_insurance_model.pkl        # Trained ML model
├── insurance.csv                   # Dataset
├── project_insurance.ipynb         # Model training notebook
├── insurance.ipynb                 # Testing notebook
├── requirements.txt                # Python dependencies
├── templates/
│   └── index.html                  # Web interface
└── README.md                       # This file
```

## 🔒 Security Notes

- This is a development server. For production, use a production WSGI server like Gunicorn
- Add authentication/authorization for production use
- Implement rate limiting
- Add HTTPS support
- Validate and sanitize all inputs

## 📝 Model Information

The model was trained on the `insurance.csv` dataset containing 1,338 records with the following features:
- Age, Sex, BMI, Children, Smoker status, Region
- Target variable: Insurance charges (USD)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is for educational purposes.

## 🐛 Troubleshooting

### Model not loading
- Ensure `best_insurance_model.pkl` exists in the project root
- Check that the model was trained with the same scikit-learn version

### API not starting
- Check if port 5000 is already in use
- Verify all dependencies are installed: `pip install -r requirements.txt`

### Prediction errors
- Verify all required fields are provided
- Check that values are within valid ranges
- Ensure categorical values match exactly (case-insensitive)

## 📞 Support

For issues or questions, please open an issue in the repository.

---

**Made with ❤️ using Flask and scikit-learn**
