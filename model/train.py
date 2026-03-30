import numpy as np
import pandas as pd
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__),'..'))
from preprocessing import extracted_features


import torch
import torch.nn as nn
from torch.utils.data import DataLoader ,TensorDataset
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from sklearn.preprocessing import StandardScaler
import joblib

CLASSES = {
    0 : 'Normal',
    1 : 'Intoxication',
    2 : 'Withdrawl',
    3 : 'Overdose'
}


def generate_window(label):
    n= 30
    if label == 0: 
        hr   = np.random.normal(70,  5,  n).tolist()
        spo2 = np.random.normal(98.5,0.5,n).tolist()
        temp = np.random.normal(36.5,0.2,n).tolist()
        gyro = np.random.normal(0,   0.05,n).tolist()
        sweat = np.random.normal(2.0, 0.3, n).tolist()

        #np.random.normal(mean, std, n)
        #  generates n random numbers centered around mean with a spread of std. 

    elif label == 1:  # Intoxication
        hr   = np.random.normal(105, 8,  n).tolist()
        spo2 = np.random.normal(95.5,1.0,n).tolist()
        temp = np.random.normal(37.4,0.3,n).tolist()
        gyro = np.random.normal(0,   0.3, n).tolist()
        sweat = np.random.normal(12.0, 2.0, n).tolist()


    elif label == 2:  
        hr   = np.random.normal(115, 10, n).tolist()
        spo2 = np.random.normal(96.5,0.8,n).tolist()
        temp = np.random.normal(38.0,0.5,n).tolist()
        gyro = np.random.normal(0,   0.8, n).tolist()
        sweat = np.random.normal(18.0, 3.0, n).tolist()

    elif label == 3:  
        hr   = np.random.normal(40,  5,  n).tolist()
        spo2 = np.random.normal(89.0,2.0,n).tolist()
        temp = np.random.normal(34.5,0.5,n).tolist()
        gyro = np.random.normal(0,   0.01,n).tolist()
        sweat = np.random.normal(1.0, 0.2, n).tolist()

    bp = estimated_bp(hr, spo2)
    return np.stack([hr, spo2, temp, gyro , sweat , bp], axis=1)



def estimated_bp(hr_ar , spo2_ar):
    hr = np.array(hr_ar)
    spo2= np.array(spo2_ar)
    return (120 + (hr - 70) * 0.5 - (spo2 - 98) * 2).tolist()



def build_dataset(samples=500):
    X ,y = [] , []
    for label in range(4):
        print(f"Generating {samples} samples for: {CLASSES[label]}")
        for _ in range(samples):
            features = generate_window(label)
            X.append(features)
            y.append(label)
    return np.array(X,dtype = np.float32) , np.array(y , dtype=np.long)


# if __name__ == "__main__":
#     X, y = build_dataset(samples=500)
#     np.save("model/X_train.npy", X)
#     np.save("model/y_train.npy", y)
#     print("Dataset saved to model/X_train.npy and model/y_train.npy")


class LSTM_model(nn.Module):
    def __init__(self,input_size = 1 , hidden1 = 64 , hidden2 = 32 , n_class= 4):
        super(LSTM_model,self).__init__()
        self.lstm1 = nn.LSTM(input_size,hidden1 , batch_first=True)
        self.dp1 = nn.Dropout(0.3)
        self.lstm2 = nn.LSTM(hidden1 , hidden2 , batch_first=True)
        self.dp2  = nn.Dropout(0.3)

        self.fc = nn.Linear(hidden2,n_class)

    def forward(self,X):
        out1 , _ = self.lstm1(X)     # (32,30,64)
        out1 = self.dp1(out1)        # (32,30,32)
        out2 , _ = self.lstm2(out1)
        out2 = self.dp2(out2)

        last_Step = out2[ :, -1 ,: ]
        logits = self.fc(last_Step)    #(32->4)  # raw unnormalized score 
        return logits
    
def training(model , train_loader , criterion , optimizer , epoch):
    model.train()
    total_loss = 0
    correct = 0
    total = 0

    for batch_X, batch_Y in train_loader:
        optimizer.zero_grad()
        op = model(batch_X)
        loss = criterion(op,batch_Y)
        loss.backward()
        optimizer.step()      # change the weights

        total_loss+=loss.item()
        predicted = torch.argmax(op , dim=1)    # argmaax reutrns largest index
        correct+=(predicted == batch_Y).sum().item()
        total+=batch_Y.size(0)
    avg_loss = total_loss / len(train_loader)
    accuracy = correct / total * 100
    print(f"Epoch {epoch:2d} | Loss: {avg_loss:.4f} | Train Acc: {accuracy:.3f}%", end="")



    # PyTorch traces back through every layer and computes how much each weight contributed to the loss.
    #  These are called gradients —
    #  they tell you which direction to nudge each weight to reduce the loss.

    # simply which specific wrong assumptions led to a wrong answer.


def eval_model(model,test_loader):
    model.eval()
    correct = 0
    total = 0
    all_predic = []
    correct_predic = []
    #  PyTorch tracks every operation so it can compute gradients in loss.backward()
    with torch.no_grad():
        for batch_X , batch_y in test_loader:
            op = model(batch_X)
            predicted = torch.argmax(op , dim=1)
            correct += (predicted == batch_y).sum().item()
            total += batch_y.size(0)
            all_predic.extend(predicted.numpy())
            correct_predic.extend(batch_y.numpy())
    accuracy = correct / total * 100
    return accuracy, all_predic, correct_predic


if __name__ == "__main__":
    # # print("Dataset Generation")
    # # X, y = build_dataset(samples=500)
    
    # Load from local CSV file in model folder
    model_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(model_dir, "training_data_6feat.csv")
    
    print(f"Loading data from: {csv_path}")
    df = pd.read_csv(csv_path)
    feature_cols = ['hr', 'spo2', 'temp', 'gyro', 'sweat', 'bp']

    X = np.stack(
    df.groupby('window_id')[feature_cols].apply(lambda g: g.values).values
    ).astype(np.float32)   # (2000, 30, 6)

    y = df.groupby('window_id')['label'].first().values.astype(np.int64)  # (2000,)
    print(f"Loaded {len(X)} windows, {X.shape[1]} timesteps, {X.shape[2]} features")
   
    # # Alternate: Generate synthetic data if file not found
    # if not os.path.exists(csv_path):
    #     print("Dataset Generation")
    #     X, y = build_dataset(samples=500)
    
    example_window = generate_window(0) 
    num_features = example_window.shape[1] 
    print(f"Detected {num_features} features per time step.")

    X_train, X_test, Y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    n_train, t, f = X_train.shape
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train.reshape(-1, f)).reshape(n_train, t, f)

    n_test = X_test.shape[0]
    X_test = scaler.transform(X_test.reshape(-1, f)).reshape(n_test, t, f)

    # os.makedirs("model", exist_ok=True)
    # joblib.dump(scaler, "model/scaler.pkl")
    scaler_path = os.path.join(model_dir, "scaler.pkl")
    joblib.dump(scaler, scaler_path)
    print(f"Scaler saved to {scaler_path}")

    X_train_t = torch.tensor(X_train, dtype=torch.float32)
    X_test_t  = torch.tensor(X_test, dtype=torch.float32)
    y_train_t = torch.tensor(Y_train, dtype=torch.long)
    y_test_t  = torch.tensor(y_test, dtype=torch.long)

    train_dataset = TensorDataset(X_train_t, y_train_t)
    test_dataset  = TensorDataset(X_test_t,  y_test_t)
    train_loader  = DataLoader(train_dataset, batch_size=32, shuffle=True)
    test_loader   = DataLoader(test_dataset,  batch_size=32, shuffle=False)

   
    model = LSTM_model(input_size=num_features)
    y_train_tensor_for_weights = torch.tensor(Y_train, dtype=torch.long)
    class_counts = torch.bincount(y_train_tensor_for_weights)
    class_weights = 1.0 / class_counts.float()
    class_weights = class_weights / class_weights.sum()
    class_weights = class_weights.to(next(model.parameters()).device)
    criterion = nn.CrossEntropyLoss(weight=class_weights)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001)

    # Training
    for epoch in range(1, 36):
        training(model, train_loader, criterion, optimizer, epoch)
        val_acc, _, _ = eval_model(model, test_loader)
        print(f" | Val Acc: {val_acc:.1f}%")
    
    print("\nEvaluation")
    final_acc, preds, trues = eval_model(model, test_loader)
    print(f"Test Accuracy: {final_acc:.3f}%")
    print("\nClassification Report:")
    print(classification_report(trues, preds, target_names=list(CLASSES.values())))

    os.makedirs("model", exist_ok=True)
    torch.save(model.state_dict(), "model/model.pth")
    print("\nModel saved to model/model.pth")
    
    # # Optional: Also save to model_dir (which is the script's directory)
    model_path = os.path.join(model_dir, "model.pth")
    torch.save(model.state_dict(), model_path)
    print(f"Model also saved to {model_path}")