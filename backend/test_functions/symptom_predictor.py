import joblib

model = joblib.load('disease_model.pkl')
mlb = joblib.load('symptom_encoder.pkl')
le = joblib.load('disease_encoder.pkl')

def predict_disease(symptoms):
    try:
        input_symptoms = [sym.lower().strip() for sym in symptoms]
        input_vector = mlb.transform([input_symptoms])
        prediction = model.predict(input_vector)
        return le.inverse_transform(prediction)[0]
    except Exception as e:
        return f"Error: {str(e)}"
