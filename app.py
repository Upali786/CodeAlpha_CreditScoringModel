from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3
import joblib
import pandas as pd
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import os
import json

app = Flask(__name__)
app.secret_key = 'codealpha_secret_key_super_secure'

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        hashed_password = generate_password_hash(password)
        
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO users (username, email, password) VALUES (?, ?, ?)',
                         (username, email, hashed_password))
            conn.commit()
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or Email already exists.', 'danger')
        finally:
            conn.close()
            
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['email'] = user['email']
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db_connection()
    total_predictions = conn.execute('SELECT COUNT(*) FROM predictions').fetchone()[0]
    good_credit = conn.execute('SELECT COUNT(*) FROM predictions WHERE credit_status = "Approved"').fetchone()[0]
    bad_credit = conn.execute('SELECT COUNT(*) FROM predictions WHERE credit_status = "Rejected"').fetchone()[0]
    
    # recent predictions
    recent_preds = conn.execute('SELECT * FROM predictions ORDER BY timestamp DESC LIMIT 5').fetchall()
    conn.close()
    
    model_accuracy = "Loading..."
    if os.path.exists('models/best_model.pkl'):
        model_data = joblib.load('models/best_model.pkl')
        model_accuracy = f"{model_data.get('metrics', {}).get('Accuracy', 0) * 100:.2f}%"
        
    return render_template('dashboard.html', 
                           total_predictions=total_predictions,
                           good_credit=good_credit,
                           bad_credit=bad_credit,
                           recent_preds=recent_preds,
                           model_accuracy=model_accuracy)

@app.route('/prediction', methods=['GET', 'POST'])
@login_required
def prediction():
    result = None
    if request.method == 'POST':
        try:
            # Form Data
            form_data = request.form.to_dict()
            
            # Numeric conversion
            age = int(form_data.get('Age', 0))
            annual_income = float(form_data.get('Annual_Income', 0))
            monthly_income = float(form_data.get('Monthly_Income', 0))
            savings_balance = float(form_data.get('Savings_Balance', 0))
            existing_loans = int(form_data.get('Existing_Loans', 0))
            debt_amount = float(form_data.get('Debt_Amount', 0))
            emi_amount = float(form_data.get('EMI_Amount', 0))
            credit_utilization = float(form_data.get('Credit_Utilization', 0))
            number_of_credit_cards = int(form_data.get('Number_of_Credit_Cards', 0))
            late_payments = int(form_data.get('Late_Payments', 0))
            
            # Categorical strings
            gender = form_data.get('Gender', 'Other')
            marital_status = form_data.get('Marital_Status', 'Single')
            employment_type = form_data.get('Employment_Type', 'Salaried')
            payment_history = form_data.get('Payment_History', 'Average')
            
            # Load model
            model_path = 'models/best_model.pkl'
            if not os.path.exists(model_path):
                flash("Model not trained yet. Please run train_model.py", "danger")
                return render_template('prediction.html')
                
            model_data = joblib.load(model_path)
            model = model_data['model']
            scaler = model_data['scaler']
            encoders = model_data['encoders']
            
            # Encode categoricals using saved encoders
            def safe_encode(col_name, val):
                if col_name in encoders:
                    le = encoders[col_name]
                    # if unseen label, default to 0 to prevent crash
                    if val in le.classes_:
                        return le.transform([val])[0]
                    else:
                        return 0
                return val

            encoded_gender = safe_encode('Gender', gender)
            encoded_marital = safe_encode('Marital_Status', marital_status)
            encoded_employment = safe_encode('Employment_Type', employment_type)
            encoded_payment = safe_encode('Payment_History', payment_history)
            
            # Feature ordering MUST match training:
            # Age, Gender, Marital_Status, Employment_Type, Annual_Income, Monthly_Income, 
            # Savings_Balance, Existing_Loans, Debt_Amount, EMI_Amount, Credit_Utilization, 
            # Number_of_Credit_Cards, Payment_History, Late_Payments
            input_df = pd.DataFrame([{
                'Age': age,
                'Gender': encoded_gender,
                'Marital_Status': encoded_marital,
                'Employment_Type': encoded_employment,
                'Annual_Income': annual_income,
                'Monthly_Income': monthly_income,
                'Savings_Balance': savings_balance,
                'Existing_Loans': existing_loans,
                'Debt_Amount': debt_amount,
                'EMI_Amount': emi_amount,
                'Credit_Utilization': credit_utilization,
                'Number_of_Credit_Cards': number_of_credit_cards,
                'Payment_History': encoded_payment,
                'Late_Payments': late_payments
            }])
            
            scaled_input = scaler.transform(input_df)
            pred = model.predict(scaled_input)[0]
            prob = model.predict_proba(scaled_input)[0][1] if hasattr(model, 'predict_proba') else float(pred)
            
            # Calculate credit score (300 - 850) and other metrics for display
            credit_score = int(300 + (550 * prob))
            risk_percentage = (1 - prob) * 100
            approval_probability = prob * 100
            credit_status = "Approved" if pred == 1 else "Rejected"
            loan_recommendation = "Highly Recommended" if prob > 0.8 else ("Moderate Risk" if prob > 0.5 else "Not Recommended")
            
            result = {
                'credit_score': credit_score,
                'risk_percentage': round(risk_percentage, 2),
                'approval_probability': round(approval_probability, 2),
                'credit_status': credit_status,
                'loan_recommendation': loan_recommendation
            }
            
            # Save to DB
            conn = get_db_connection()
            conn.execute("""
                INSERT INTO predictions (
                    username, age, gender, marital_status, employment_type, annual_income, 
                    monthly_income, savings_balance, existing_loans, debt_amount, emi_amount, 
                    credit_utilization, number_of_credit_cards, payment_history, late_payments, 
                    credit_score, risk_percentage, approval_probability, credit_status, loan_recommendation
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (session['username'], age, gender, marital_status, employment_type, annual_income, 
                  monthly_income, savings_balance, existing_loans, debt_amount, emi_amount, 
                  credit_utilization, number_of_credit_cards, payment_history, late_payments, 
                  credit_score, risk_percentage, approval_probability, credit_status, loan_recommendation))
            conn.commit()
            conn.close()
            
        except Exception as e:
            flash(f"Error making prediction: {str(e)}", "danger")
            print(f"Error: {e}")

    return render_template('prediction.html', result=result)

@app.route('/analytics')
@login_required
def analytics():
    model_data = None
    if os.path.exists('models/best_model.pkl'):
        model_data = joblib.load('models/best_model.pkl')
    
    # Default values if model not trained
    metrics = model_data['metrics'] if model_data else {
        'Accuracy': 0, 'Precision': 0, 'Recall': 0, 'F1 Score': 0, 'ROC-AUC Score': 0
    }
    model_name = model_data['model_name'] if model_data else "No Model Trained"
    
    # Conf matrix for chart
    cm = metrics.get('Confusion Matrix', [[0,0],[0,0]]) if model_data else [[0,0],[0,0]]
    
    return render_template('analytics.html', metrics=metrics, model_name=model_name, cm_json=json.dumps(cm))

@app.route('/history')
@login_required
def history():
    conn = get_db_connection()
    # Fetch user's own history
    predictions = conn.execute('SELECT * FROM predictions WHERE username = ? ORDER BY timestamp DESC', (session['username'],)).fetchall()
    conn.close()
    return render_template('history.html', predictions=predictions)

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (session['user_id'],)).fetchone()
    total_preds = conn.execute('SELECT COUNT(*) FROM predictions WHERE username = ?', (session['username'],)).fetchone()[0]
    conn.close()
    return render_template('profile.html', user=user, total_preds=total_preds)

if __name__ == '__main__':
    app.run(debug=True)
