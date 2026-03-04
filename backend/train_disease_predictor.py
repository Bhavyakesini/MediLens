import pandas as pd
from sklearn.preprocessing import MultiLabelBinarizer, LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import joblib

df = pd.read_csv('symptoms_dataset.csv')
df['symptoms'] = df['symptoms'].apply(lambda x: x.split(','))

mlb = MultiLabelBinarizer()
X = mlb.fit_transform(df['symptoms'])

le = LabelEncoder()
y = le.fit_transform(df['disease'])

model = RandomForestClassifier()
model.fit(X, y)

joblib.dump(model, 'disease_model.pkl')
joblib.dump(mlb, 'symptom_encoder.pkl')
joblib.dump(le, 'disease_encoder.pkl')
