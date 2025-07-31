from django.shortcuts import render

# Create your views here.
from django.shortcuts import render
from .forms import LoanForm
import joblib
import pandas as pd

# завантаження моделі
model = joblib.load('model.pkl')

def predict_view(request):
    result = None
    if request.method == 'POST':
        form = LoanForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            df = pd.DataFrame([data])
            df['Credit_History'] = df['Credit_History'].astype(float)
            result = model.predict(df)[0]
    else:
        form = LoanForm()

    return render(request, 'predictor/form.html', {'form': form, 'result': result})