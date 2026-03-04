import pandas as pd
import numpy as np
import re
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
try:
    import joblib
except ImportError:
    pass

class HarassmentDetector:
    def __init__(self, model_type='logistic_regression'):
        """
        Initializes the Harassment Detector.
        model_type: 'logistic_regression' or 'naive_bayes'
        """
        self.model_type = model_type
        # Initialize TF-IDF Vectorizer
        # We use unigrams and bigrams, and remove common English stopwords
        self.vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1, 2), max_features=5000)
        
        # Initialize the chosen model
        if self.model_type == 'naive_bayes':
            self.model = MultinomialNB()
        else:
            self.model = LogisticRegression(max_iter=1000)
            
        self.is_trained = False

    def preprocess_text(self, text):
        """
        Cleans and normalizes the text.
        - Converts to lowercase
        - Removes special characters, numbers, and extra spaces
        """
        if not isinstance(text, str):
            return ""
        
        text = text.lower() # Convert to lowercase
        text = re.sub(r'[^a-zA-Z\s]', '', text) # Remove punctuation and numbers
        text = re.sub(r'\s+', ' ', text).strip() # Remove extra spaces
        return text

    def load_and_prepare_data(self, excel_path, text_column, label_column):
        """
        Reads data from an Excel file and prepares it for training.
        """
        print(f"Loading dataset from: {excel_path}...")
        try:
            df = pd.read_excel(excel_path)
            
            # Ensure the specified columns exist
            if text_column not in df.columns or label_column not in df.columns:
                raise ValueError(f"Columns '{text_column}' or '{label_column}' not found in the dataset.")
            
            # Drop empty rows
            df = df.dropna(subset=[text_column, label_column])
            
            # Preprocess the text column
            print("Preprocessing text data...")
            df['cleaned_text'] = df[text_column].apply(self.preprocess_text)
            
            X = df['cleaned_text']
            y = df[label_column]
            
            return X, y
        except Exception as e:
            print(f"Error loading data: {e}")
            return None, None

    def train(self, X, y, test_size=0.2):
        """
        Vectorizes the text and trains the model.
        Evaluates the accuracy on the test set.
        """
        print(f"\n--- Training Model ({self.model_type}) ---")
        # Split dataset into training and testing sets
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=42)
        print(f"Training samples: {len(X_train)}, Testing samples: {len(X_test)}")
        
        # Transform text data to TF-IDF numerical features
        print("Vectorizing text data...")
        X_train_vectorized = self.vectorizer.fit_transform(X_train)
        X_test_vectorized = self.vectorizer.transform(X_test)
        
        # Train the model
        print("Training the classifier...")
        self.model.fit(X_train_vectorized, y_train)
        self.is_trained = True
        
        # Evaluate
        print("\n--- Model Evaluation ---")
        y_pred = self.model.predict(X_test_vectorized)
        
        acc = accuracy_score(y_test, y_pred)
        print(f"Accuracy: {acc:.4f}\n")
        
        print("Classification Report:")
        print(classification_report(y_test, y_pred))
        
        print("Confusion Matrix:")
        print(confusion_matrix(y_test, y_pred))

    def predict(self, text):
        """
        Takes raw text input, preprocesses it, and predicts the label.
        """
        if not self.is_trained:
            return "Error: Model is not trained yet."
            
        cleaned_text = self.preprocess_text(text)
        
        # If the input becomes empty after cleaning
        if not cleaned_text:
            return "Safe Text" # Default to safe if no valid words
            
        vectorized_text = self.vectorizer.transform([cleaned_text])
        prediction = self.model.predict(vectorized_text)[0]
        
        # Map output to friendly string
        # Assuming your dataset labels are 1 for Harassment, 0 for Safe (adjust as needed)
        if str(prediction).lower() in ['1', 'yes', 'true', 'harassment']:
            return "🚨 Harassment Detected"
        else:
            return "✅ Safe Text"

    def save_model(self, model_filename="harassment_model.pkl", vec_filename="vectorizer.pkl"):
        """Saves the trained model and vectorizer to disk."""
        try:
            joblib.dump(self.model, model_filename)
            joblib.dump(self.vectorizer, vec_filename)
            print(f"\nModel saved to {model_filename} and {vec_filename}")
        except NameError:
            print("\nError: 'joblib' is not installed. Run 'pip install joblib' to save models.")

    def run_real_time_detection(self):
        """
        Starts an interactive loop to test the model with user input.
        """
        if not self.is_trained:
            print("Please train the model before running real-time detection.")
            return
            
        print("\n" + "="*50)
        print("Real-Time Harassment Detection")
        print("Type 'exit' or 'quit' to stop.")
        print("="*50)
        
        while True:
            user_input = input("\nEnter text to check: ")
            if user_input.lower() in ['exit', 'quit']:
                print("Exiting real-time detection.")
                break
                
            result = self.predict(user_input)
            print(f"Result: {result}")


if __name__ == "__main__":
    # --- Step-by-Step Implementation Guide ---
    
    # NOTE: You need to install required packages if you haven't:
    # pip install pandas scikit-learn openpyxl
    
    # 1. Initialize the Detector
    # You can choose 'naive_bayes' or 'logistic_regression'
    detector = HarassmentDetector(model_type='logistic_regression')
    
    # 2. Define your dataset path and column names
    dataset_path = "harassment_data.xlsx"  # Change this to your Excel file name
    text_column_name = "text"              # Change to your text column name
    label_column_name = "is_harassment"    # Change to your label column name (e.g., 1=Harassment, 0=Safe)
    
    print("\n" + "*"*50)
    print("Welcome to the Harassment Detection API / Model Setup")
    print("*"*50)
    
    # To run this script without crashing if the dataset isn't there yet,
    # we add a small check:
    import os
    if os.path.exists(dataset_path):
        # 3. Load and prepare the data
        X, y = detector.load_and_prepare_data(dataset_path, text_column_name, label_column_name)
        
        if X is not None:
            # 4. Train and evaluate the model
            detector.train(X, y)
            
            # Optional: Save the model for later use
            # detector.save_model()
            
            # 5. Start Real-time testing
            detector.run_real_time_detection()
    else:
        print(f"\n[!] Dataset '{dataset_path}' not found in the current directory.")
        print(f"Please place your Excel dataset in this folder and update 'dataset_path' on line 144.")
        print("\nHere is a quick simulated test to show how it works:")
        
        # --- Simulated training for demonstration ---
        sample_data = {
            "text": [
                "You are such an idiot and I hate you",
                "Hello, how are you doing today?",
                "Kill yourself, nobody likes you",
                "Have a great weekend!",
                "You look ugly and stupid",
                "Can you help me with this python code?"
            ],
            "is_harassment": [1, 0, 1, 0, 1, 0] # 1 represents Harassment, 0 represents Safe
        }
        df_simulated = pd.DataFrame(sample_data)
        
        print("\n--- Training on Simulated Data ---")
        df_simulated['cleaned_text'] = df_simulated['text'].apply(detector.preprocess_text)
        detector.train(df_simulated['cleaned_text'], df_simulated['is_harassment'])
        
        print("\n--- Starting Real-Time Test Simulation ---")
        detector.run_real_time_detection()
