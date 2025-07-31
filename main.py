import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score

import joblib

print("📦 Модель збережено як 'model.pkl'")

# === 1. Завантаження даних ===
df = pd.read_csv('loan_data.csv')

# === 2. Первинний аналіз ===
print(df.info())
print(df.describe(include='all'))
print("🧯 Пропущені значення:\n", df.isnull().sum())

# === 3. Кореляційна матриця ===
sns.heatmap(df.corr(numeric_only=True), annot=True, cmap='coolwarm')
plt.title("Кореляція між числовими ознаками")
plt.show()
df = df.drop("Loan_ID", axis=1)
# === 4. Розділення X і y ===
X = df.drop('Loan_Status', axis=1)
y = df['Loan_Status']

# === 5. Розділення на train/test ===
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# === 6. Ознаки ===
numeric_features = X.select_dtypes(include=['int64', 'float64']).columns
categorical_features = X.select_dtypes(include=['object']).columns

# === 7. Побудова трансформерів ===
numeric_transformer = Pipeline(steps=[
    ('imputer', SimpleImputer(strategy='median')),
    ('scaler', StandardScaler())
])

categorical_transformer = Pipeline(steps=[
    ('imputer', SimpleImputer(strategy='most_frequent')),
    ('encoder', OneHotEncoder(handle_unknown='ignore'))
])

preprocessor = ColumnTransformer(transformers=[
    ('num', numeric_transformer, numeric_features),
    ('cat', categorical_transformer, categorical_features)
])

# === 8. Побудова pipeline ===
clf = Pipeline(steps=[
    ('preprocessor', preprocessor),
    ('classifier', RandomForestClassifier(random_state=42))
])

# === 9. Параметри для GridSearchCV ===
param_grid = {
    'classifier__n_estimators': [50, 100],
    'classifier__max_depth': [None, 10, 20],
}

grid_search = GridSearchCV(clf, param_grid, cv=5, scoring='accuracy', n_jobs=-1)

# === 10. Навчання ===
print("🔁 Навчання моделі...")
grid_search.fit(X_train, y_train)

# === 11. Оцінка ===
print("✅ Найкращі параметри:", grid_search.best_params_)

y_pred_train = grid_search.predict(X_train)
y_pred_test = grid_search.predict(X_test)

print("\n📊 Результати на тренувальних даних:")
print(classification_report(y_train, y_pred_train))
print("Точність:", accuracy_score(y_train, y_pred_train))

print("\n📊 Результати на тестових даних:")
print(classification_report(y_test, y_pred_test))
print("Точність:", accuracy_score(y_test, y_pred_test))

# === 12. Важливість ознак ===
importances = grid_search.best_estimator_.named_steps['classifier'].feature_importances_
feature_names = grid_search.best_estimator_.named_steps['preprocessor'].get_feature_names_out()

# === 13. Графік важливості ===
feature_importance_df = pd.DataFrame({
    'feature': feature_names,
    'importance': importances
}).sort_values(by='importance', ascending=True).tail(10)

feature_importance_df.plot.barh(
    x='feature', y='importance', figsize=(10, 6), title='Топ-10 важливих ознак')
plt.tight_layout()
plt.show()

# === 14. Збереження моделі ===
joblib.dump(grid_search.best_estimator_, 'model.pkl')