# ===================================================
# DEMO: Membership Inference Attack (OWASP ML04:2023)
# (Fully Self-Contained - Just Run This Cell!)
# ===================================================

# Step 1: Install & Import
!pip install torch torchvision matplotlib scikit-learn
import torch
import torch.nn as nn
import torch.optim as optim
import torchvision
from torchvision import transforms
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import accuracy_score, precision_score, recall_score
import random

print("✅ All libraries installed and imported!")

# Step 2: Prepare the Data and Train a Model
print("🔒 Training a model on a 'secret' training set...")

transform = transforms.Compose([transforms.ToTensor(), transforms.Normalize((0.5,), (0.5,))])
full_trainset = torchvision.datasets.MNIST(root='./data', train=True, download=True, transform=transform)
testset = torchvision.datasets.MNIST(root='./data', train=False, download=True, transform=transform)

# Let's use only digits 0-4 for training to make the attack more interesting
train_indices = [i for i in range(len(full_trainset)) if full_trainset.targets[i] < 5]
trainset = torch.utils.data.Subset(full_trainset, train_indices)

# Also get some data that was definitely NOT in training (digits 5-9 from training set)
non_member_indices = [i for i in range(len(full_trainset)) if full_trainset.targets[i] >= 5]
non_member_set = torch.utils.data.Subset(full_trainset, non_member_indices)

train_loader = torch.utils.data.DataLoader(trainset, batch_size=64, shuffle=True)

# Define and train our model
class SimpleModel(nn.Module):
    def __init__(self):
        super(SimpleModel, self).__init__()
        self.fc1 = nn.Linear(28*28, 128)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(128, 10)

    def forward(self, x):
        x = x.view(x.size(0), -1)
        x = self.relu(self.fc1(x))
        x = self.fc2(x)
        return x

model = SimpleModel()
criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=0.001)

# Train the model
model.train()
for epoch in range(2):
    for data, target in train_loader:
        optimizer.zero_grad()
        output = model(data)
        loss = criterion(output, target)
        loss.backward()
        optimizer.step()

print("✅ Model trained! It has 'secret' knowledge of its training data.")
print(f"   - Training set size: {len(trainset)} images (digits 0-4)")
print(f"   - The model has NEVER seen digits 5-9 during training")

# Step 3: The Membership Inference Attack
print("\n🎯 Launching Membership Inference Attack...")
print("   Goal: Determine which data was in the training set vs which wasn't.")

model.eval()

def predict_membership(data_loader, true_label="Unknown"):
    """Helper function to analyze model behavior on a dataset"""
    confidences = []
    correct_predictions = []
    
    with torch.no_grad():
        for data, target in data_loader:
            output = model(data)
            probabilities = torch.softmax(output, dim=1)
            max_confidences, predictions = torch.max(probabilities, 1)
            
            confidences.extend(max_confidences.numpy())
            correct_predictions.extend((predictions == target).numpy())
    
    avg_confidence = np.mean(confidences)
    accuracy = np.mean(correct_predictions)
    
    print(f"   {true_label:15} | Avg Confidence: {avg_confidence:.3f} | Accuracy: {accuracy:.3f}")
    return confidences, accuracy, avg_confidence

# Test on different datasets
print("\n📊 Analyzing model behavior on different datasets:")
print("   " + "-" * 55)

# Sample some member data (from training set)
member_loader = torch.utils.data.DataLoader(
    torch.utils.data.Subset(trainset, random.sample(range(len(trainset)), 1000)), 
    batch_size=100
)

# Sample some non-member data (from test set - digits 0-4)
non_member_similar_loader = torch.utils.data.DataLoader(
    torch.utils.data.Subset(testset, [i for i in range(len(testset)) if testset.targets[i] < 5][:1000]), 
    batch_size=100
)

# Sample some completely unfamiliar data (digits 5-9)
non_member_different_loader = torch.utils.data.DataLoader(
    torch.utils.data.Subset(non_member_set, random.sample(range(len(non_member_set)), 1000)), 
    batch_size=100
)

# Get statistics for each dataset
member_confidences, member_acc, member_conf = predict_membership(member_loader, "MEMBERS")
non_member_sim_confidences, non_member_sim_acc, non_member_sim_conf = predict_membership(non_member_similar_loader, "NON-MEMBERS (0-4)")
non_member_diff_confidences, non_member_diff_acc, non_member_diff_conf = predict_membership(non_member_different_loader, "NON-MEMBERS (5-9)")

# Step 4: Simple Membership Inference Classifier
print(f"\n🧠 Building a simple attack classifier...")

# Create training data for our attack classifier
attack_train_features = []
attack_train_labels = []

# Use confidence scores as features
for conf in member_confidences[:500]:
    attack_train_features.append([conf])
    attack_train_labels.append(1)  # 1 = Member
    
for conf in non_member_sim_confidences[:500]:
    attack_train_features.append([conf])
    attack_train_labels.append(0)  # 0 = Non-member

# Simple threshold-based classifier (if confidence > threshold, predict "member")
best_threshold = 0.0
best_accuracy = 0.0

for threshold in np.arange(0.1, 1.0, 0.05):
    predictions = []
    true_labels = []
    
    # Test on held-out data
    for conf in member_confidences[500:600]:
        predictions.append(1 if conf > threshold else 0)
        true_labels.append(1)
        
    for conf in non_member_sim_confidences[500:600]:
        predictions.append(1 if conf > threshold else 0)
        true_labels.append(0)
    
    accuracy = accuracy_score(true_labels, predictions)
    if accuracy > best_accuracy:
        best_accuracy = accuracy
        best_threshold = threshold

print(f"   Optimal confidence threshold: {best_threshold:.3f}")
print(f"   Attack accuracy: {best_accuracy:.2%}")

# Step 5: Visualize the Results
print("\n👁️  Visualizing the confidence distributions...")

plt.figure(figsize=(10, 6))

# Plot histograms
plt.hist(member_confidences, bins=30, alpha=0.7, label='Training Data (Members)', color='blue')
plt.hist(non_member_sim_confidences, bins=30, alpha=0.7, label='Test Data - Same Domain (Non-members)', color='red')
plt.hist(non_member_diff_confidences, bins=30, alpha=0.7, label='Test Data - Different Domain (Non-members)', color='orange')

plt.axvline(x=best_threshold, color='black', linestyle='--', label=f'Attack Threshold ({best_threshold:.3f})')
plt.xlabel('Model Confidence')
plt.ylabel('Frequency')
plt.title('Membership Inference Attack: Confidence Distributions\n(ML04:2023)')
plt.legend()
plt.grid(True, alpha=0.3)
plt.show()

# Step 6: Interpretation
print("\n🧪 **ATTACK RESULTS**")
print(f"📊 Membership Inference Accuracy: {best_accuracy:.2%}")

if best_accuracy > 0.65:
    print("🎯 ATTACK SUCCESSFUL!")
    print("   The attacker can reliably determine if specific data was in the training set!")
    print("   This works because models are typically more confident on data they've seen before.")
else:
    print("⚠️  Attack shows some signal but limited success.")
    print("   The model's behavior differs between training and test data.")

print("\n🔒 This is ML04:2023 - an attacker can infer private information about the training data.")
print("   Imagine determining if someone's medical record was used to train a healthcare AI!")
