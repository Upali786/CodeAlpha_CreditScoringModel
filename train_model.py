import pandas as pd
import numpy as np
import os
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix

def generate_synthetic_data(n_samples=2000):
    np.random.seed(42)
    
    # Feature ranges and synthetic generation rules
    age = np.random.randint(18, 75, n_samples)
    gender = np.random.choice(['Male', 'Female', 'Other'], n_samples)
    marital_status = np.random.choice(['Single', 'Married', 'Divorced', 'Widowed'], n_samples)
    employment_type = np.random.choice(['Salaried', 'Self-Employed', 'Business', 'Unemployed'], n_samples)
    
    annual_income = np.where(employment_type == 'Unemployed', np.random.randint(0, 10000, n_samples), np.random.randint(20000, 150000, n_samples))
    monthly_income = annual_income / 12
    
    savings_balance = np.random.randint(0, 50000, n_samples)
    existing_loans = np.random.randint(0, 5, n_samples)
    debt_amount = np.random.randint(0, 100000, n_samples)
    emi_amount = np.random.randint(0, 5000, n_samples)
    
    credit_utilization = np.random.uniform(0, 1, n_samples)
    number_of_credit_cards = np.random.randint(0, 7, n_samples)
    
    payment_history = np.random.choice(['Good', 'Average', 'Poor'], n_samples, p=[0.6, 0.3, 0.1])
    late_payments = np.random.randint(0, 10, n_samples)
    
    # Calculate an underlying score to determine Credit_Status somewhat realistically
    score = (
        (annual_income / 10000) * 0.1 
        - (debt_amount / 10000) * 0.2 
        - credit_utilization * 0.3 
        - late_payments * 0.2
    )
    # Adjust score based on payment history
    score += np.where(payment_history == 'Good', 0.5, np.where(payment_history == 'Average', 0, -0.5))
    
    # Binary threshold for credit status (1: Good/Approved, 0: Bad/Rejected)
    threshold = np.median(score)
    credit_status = np.where(score >= threshold, 1, 0)
    
    df = pd.DataFrame({
        'Age': age,
        'Gender': gender,
        'Marital_Status': marital_status,
        'Employment_Type': employment_type,
        'Annual_Income': annual_income,
        'Monthly_Income': monthly_income,
        'Savings_Balance': savings_balance,
        'Existing_Loans': existing_loans,
        'Debt_Amount': debt_amount,
        'EMI_Amount': emi_amount,
        'Credit_Utilization': credit_utilization,
        'Number_of_Credit_Cards': number_of_credit_cards,
        'Payment_History': payment_history,
        'Late_Payments': late_payments,
        'Credit_Status': credit_status
    })
    
    return df

def train_and_evaluate():
    print("Generating synthetic dataset...")
    df = generate_synthetic_data(2000)
    
    # Save dataset (Fixed to handle PermissionError)
    dataset_path = 'credit_dataset.csv'
    try:
        df.to_csv(dataset_path, index=False)
        print(f"Dataset saved to {dataset_path}")
    except PermissionError:
        print(f"\nWarning: Could not save to '{dataset_path}' due to a PermissionError.")
        print("Please ensure the file is not open in another application (like Excel).")
        print("Continuing model training with the generated data in memory...\n")
    
    # Preprocessing
    categorical_cols = ['Gender', 'Marital_Status', 'Employment_Type', 'Payment_History']
    
    # Save encoders for preprocessing during inference
    encoders = {}
    for col in categorical_cols:
        le = LabelEncoder()
        df[col] = le.fit_transform(df[col])
        encoders[col] = le
        
    X = df.drop('Credit_Status', axis=1)
    y = df['Credit_Status']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Scale numerical features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Define models
    models = {
        'Logistic Regression': LogisticRegression(random_state=42),
        'Decision Tree': DecisionTreeClassifier(random_state=42),
        'Random Forest': RandomForestClassifier(random_state=42)
    }
    
    best_model_name = ""
    best_model = None
    best_f1 = -1
    best_metrics = {}
    
    print("\nTraining models and comparing...")
    for name, model in models.items():
        model.fit(X_train_scaled, y_train)
        y_pred = model.predict(X_test_scaled)
        y_prob = model.predict_proba(X_test_scaled)[:, 1] if hasattr(model, "predict_proba") else y_pred
        
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred)
        rec = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        roc = roc_auc_score(y_test, y_prob)
        cm = confusion_matrix(y_test, y_pred)
        
        print(f"--- {name} ---")
        print(f"Accuracy:  {acc:.4f}")
        print(f"Precision: {prec:.4f}")
        print(f"Recall:    {rec:.4f}")
        print(f"F1 Score:  {f1:.4f}")
        print(f"ROC-AUC:   {roc:.4f}")
        print(f"Confusion Matrix:\n{cm}\n")
        
        if f1 > best_f1:
            best_f1 = f1
            best_model_name = name
            best_model = model
            best_metrics = {
                'Accuracy': acc,
                'Precision': prec,
                'Recall': rec,
                'F1 Score': f1,
                'ROC-AUC Score': roc,
                'Confusion Matrix': cm.tolist()
            }

    print(f"Best Model Selected: {best_model_name} with F1 Score: {best_f1:.4f}")
    
    # Save the best model, scaler, and encoders
    model_data = {
        'model': best_model,
        'scaler': scaler,
        'encoders': encoders,
        'model_name': best_model_name,
        'metrics': best_metrics
    }
    
    os.makedirs('models', exist_ok=True)
    model_path = 'models/best_model.pkl'
    try:
        joblib.dump(model_data, model_path)
        print(f"Best model and preprocessors saved to {model_path}")
    except PermissionError:
        print(f"\nWarning: Could not save the model to '{model_path}' due to a PermissionError.")
        print("Check if the file is locked or if you need administrator privileges to write to this folder.")

if __name__ == "__main__":
    train_and_evaluate()
