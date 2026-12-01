"""O2 - Problema 2: Regresie - Test 4
Predictia sumei finantate (usd_pledged_real) pentru un proiect Kickstarter folosind 
Random Forest Regressor cu transformarea logaritmica a variabilei tinta.
Modelul este evaluat folosind 10-fold cross-validation 
si 4 metrici de performanta: RMSE, MAE, RRSE si Squared Correlation.
Rezultatele sunt salvate intr-un fisier CSV in directorul results.
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import KFold, cross_validate
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import make_scorer, mean_squared_error, mean_absolute_error
from sklearn.compose import TransformedTargetRegressor

#CITIM DATASET-UL PREPROCESAT PENTRU REGRESIE
ds = pd.read_csv("kickstarter-ml/data/Kickstarter_Preprocessed_Regression.csv")
print("Dimensiunea dataset-ului preprocesat: ", ds.shape)

#SEPARAREA VARIABILEI TINTA DE PREDICTORI
x = ds.drop(columns=['usd_pledged_real'])
y = ds['usd_pledged_real']
#Folosim float32 pentru predictori, ca sa reducem memoria folosita
x = x.astype(np.float32)

#CONFIGURAM RANDOM FOREST REGRESSOR
# Calculam numarul de predictori candidati la fiecare impartire, conform guess subset din RapidMiner
num_features = max(1, int(np.log(x.shape[1]) + 1))

#Configuram parametrii folositi in RapidMiner la TEST 4
model = RandomForestRegressor(
    n_estimators=10,
    criterion='squared_error',
    max_features=num_features,
    max_depth=20,
    bootstrap=True,
    random_state=42,
    n_jobs=1
)

#Transformam variabila tinta folosind log(1+y) pentru a reduce asimetria distributiei
model = TransformedTargetRegressor(
    regressor=model,
    func=np.log1p,  #log(1 + y) pentru a evita problemele cu valori zero
    inverse_func=np.expm1  #Transformam predictiile inapoi la scara originala
)

#CONFIGURAM 10-FOLD CROSS VALIDATION
cv = KFold(
    n_splits=10, 
    shuffle=True, 
    random_state=42
)

#DEFINIM METRICILE DE EVALUARE
metrics = {
    'neg_root_mean_squared_error': make_scorer(
        lambda y_true, y_pred: np.sqrt(mean_squared_error(y_true, y_pred)),
        greater_is_better=False
    ),
    'neg_mean_absolute_error': make_scorer(
        mean_absolute_error, 
        greater_is_better=False
    ),
    'rrse': make_scorer(
        lambda y_true, y_pred: np.sqrt(
            np.sum((y_true - y_pred) ** 2) / 
            np.sum((y_true - np.mean(y_true)) ** 2)
            if np.sum((y_true - np.mean(y_true)) ** 2) > 0 
            else np.nan
        ),
        greater_is_better=False
    ),
    'squared_correlation': make_scorer(
        lambda y_true, y_pred: 
            np.corrcoef(y_true, y_pred)[0, 1] ** 2
            if np.std(y_true) > 0 and np.std(y_pred) > 0 
            else 0.0
    )
}

#EVALUAM MODELUL
results = cross_validate(
    model, 
    x, 
    y, 
    cv=cv, 
    scoring=metrics,
    n_jobs=1,
)

#AFISAM REZULTATELE
summary = []
print("Rezultate evaluare model Random Forest Regressor (cu log):")
for metric in metrics:
    scores = results['test_' + metric]
    if metric != 'squared_correlation':
        scores = -scores  # Invertim semnul pentru metricile negative
    mean_score = scores.mean()
    std_score = scores.std()
    print(f"{metric}: {mean_score:.4f} ± {std_score:.4f}")
    summary.append({"metric": metric, "mean": mean_score, "std": std_score})

#SALVAM REZULTATELE IN CSV
pd.DataFrame(summary).to_csv("kickstarter-ml/O2_modeling/results/random_forest_test4_results.csv", index=False)