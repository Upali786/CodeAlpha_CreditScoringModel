# CodeAlpha_CreditScoringModel

A complete full-stack machine learning web application for predicting credit scores and loan approval probabilities. This project features a premium fintech-inspired design with a dark theme and glassmorphism.

## Features

- **Machine Learning**: Trains Logistic Regression, Decision Tree, and Random Forest models on a synthetic 2000-row dataset. Automatically selects the best model based on F1 Score.
- **Backend (Flask)**: Secure user authentication, session management, and SQLite database integration for saving prediction history.
- **Frontend**: Premium UI with glassmorphism, responsive animated sidebar, Chart.js graphs, and interactive forms.
- **Dashboard**: Visual statistics of model accuracy and prediction results.
- **Analytics**: Detailed performance metrics (Accuracy, Precision, Recall, F1, ROC-AUC) and confusion matrix visualization.

## Technologies Used
- Python 3.x
- Flask
- SQLite3
- Scikit-Learn, Pandas, Numpy, Joblib
- HTML5, CSS3, JavaScript
- Chart.js
- FontAwesome, Google Fonts

## Installation Steps

1. **Install Dependencies**
   Open a terminal in the project directory and run:
   ```bash
   pip install -r requirements.txt
   ```

2. **Initialize Database**
   Create the SQLite database and tables:
   ```bash
   python database.py
   ```

3. **Generate Dataset & Train Model**
   Generate the synthetic dataset and train the ML models. This will save `models/best_model.pkl`.
   ```bash
   python train_model.py
   ```

4. **Run Application**
   Start the Flask web server:
   ```bash
   python app.py
   ```

5. **Access Application**
   Open your web browser and go to `http://127.0.0.1:5000`. Register a new account to start using the app.
