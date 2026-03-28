import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib

def build_model():
    try:
        df = pd.read_csv("smart_meter_data.csv")
    except FileNotFoundError:
        print("smart_meter_data.csv not found.")
        return

    x_cols = ['consumption', 'voltage', 'current']
    X = df[x_cols]
    y = df['fault']

    # 80/20 train/test
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    print("running logistic regression...")
    lr = LogisticRegression(random_state=42)
    lr.fit(X_train_scaled, y_train)
    lr_acc = accuracy_score(y_test, lr.predict(X_test_scaled))

    print("running decision tree...")
    dt = DecisionTreeClassifier(random_state=42)
    dt.fit(X_train_scaled, y_train) 
    dt_acc = accuracy_score(y_test, dt.predict(X_test_scaled))
    
    print(f"lr acc: {lr_acc:.4f} | dt acc: {dt_acc:.4f}")

    best_model = None
    if lr_acc >= dt_acc:
        print("picked logistic regression")
        best_model = lr
        preds = lr.predict(X_test_scaled)
    else:
        print("picked decision tree")
        best_model = dt
        preds = dt.predict(X_test_scaled)

    # show metrics
    print("\naccuracy:", accuracy_score(y_test, preds))
    print(confusion_matrix(y_test, preds))
    print(classification_report(y_test, preds))

    joblib.dump({
        'model': best_model,
        'scaler': scaler,
        'features': x_cols
    }, 'fault_model.pkl')
    
    print("saved to fault_model.pkl")

if __name__ == "__main__":
    build_model()
