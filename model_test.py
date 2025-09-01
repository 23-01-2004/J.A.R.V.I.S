import json
import torch
import torch.nn as nn
import pickle
import random
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.preprocessing import LabelEncoder

# ----------------------------
# 1. Define model class
# ----------------------------
class IntentModel(nn.Module):
    def __init__(self, input_dim, hidden_dim, output_dim):
        super(IntentModel, self).__init__()
        self.fc1 = nn.Linear(input_dim, hidden_dim)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.3)
        self.fc2 = nn.Linear(hidden_dim, output_dim)

    def forward(self, x):
        x = self.fc1(x)
        x = self.relu(x)
        x = self.dropout(x)
        x = self.fc2(x)
        return x

# ----------------------------
# 2. Load data & model
# ----------------------------
with open("intents.json", "r") as f:
    data = json.load(f)

# Load pickled objects
vectorizer = pickle.load(open("vectorizer.pkl", "rb"))
label_encoder = pickle.load(open("label_encoder.pkl", "rb"))

# Model parameters
input_dim = len(vectorizer.get_feature_names_out())
hidden_dim = 64
output_dim = len(label_encoder.classes_)

# Initialize & load model
model = IntentModel(input_dim, hidden_dim, output_dim)
model.load_state_dict(torch.load("intent_model.pth"))
model.eval()

# ----------------------------
# 3. Chat loop
# ----------------------------
print("🤖 Chatbot is ready! (type 'quit' to stop)\n")

while True:
    user_input = input("You: ")
    if user_input.lower() == "quit":
        print("Bot: Goodbye 👋")
        break

    # Convert input to vector
    X = vectorizer.transform([user_input]).toarray()
    X = torch.tensor(X, dtype=torch.float32)

    # Prediction
    with torch.no_grad():
        outputs = model(X)
        _, predicted = torch.max(outputs, dim=1)
        tag = label_encoder.inverse_transform(predicted.numpy())[0]

    # Get response
    for intent in data["intents"]:
        if intent["tag"] == tag:
            response = random.choice(intent["responses"])
            print(f"Bot: {response}")
            break
