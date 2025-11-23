import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

# Step 1: Create a tiny dataset
data = {
    'X': [1, 2, 3, 4, 5],
    'Y': [2, 4, 6, 8, 10]
}
df = pd.DataFrame(data)
print("Dataset:\n", df)

# Step 2: Prepare data
X = df[['X']]  # Features
y = df['Y']    # Target

# Step 3: Train a simple linear regression model
model = LinearRegression()
model.fit(X, y)

# Step 4: Make a prediction
prediction = model.predict([[6]])
print("Prediction for X=6:", prediction[0])
