from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .forms import SignUpForm
from .models import Prediction
import joblib
import pandas as pd

model = joblib.load("model.pkl")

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
    if request.method == 'POST':
        data = {
            'Gender': request.POST['Gender'],
            'Married': request.POST['Married'],
            'Dependents': request.POST['Dependents'],
            'Education': request.POST['Education'],
            'Self_Employed': request.POST['Self_Employed'],
            'ApplicantIncome': float(request.POST['ApplicantIncome']),
            'CoapplicantIncome': float(request.POST['CoapplicantIncome']),
            'LoanAmount': float(request.POST['LoanAmount']),
            'Loan_Amount_Term': float(request.POST['Loan_Amount_Term']),
            'Credit_History': float(request.POST['Credit_History']),
            'Property_Area': request.POST['Property_Area']
        }
        df = pd.DataFrame([data])
        df['Loan_ID'] = 'TEMP123'  # тимчасовий патч
        prediction = model.predict(df)[0]

        # Зберігаємо в БД
        Prediction.objects.create(
            user=request.user,
            gender=data['Gender'],
            married=data['Married'],
            dependents=data['Dependents'],
            education=data['Education'],
            self_employed=data['Self_Employed'],
            applicant_income=data['ApplicantIncome'],
            coapplicant_income=data['CoapplicantIncome'],
            loan_amount=data['LoanAmount'],
            loan_amount_term=data['Loan_Amount_Term'],
            credit_history=data['Credit_History'],
            property_area=data['Property_Area'],
            result=prediction
        )
        return render(request, 'predictor/result.html', {'result': prediction})
    return render(request, 'predictor/form.html')

@login_required
def history_view(request):
    predictions = Prediction.objects.filter(user=request.user).order_by('-timestamp')
    return render(request, 'predictor/history.html', {'predictions': predictions})

@login_required
def detail_view(request, pk):
    prediction = get_object_or_404(Prediction, pk=pk, user=request.user)
    return render(request, 'predictor/detail.html', {'prediction': prediction})
