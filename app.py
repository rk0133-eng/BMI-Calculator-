from flask import Flask, request, jsonify
from flask_cors import CORS
import math

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

def calculate_bmi(weight, height):
    """Calculate BMI given weight in kg and height in cm"""
    height_m = height / 100  # Convert cm to meters
    bmi = weight / (height_m ** 2)
    return round(bmi, 2)

def get_bmi_category(bmi, age):
    """Determine BMI category based on BMI value and age"""
    if age < 20:
        # For children and teens, BMI categories are different
        # This is a simplified version
        if bmi < 18.5:
            return "Underweight"
        elif 18.5 <= bmi < 25:
            return "Healthy weight"
        elif 25 <= bmi < 30:
            return "Overweight"
        else:
            return "Obese"
    else:
        # Adult BMI categories
        if bmi < 18.5:
            return "Underweight"
        elif 18.5 <= bmi < 25:
            return "Normal weight"
        elif 25 <= bmi < 30:
            return "Overweight"
        elif 30 <= bmi < 35:
            return "Obese Class I"
        elif 35 <= bmi < 40:
            return "Obese Class II"
        else:
            return "Obese Class III"

def get_health_tips(category):
    """Provide health tips based on BMI category"""
    tips = {
        "Underweight": "Consider consulting a healthcare provider about healthy weight gain strategies. Focus on nutrient-dense foods and strength training.",
        "Normal weight": "Great job! Maintain your healthy lifestyle with balanced nutrition and regular physical activity.",
        "Healthy weight": "Great job! Maintain your healthy lifestyle with balanced nutrition and regular physical activity.",
        "Overweight": "Consider incorporating more physical activity and focusing on portion control. Small changes can make a big difference.",
        "Obese Class I": "It's recommended to consult with a healthcare provider about a weight management plan. Focus on sustainable lifestyle changes.",
        "Obese Class II": "Please consult with a healthcare provider for a comprehensive health assessment and personalized weight management plan.",
        "Obese Class III": "It's important to work closely with healthcare professionals for a safe and effective weight management approach."    }
    return tips.get(category, "Maintain a balanced diet and regular exercise routine.")

def convert_height_to_cm(feet, inches):
    """Convert height from feet and inches to centimeters"""
    # 1 foot = 30.48 cm, 1 inch = 2.54 cm
    total_cm = (feet * 30.48) + (inches * 2.54)
    return round(total_cm, 1)

@app.route('/')
def home():
    return jsonify({
        "message": "BMI Calculator API",
        "endpoints": {
            "/api/calculate": "POST - Calculate BMI",
            "/api/health": "GET - API health check",
            "/api/convert-height": "POST - Convert height from feet/inches to cm"
        },
        "usage": {
            "bmi_calculation": {
                "method": "POST",
                "url": "/api/calculate",
                "body": {
                    "weight": "weight in kg",
                    "height": "height in cm",
                    "age": "age in years"
                }
            },
            "height_conversion": {
                "method": "POST",
                "url": "/api/convert-height",
                "body": {
                    "feet": "feet value",
                    "inches": "inches value"
                }
            }
        }
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "message": "API is running"})

@app.route('/api/calculate', methods=['POST'])
def calculate():
    try:
        # Get data from request
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        required_fields = ['weight', 'height', 'age']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Parse and validate values
        try:
            weight = float(data['weight'])
            height = float(data['height'])
            age = int(data['age'])
        except ValueError:
            return jsonify({"error": "Invalid input values. Please provide numeric values."}), 400
        
        # Validate ranges
        if weight <= 0 or weight > 500:
            return jsonify({"error": "Weight must be between 0 and 500 kg"}), 400
        
        if height <= 0 or height > 300:
            return jsonify({"error": "Height must be between 0 and 300 cm"}), 400
        
        if age <= 0 or age > 120:
            return jsonify({"error": "Age must be between 0 and 120 years"}), 400
        
        # Calculate BMI
        bmi = calculate_bmi(weight, height)
        category = get_bmi_category(bmi, age)
        health_tip = get_health_tips(category)
        
        # Prepare response
        response = {
            "bmi": bmi,
            "category": category,
            "health_tip": health_tip,
            "input": {
                "weight": weight,
                "height": height,
                "age": age
            }
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        return jsonify({"error": f"An error occurred: {str(e)}"}), 500

@app.route('/api/convert-height', methods=['POST'])
def convert_height():
    try:
        # Get data from request
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Validate required fields
        required_fields = ['feet', 'inches']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Parse and validate values
        try:
            feet = float(data['feet'])
            inches = float(data['inches'])
        except ValueError:
            return jsonify({"error": "Invalid input values. Please provide numeric values."}), 400
        
        # Validate ranges
        if feet < 0 or feet > 10:
            return jsonify({"error": "Feet must be between 0 and 10"}), 400
        
        if inches < 0 or inches >= 12:
            return jsonify({"error": "Inches must be between 0 and 11.9"}), 400
        
        if feet == 0 and inches == 0:
            return jsonify({"error": "Please provide at least feet or inches"}), 400
        
        # Convert height
        height_cm = convert_height_to_cm(feet, inches)
        
        # Prepare response
        response = {
            "height_cm": height_cm,
            "input": {
                "feet": feet,
                "inches": inches
            },
            "formatted": f"{feet}' {inches}\" = {height_cm} cm"
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        return jsonify({"error": f"An error occurred: {str(e)}"}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({"error": "Method not allowed"}), 405

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
