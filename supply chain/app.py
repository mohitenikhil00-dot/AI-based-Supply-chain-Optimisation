import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error
import joblib
import sqlite3
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import numpy as np
# Create database and tables
conn = sqlite3.connect('supply_chain.db')
cursor = conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS inventory (
        material_type TEXT, 
        material_quantity INTEGER
    )
''')
cursor.execute('''
    CREATE TABLE IF NOT EXISTS supply (
        supplier_name TEXT, 
        supplier_mail_id TEXT, 
        material_type TEXT, 
        quantity INTEGER
    )
''')
cursor.execute('''
    CREATE TABLE IF NOT EXISTS material_demand (
        material_type TEXT, 
        GDP REAL, 
        unemployment_rate REAL, 
        inflation_rate REAL, 
        temperature REAL, 
        humidity REAL
    )
''')
conn.commit()

# Insert data into tables
inventory_data = [('plastic', 20), ('glass', 13), ('metal', 50)]
supply_data = [
    ('Nikhil', 'mohitnikhil00@gmail.com', 'plastic', 50),
    ('John', 'vivekmohit383@gmail.com', 'glass', 100),
    ('Bob', '180@gmail.com', 'metal', 150)
]
cursor.executemany('INSERT INTO inventory VALUES (?, ?)', inventory_data)
cursor.executemany('INSERT INTO supply VALUES (?, ?, ?, ?)', supply_data)
conn.commit()

# Extract data from Google ( dummy implementation )
def extract_data(*args):
    return (2.5, 3.5, 2.0, 25, 60)  # dummy data

GDP, unemployment_rate, inflation_rate, temperature, humidity = extract_data()

# Insert data into material_demand table
material_demand_data = [
    ('plastic', GDP, unemployment_rate, inflation_rate, temperature, humidity),
    ('metal', GDP, unemployment_rate, inflation_rate, temperature, humidity),
    ('glass', GDP, unemployment_rate, inflation_rate, temperature, humidity)
]
cursor.executemany('INSERT INTO material_demand VALUES (?, ?, ?, ?, ?, ?)', material_demand_data)
conn.commit()

# Train ML model ( dummy implementation )
df = pd.DataFrame({
    'GDP': [2.5, 2.6, 2.7],
    'unemployment_rate': [3.5, 3.4, 3.3],
    'inflation_rate': [2.0, 2.1, 2.2],
    'temperature': [25, 26, 27],
    'humidity': [60, 61, 62],
    'demand': [100, 120, 140]
})
X = df[['GDP', 'unemployment_rate', 'inflation_rate', 'temperature', 'humidity']]
y = df['demand']
model = RandomForestRegressor()
model.fit(X, y)
joblib.dump(model, 'material_demand_model.pkl')

# Predict material demand
model = joblib.load('material_demand_model.pkl')
cursor.execute('SELECT * FROM material_demand')
material_demand_data = cursor.fetchall()
predicted_demands = {}
for row in material_demand_data:
    material_type = row[0]
    features = np.array([row[1:]]).reshape(1, -1)
    predicted_demand = model.predict(features)[0]
    predicted_demands[material_type] = predicted_demand

# Send mail to suppliers
cursor.execute('SELECT * FROM supply')
supply_data = cursor.fetchall()
sender_mail_id = 'mohitnikhil00@gmail.com'
for row in supply_data:
    supplier_name = row[0]
    supplier_mail_id = row[1]
    material_type = row[2]
    quantity = row[3]
    predicted_demand = predicted_demands.get(material_type, 0)
    if predicted_demand > quantity:
        msg = MIMEMultipart()
        msg['From'] = sender_mail_id
        msg['To'] = supplier_mail_id
        msg['Subject'] = 'Material Demand'
        body = f'Dear {supplier_name}, we have required {material_type} with quantity {predicted_demand - quantity}.'
        msg.attach(MIMEText(body, 'plain'))
        # server = smtplib.SMTP('smtp.gmail.com', 587)
        # server.starttls()
        # server.login(sender_mail_id, 'your_password')
        # server.sendmail(sender_mail_id, supplier_mail_id, msg.as_string())
        # server.quit()
        print(f'Sending mail to {supplier_mail_id}')

conn.close()