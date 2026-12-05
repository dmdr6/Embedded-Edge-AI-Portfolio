import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import joblib

from data_preprocessing import prepare_data
from model import ActivityClassifier

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# 1. Reproducibility
torch.manual_seed(42)
np.random.seed(42)

# 2. Load the data
X_train, X_test, y_train, y_test, scaler = prepare_data()

# Convert NumPy arrays into PyTorch tensors
X_train = torch.tensor(X_train, dtype=torch.float32)
X_test = torch.tensor(X_test, dtype=torch.float32)

y_train = torch.tensor(y_train, dtype=torch.long)
y_test = torch.tensor(y_test, dtype=torch.long)

# 3. Initialize the model
model = ActivityClassifier(
    input_dim=18,
    num_classes=3
)

# Loss function
criterion = nn.CrossEntropyLoss()

# Optimizer
optimizer = optim.Adam(
    model.parameters(),
    lr=0.001
)

# 4. Train the model
epochs = 100
for epoch in range(epochs):
    model.train()

    # Reset previous gradients
    optimizer.zero_grad()

    # Make predictions
    outputs = model(X_train)

    # Calculate prediction error
    loss = criterion(outputs, y_train)

    # Backpropagation
    loss.backward()

    # Update model weights
    optimizer.step()

    if (epoch + 1) % 10 == 0:
        print(
            f"Epoch [{epoch + 1}/{epochs}], "
            f"Loss: {loss.item():.4f}"
        )

# 5. Evaluate the model
model.eval()

with torch.no_grad():
    outputs = model(X_test)
    predictions = torch.argmax(outputs, dim=1)

accuracy = accuracy_score(
    y_test.numpy(),
    predictions.numpy()
)

print("\nMODEL EVALUATION")
print(f"Test Accuracy: {accuracy * 100:.2f}%")

# Classification report
print("\nClassification Report:")

print(classification_report(
    y_test.numpy(),
    predictions.numpy(),
    target_names=[
        "Stationary",
        "Walking",
        "Running"
    ],
    zero_division=0
))

# Confusion matrix
print("\nConfusion Matrix:")

print(confusion_matrix(
    y_test.numpy(),
    predictions.numpy()
))

# 6. Save the trained model
torch.save(
    model.state_dict(),
    "activity_model.pth"
)

joblib.dump(
    scaler,
    "scaler.pkl"
)

print("\nModel saved as activity_model.pth")
print("Scaler saved as scaler.pkl")
