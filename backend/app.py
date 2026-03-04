from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
import psycopg2
from io import BytesIO

# Prediction imports
from test_functions.kidney import predict_kidney
from test_functions.pneumonia import predict_pneumonia
from test_functions.drug import predict_drug
from test_functions.skin import predict_skin
from test_functions.drug_pdf import extract_drugs_from_pdf
from test_functions.symptom_predictor import predict_disease

# Auth
from auth import register_user, validate_user

app = Flask(__name__)
CORS(app)

# Upload folder
UPLOAD_FOLDER = os.path.join(os.getcwd(), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# PostgreSQL connection
def get_db_connection():
    return psycopg2.connect(
        host="localhost",
        database="medilens",
        user="postgres",
        password="Kesini@95",
        port="5432"
    )

# Save test result to DB
def save_test_result(user_email, test_type, image_bytes, result_text):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO test_history (user_email, test_type, image, result)
            VALUES (%s, %s, %s, %s)
        """, (user_email, test_type, psycopg2.Binary(image_bytes), result_text))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print("🔥 Error saving test result to DB:", e)

# Unified prediction + history handler
def handle_prediction(request, predict_func, test_type):
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image uploaded'}), 400

        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)

        # Run model prediction
        prediction = predict_func(filepath)

        # Save to DB if user is logged in
        email = request.form.get('email')
        if email:
            with open(filepath, 'rb') as f:
                image_bytes = f.read()
            save_test_result(email, test_type, image_bytes, prediction)

        # Cleanup
        os.remove(filepath)
        return jsonify({'prediction': prediction})
    except Exception as e:
        print(f"🔥 {test_type} prediction error:", e)
        return jsonify({'error': str(e)}), 500

# ----------- Prediction Routes -----------

@app.route('/predict/kidney', methods=['POST'])
def predict_kidney_route():
    return handle_prediction(request, predict_kidney, "Kidney")

@app.route('/predict/pneumonia', methods=['POST'])
def predict_pneumonia_route():
    return handle_prediction(request, predict_pneumonia, "Pneumonia")

@app.route('/predict/drug', methods=['POST'])
def predict_drug_route():
    return handle_prediction(request, predict_drug, "Drug")

@app.route('/predict/skin', methods=['POST'])
def predict_skin_route():
    return handle_prediction(request, predict_skin, "Skin Cancer")

@app.route('/predict/drug-pdf', methods=['POST'])
def predict_drug_from_pdf():
    try:
        file = request.files['file']
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(file_path)

        result = extract_drugs_from_pdf(file_path)

        if not result:
            return jsonify({'result': 'No drug levels found'}), 200

        findings = []
        for drug, level in result.items():
            status = 'High drug detected' if level > 2.0 else 'Drug detected'
            findings.append({'drug': drug, 'level': level, 'status': status})
        return jsonify({'result': findings}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/predict/symptoms', methods=['POST'])
def predict_disease_from_symptoms():
    try:
        symptoms = request.json.get('symptoms', [])
        prediction = predict_disease(symptoms)
        return jsonify({'disease': prediction}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ----------- Auth Routes -----------

@app.route('/signup', methods=['POST'])
def signup():
    try:
        data = request.json
        success = register_user(data['username'], data['email'], data['password'])
        return jsonify({'success': success})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.json
        user = validate_user(data['email'], data['password'])
        if user:
            return jsonify({
                'success': True,
                'username': user['username'],
                'email': user['email']
            })
        else:
            return jsonify({'success': False})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ----------- History Route -----------

@app.route('/history', methods=['POST'])
def get_history():
    try:
        email = request.json.get('email')
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT id, test_type, uploaded_at, result
            FROM test_history
            WHERE user_email = %s
            ORDER BY uploaded_at DESC
        """, (email,))
        rows = cur.fetchall()
        cur.close()
        conn.close()

        history = []
        for row in rows:
            history.append({
                'id': row[0],
                'test_type': row[1],
                'uploaded_at': row[2].strftime("%Y-%m-%d %H:%M:%S"),
                'result': row[3]
            })

        return jsonify({'history': history})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ----------- Serve Images -----------

@app.route('/image/<int:image_id>', methods=['GET'])
def get_image(image_id):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT image FROM test_history WHERE id = %s", (image_id,))
        row = cur.fetchone()
        cur.close()
        conn.close()

        if row and row[0]:
            return send_file(BytesIO(row[0]), mimetype='image/jpeg')
        else:
            return jsonify({'error': 'Image not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ----------- Start Server -----------

if __name__ == '__main__':
    app.run(debug=True)
