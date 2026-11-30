"""
Scriptul reproduce operatiile de preprocesare implementate in RapidMiner
pentru problema de regresie: generarea atributelor, filtrarea inregistrarilor,
selectarea atributelor, stabilirea variabilei tinta si transformarea
variabilelor categorice in variabile numerice.

Scopul este pregatirea datelor pentru estimarea sumei atrase de campaniile 
Kickstarter (usd_pledged_real), folosind caracteristici cunoscute inainte de lansare.
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

ds = pd.read_csv("kickstarter-ml/data/ks-projects-201801.csv")

# Afisam dimensiunea dataset-ului, primele 5 inregistrari si numele + tipul atributelor
print("Dimensiune ds: ", ds.shape)
print("\n Primele 5 inregistrari: \n", ds.head(5))
ds.info()

# GENERAM ATRIBUTE
# Convertim coloanele din text in datetime
launched_dt = pd.to_datetime(ds['launched'], format='%Y-%m-%d %H:%M:%S')
deadline_dt = pd.to_datetime(ds['deadline'], format='%Y-%m-%d')

# Calculam durata campaniei in zile si extragem anul si luna lansarii
ds['campaign_duration'] = (deadline_dt - launched_dt).dt.days
ds['launch_year'] = launched_dt.dt.year
ds['launch_month'] = launched_dt.dt.month

#Afisam primele 5 inregistrari pentru a verifica daca atributele au fost adaugate corect si dimensiunea datasetului
print("Atribute adaugate: \n", ds[['campaign_duration', 'launch_year', 'launch_month']].head(5))
print("\nDimensiunea dupa generarea atributelor:", ds.shape)

# FILTRAM INREGISTRARILE (le pastram doar pe cele cu rezultat final cunoscut)
valid_states = ['successful', 'failed', 'canceled', 'suspended']
ds = ds[ds['state'].isin(valid_states)].copy()

print("\nDimensiunea dupa filtrare:", ds.shape)
print(ds['state'].value_counts())

invalid_launch_date = "1970-01-01 01:00:00"
anomalies = ds[ds['launched'] == invalid_launch_date]

print("Inregistrari cu data de lansare invalida: \n", anomalies[["ID", "launched", "campaign_duration"]],
       "\nNumar de inregistrari cu data de lansare invalida:", len(anomalies))

ds = ds[ds['launched'] != invalid_launch_date].copy()
print("\nDimensiunea dupa eliminarea anomaliilor:", ds.shape)


# SELECTAM ATRIBUTELE RELEVANTE PENTRU MODELARE
ds = ds[['category', 'main_category','country', 'currency', 'usd_goal_real', 'campaign_duration', 'launch_year', 'launch_month', 'usd_pledged_real']].copy()
print("\nDimensiunea dupa selectarea atributelor relevante:", ds.shape)
print("Atribute pastrate: ", ds.columns.tolist())

# Verificam daca exista valori lipsa in dataset
print("\nValori lipsa pentru fiecare atribut:")
print(ds.isna().sum())

# SETAM VARIABILA TINTA
y = ds['usd_pledged_real']
x = ds.drop(columns=['usd_pledged_real'])

# TRANSFORMAM ATRIBUTELE CATEGORICE IN NUMERICE
categorical_columns = ['category', 'main_category', 'country', 'currency', 'launch_month']
x = pd.get_dummies(x, columns=categorical_columns, dtype="uint8")
print("\nDimensiunea dupa transformarea atributelor categorice:", x.shape)
print("Coloane generate pentru launch_month: \n", x.filter(like='launch_month').head())

# Salvam dataset-ul final preprocesat
ds_final = x.copy()
ds_final['usd_pledged_real'] = y
print("Dimensiunea finala: ", ds_final.shape)

# Verificari finale
print("\nStatistici pentru variabila tinta:")
print(ds_final['usd_pledged_real'].describe())

print("\nNumar predictori:", x.shape[1])

# SALVAM DATASET-UL PREPROCESAT INTR-UN FISIER CSV
ds_final.to_csv("kickstarter-ml/data/Kickstarter_Preprocessed_Regression.csv", index=False)

# VIZUALIZAM DISTRIBUTIA VARIABILEI TINTA
# Folosim log1p pentru a reduce efectul valorilor extreme si a vizualiza mai bine distributia
pledged_log = np.log1p(ds_final['usd_pledged_real'])

# Cream histograma
plt.figure(figsize=(8, 5))
plt.hist(pledged_log, bins=50)

plt.title("Regression target distribution")
plt.xlabel("log(1 + Pledged Amount in USD)")
plt.ylabel("Number of Projects")

# Salvam si afisam graficul
plt.savefig("kickstarter-ml/O1_preprocessing/figures/regression_target_distribution.png", dpi=300)
plt.show()