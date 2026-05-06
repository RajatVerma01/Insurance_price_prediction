"""
Test script for Insurance Cost Prediction API
"""

import requests
import json

# API base URL
BASE_URL = "http://localhost:5001"  # Changed from 5000 to 5001


def test_health_check():
    """Test health check endpoint"""
    print("\n" + "="*50)
    print("Testing Health Check Endpoint")
    print("="*50)
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200


def test_api_info():
    """Test API info endpoint"""
    print("\n" + "="*50)
    print("Testing API Info Endpoint")
    print("="*50)
    
    response = requests.get(f"{BASE_URL}/api/info")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200


def test_single_prediction():
    """Test single prediction endpoint"""
    print("\n" + "="*50)
    print("Testing Single Prediction")
    print("="*50)
    
    # Test data
    test_data = {
        "age": 35,
        "sex": "female",
        "bmi": 20.9,
        "children": 4,
        "smoker": "yes",
        "region": "southwest"
    }
    
    print(f"Input Data: {json.dumps(test_data, indent=2)}")
    
    response = requests.post(
        f"{BASE_URL}/predict",
        json=test_data,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"\nStatus Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    return response.status_code == 200


def test_batch_prediction():
    """Test batch prediction endpoint"""
    print("\n" + "="*50)
    print("Testing Batch Prediction")
    print("="*50)
    
    # Test data with multiple records
    test_data = {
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
            },
            {
                "age": 45,
                "sex": "male",
                "bmi": 28.5,
                "children": 2,
                "smoker": "no",
                "region": "northeast"
            }
        ]
    }
    
    print(f"Input Data: {len(test_data['records'])} records")
    
    response = requests.post(
        f"{BASE_URL}/predict/batch",
        json=test_data,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"\nStatus Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    return response.status_code == 200


def test_validation_errors():
    """Test validation error handling"""
    print("\n" + "="*50)
    print("Testing Validation Errors")
    print("="*50)
    
    # Test with missing field
    print("\n1. Testing missing field (region):")
    test_data = {
        "age": 35,
        "sex": "female",
        "bmi": 20.9,
        "children": 4,
        "smoker": "yes"
        # Missing 'region'
    }
    
    response = requests.post(
        f"{BASE_URL}/predict",
        json=test_data,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    # Test with invalid value
    print("\n2. Testing invalid value (age out of range):")
    test_data = {
        "age": 150,  # Invalid age
        "sex": "female",
        "bmi": 20.9,
        "children": 4,
        "smoker": "yes",
        "region": "southwest"
    }
    
    response = requests.post(
        f"{BASE_URL}/predict",
        json=test_data,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    return True


def test_different_scenarios():
    """Test predictions with different scenarios"""
    print("\n" + "="*50)
    print("Testing Different Scenarios")
    print("="*50)
    
    scenarios = [
        {
            "name": "Young Non-Smoker",
            "data": {
                "age": 25,
                "sex": "male",
                "bmi": 22.0,
                "children": 0,
                "smoker": "no",
                "region": "northeast"
            }
        },
        {
            "name": "Middle-Aged Smoker",
            "data": {
                "age": 45,
                "sex": "female",
                "bmi": 30.0,
                "children": 2,
                "smoker": "yes",
                "region": "southwest"
            }
        },
        {
            "name": "Senior Non-Smoker",
            "data": {
                "age": 60,
                "sex": "male",
                "bmi": 28.0,
                "children": 3,
                "smoker": "no",
                "region": "southeast"
            }
        }
    ]
    
    for scenario in scenarios:
        print(f"\n{scenario['name']}:")
        response = requests.post(
            f"{BASE_URL}/predict",
            json=scenario['data'],
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                print(f"  Predicted Cost: {result['prediction']['formatted']}")
            else:
                print(f"  Error: {result.get('message')}")
        else:
            print(f"  Request failed with status code: {response.status_code}")
    
    return True


def run_all_tests():
    """Run all tests"""
    print("\n" + "="*70)
    print("🧪 INSURANCE COST PREDICTION API - TEST SUITE")
    print("="*70)
    
    tests = [
        ("Health Check", test_health_check),
        ("API Info", test_api_info),
        ("Single Prediction", test_single_prediction),
        ("Batch Prediction", test_batch_prediction),
        ("Validation Errors", test_validation_errors),
        ("Different Scenarios", test_different_scenarios)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, "✓ PASSED" if success else "✗ FAILED"))
        except requests.exceptions.ConnectionError:
            results.append((test_name, "✗ FAILED - Cannot connect to API"))
            print(f"\n⚠ Error: Cannot connect to {BASE_URL}")
            print("Please make sure the Flask API is running:")
            print("  python app.py")
            break
        except Exception as e:
            results.append((test_name, f"✗ FAILED - {str(e)}"))
    
    # Print summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    for test_name, result in results:
        print(f"{test_name:.<50} {result}")
    print("="*70 + "\n")


if __name__ == "__main__":
    run_all_tests()
