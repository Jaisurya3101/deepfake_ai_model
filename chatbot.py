import pandas as pd
import re

class HarassmentChatbot:
    def __init__(self, excel_path="harassment_words.xlsx"):
        """
        Initializes the chatbot and loads the harassment dataset.
        """
        self.excel_path = excel_path
        self.harassment_words = set()
        
        # Load the dataset upon initialization
        self.load_dataset()

    def load_dataset(self):
        """
        Reads the Excel file using pandas and stores the words in a set for fast lookup.
        """
        try:
            # We assume the excel file has a column named 'Word' or 'Phrase'
            df = pd.read_excel(self.excel_path)
            
            # Print column names to help debugging if needed
            # print("Found columns:", df.columns.tolist())
            
            # Detect the column that contains the words
            # We will look for common column names or just take the first column
            if 'Word' in df.columns:
                target_col = 'Word'
            elif 'Phrase' in df.columns:
                target_col = 'Phrase'
            else:
                target_col = df.columns[0] # Fallback to the first column
                
            # Drop empty rows and convert all words to lowercase strings
            words = df[target_col].dropna().astype(str).str.lower()
            
            # Add all words/phrases to our Python set
            self.harassment_words = set(words.tolist())
            print(f"✅ Successfully loaded {len(self.harassment_words)} harassment words/phrases.")
            
        except FileNotFoundError:
            print(f"⚠️ Warning: Dataset file '{self.excel_path}' not found!")
            print("Creating a sample dataset for demonstration purposes...")
            self.create_sample_excel()
            self.load_dataset() # Try loading again now that the file exists
            
        except ImportError:
            print("❌ Error: Missing required libraries. Please install them:")
            print("pip install pandas openpyxl")
            
        except Exception as e:
            print(f"❌ Error loading dataset: {e}")

    def create_sample_excel(self):
        """
        Creates a dummy Excel file so the code works out-of-the-box for beginners.
        """
        data = {
            'Word': ['idiot', 'stupid', 'kill', 'hate', 'ugly', 'dumb', 'loser']
        }
        df = pd.DataFrame(data)
        df.to_excel(self.excel_path, index=False)
        print(f"Created sample file: {self.excel_path}")

    def clean_text(self, text):
        """
        Basic NLP NLP: Converts text to lowercase and removes punctuation.
        """
        # Convert to lowercase
        text = text.lower()
        # Remove punctuation using Regular Expressions (re)
        text = re.sub(r'[^\w\s]', '', text)
        return text

    def detect_harassment(self, message):
        """
        Checks if the user's message contains any words from our dataset.
        """
        # 1. Clean the message
        cleaned_msg = self.clean_text(message)
        
        # 2. Tokenize (split the message into individual words)
        words_in_message = cleaned_msg.split()
        
        # 3. Check for matches
        # We check both individual words and the whole phrase
        
        # Check if the entire message is a mapped phrase
        if cleaned_msg in self.harassment_words:
            return True
            
        # Check interval words
        for word in words_in_message:
            if word in self.harassment_words:
                return True
                
        return False

    def start_chat(self):
        """
        Starts the continuous chatbot loop.
        """
        print("\n" + "="*50)
        print("🤖 Harassment Detection Chatbot is online.")
        print("Type 'end' to stop the chat at any time.")
        print("="*50 + "\n")
        
        # Continuous chat loop
        while True:
            # 1. Get user input
            user_input = input("You: ")
            
            # 2. Check for exit command
            if user_input.strip().lower() == 'end':
                print("Chatbot: Goodbye! Stay safe.")
                break
                
            # Handle empty messages
            if not user_input.strip():
                continue
                
            # 3. Detect harassment
            is_harassment = self.detect_harassment(user_input)
            
            # 4. Respond accordingly
            if is_harassment:
                print("Chatbot: ⚠️ Harassment Detected")
            else:
                print("Chatbot: ✅ Safe Message")


if __name__ == "__main__":
    # --- Instructions for Beginners ---
    # 1. Ensure you have the required libraries installed in your terminal:
    #    pip install pandas openpyxl
    # 2. Open your terminal
    # 3. Run the script: python chatbot.py
    
    bot = HarassmentChatbot(excel_path="harassment_words.xlsx")
    bot.start_chat()
