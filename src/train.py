import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
import pickle

data = pd.read_csv('/Users/konstantinmerkuskin/Desktop/loan_risk_prediction_dataset.csv')

data = data.dropna()

data = data.drop(columns = 'City')

data['Gender'] = data['Gender'].str.strip()
data['Gender'] = data['Gender'].str.replace("'", "")
data['Gender'] = data['Gender'].str.lower()
data['Gender'] = data['Gender'].map({'male': 1, 'female': 0})

data['Education'] = data['Education'].str.strip()
data['Education'] = data['Education'].str.replace("'", "")
data['Education'] = data['Education'].str.lower()
data['Education'] = data['Education'].map({'high school': 0, 'bachelors': 1, 'masters': 2, 'phd': 3})

data['EmploymentType'] = data['EmploymentType'].str.strip()
data['EmploymentType'] = data['EmploymentType'].str.replace("'", "")
data['EmploymentType'] = data['EmploymentType'].str.lower()
data['EmploymentType'] = data['EmploymentType'].map({'unemployed': 0, 'self-employed': 1, 'salaried': 2})

data = data[(data['Income'] >= 0) & (data['LoanAmount'] >= 0)]

y = data['LoanApproved']
x = data.drop(columns = 'LoanApproved')

x_train_knn, x_test_knn, y_train_knn, y_test_knn = train_test_split(x, y, test_size = 0.20, random_state = 7, stratify = y)

scaler = StandardScaler()
x_train_knn = scaler.fit_transform(x_train_knn)
x_test_knn = scaler.transform(x_test_knn)

knn = KNeighborsClassifier(n_neighbors = 19, metric = 'manhattan', weights = 'distance')
knn.fit(x_train_knn, y_train_knn)
y_predicted = knn.predict(x_test_knn)

with open('model.pkl', 'wb') as f:
    pickle.dump(knn, f)

with open('scaler.pkl', 'wb') as f:
    pickle.dump(scaler, f)