"""O2 - Problema 1: Clasificare binara
Predictia succesului unui proiect Kickstarter folosind Decision Tree Classifier. 
Modelul este evaluat folosind stratified 10-fold cross-validation si 
5 metrici de performanta: accuracy, precision, recall, f1 si roc_auc.
Rezultatele sunt salvate intr-un fisier CSV in directorul results.
"""

import pandas as pd
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.tree import DecisionTreeClassifier

#CITIM DATASET-UL DE LA O1
ds = pd.read_csv("kickstarter-ml/data/Kickstarter_Preprocessed_Classification.csv")
print("Dimensiunea dataset-ului preprocesat: ", ds.shape)

#SEPARAREA VARIABILEI TINTA DE PREDICTORI
x = ds.drop(columns=['outcome'])
y = ds['outcome'].map({'successful': 1, 'not successful': 0})  # Transformam etichetele in valori binare

#Verificam daca exista valori necunoscute dupa conversia in 0 si 1
if y.isna().any():
    raise ValueError("Exista valori necunoscute pentru outcome.")

#Verificam predictorii pentru valori lipsa
if x.isna().any().any():
    raise ValueError("Exista valori lipsa in predictori.")

#CONFIGURAM DECISION TREE CLASSIFIER
#Folosim parametri apropiati de cea mai buna configuratie testata in RapidMiner
model = DecisionTreeClassifier(
    criterion='gini',
    max_depth=20,
    min_samples_split=4,
    min_samples_leaf=10,
    random_state=42
)

#CONFIGURAM STRATIFIED 10-FOLD CROSS-VALIDATION
cv = StratifiedKFold(
    n_splits=10, 
    shuffle=True, 
    random_state=42
)

#EVALUAM MODELUL FOLOSIND ACELEASI 5 METRICI CA IN RAPIDMINER
metrics = ['accuracy', 'precision', 'recall', 'f1', 'roc_auc']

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
print("Rezultate evaluare model Decision Tree Classifier:")

for metric in metrics:
    mean_score = results['test_' + metric].mean()
    std_score = results['test_' + metric].std()
    print(f"{metric.capitalize()}: {mean_score:.4f} ± {std_score:.4f}")
    summary.append({"metric": metric, "mean": mean_score, "std": std_score})

#Salvam rezultatele intr-un fisier CSV
pd.DataFrame(summary).to_csv("kickstarter-ml/O2_modeling/results/decision_tree_classification_results.csv", index=False)
