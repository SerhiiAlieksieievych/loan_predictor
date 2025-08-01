from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .forms import SignUpForm
from .models import Prediction
import joblib
import pandas as pd

model = joblib.load('model.pkl')

# Список полів та їх типів
FIELDS = [
    ('Стать', 'Gender', 'select'),
    ('Одружений', 'Married', 'select'),
    ('Утриманці', 'Dependents', 'select'),
    ('Освіта', 'Education', 'select'),
    ('Самозайнятий', 'Self_Employed', 'select'),
    ('Дохід заявника', 'ApplicantIncome', 'number'),
    ('Дохід співзаявника', 'CoapplicantIncome', 'number'),
    ('Сума кредиту', 'LoanAmount', 'number'),
    ('Термін кредиту', 'Loan_Amount_Term', 'number'),
    ('Кредитна історія', 'Credit_History', 'select'),
    ('Тип житла', 'Property_Area', 'select')
]

TYPE_CASTS = {
    'ApplicantIncome': int,
    'CoapplicantIncome': float,
    'LoanAmount': float,
    'Loan_Amount_Term': float,
    'Credit_History': float
}

ENCODE = {
    'Gender': {'Чоловіча': 1, 'Жіноча': 0},
    'Married': {'Так': 1, 'Ні': 0},
    'Dependents': {'0': 0, '1': 1, '2': 2, '3+': 3},
    'Education': {'Вища': 1, 'Без вищої': 0},
    'Self_Employed': {'Так': 1, 'Ні': 0},
    'Property_Area': {'Міська': 2, 'Передмістя': 1, 'Сільська': 0}
}



def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('predict')
    else:
        form = SignUpForm()
    return render(request, 'predictor/signup.html', {'form': form})

@login_required
def predict_view(request):
    context = {'fields': FIELDS}

    if request.method == 'POST':
        try:
            raw = {
                'Gender': request.POST['Gender'],
                'Married': request.POST['Married'],
                'Dependents': request.POST['Dependents'],
                'Education': request.POST['Education'],
                'Self_Employed': request.POST['Self_Employed'],
                'ApplicantIncome': int(request.POST['ApplicantIncome']),
                'CoapplicantIncome': float(request.POST['CoapplicantIncome']),
                'LoanAmount': float(request.POST['LoanAmount']),
                'Loan_Amount_Term': float(request.POST['Loan_Amount_Term']),
                'Credit_History': float(request.POST['Credit_History']),
                'Property_Area': request.POST['Property_Area'],
            }

            df = pd.DataFrame([raw])
            prediction = model.predict(df)[0]
            result = "Схвалено ✅" if prediction == 'Y' else "Відхилено ❌"

            instance = Prediction.objects.create(
                user=request.user,
                gender=raw['Gender'],
                married=raw['Married'],
                dependents=raw['Dependents'],
                education=raw['Education'],
                self_employed=raw['Self_Employed'],
                applicant_income=raw['ApplicantIncome'],
                coapplicant_income=raw['CoapplicantIncome'],
                loan_amount=raw['LoanAmount'],
                loan_amount_term=raw['Loan_Amount_Term'],
                credit_history=raw['Credit_History'],
                property_area=raw['Property_Area'],
                result=result
            )

            return redirect('detail', pk=instance.pk)

        except Exception as e:
            context['error'] = f"Помилка при обробці: {e}"

    return render(request, 'predictor/form.html', context)

@login_required
def history_view(request):
    predictions = Prediction.objects.filter(user=request.user).order_by('-timestamp')
    return render(request, 'predictor/history.html', {'predictions': predictions})

@login_required
def detail_view(request, pk):
    prediction = get_object_or_404(Prediction, pk=pk, user=request.user)
    return render(request, 'predictor/detail.html', {'prediction': prediction})
