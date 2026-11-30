"""
Scriptul reproduce operatiile de preprocesare implementate
in RapidMiner: generarea atributelor, filtrarea inregistrarilor,
fuziunea claselor, selectarea atributelor, stabilirea variabilei tinta si transformarea
variabilelor categorice in variabile numerice.

Scopul este pregatirea datelor pentru predictia succesului campaniilor de crowdfunding, 
prin clasificare binara, folosind caracteristici cunoscute inainte de lansare.
"""

import pandas as pd
import matplotlib.pyplot as plt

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

# FUZIUNEA CLASELOR PENTRU CLASIFICARE BINARA
ds['outcome'] = ds['state'].replace({'failed': 'not successful', 'canceled': 'not successful', 'suspended': 'not successful'})
print(ds['outcome'].value_counts())
print("\nDimensiunea dupa fuziunea claselor:", ds.shape)

# SELECTAM ATRIBUTELE RELEVANTE PENTRU MODELARE
ds = ds[['category', 'main_category','country', 'currency', 'usd_goal_real', 'campaign_duration', 'launch_year', 'launch_month', 'outcome']].copy()
print("\nDimensiunea dupa selectarea atributelor relevante:", ds.shape)
print("Atribute pastrate: ", ds.columns.tolist())

# Verificam daca exista valori lipsa in dataset
print("\nValori lipsa pentru fiecare atribut:")
print(ds.isna().sum())

# SETAM VARIABILA TINTA
y = ds['outcome']
x = ds.drop(columns=['outcome'])

# TRANSFORMAM ATRIBUTELE CATEGORICE IN NUMERICE
categorical_columns = ['category', 'main_category', 'country', 'currency', 'launch_month']
x = pd.get_dummies(x, columns=categorical_columns, dtype="uint8")
print("\nDimensiunea dupa transformarea atributelor categorice:", x.shape)
print("Coloane generate pentru launch_month: \n", x.filter(like='launch_month').head())

# Salvam dataset-ul final preprocesat
ds_final = x.copy()
ds_final['outcome'] = y
print("Dimensiunea finala: ", ds_final.shape)

# Verificari finale
print("\nDistributia claselor:")
print(ds_final['outcome'].value_counts())

print("\nNumar predictori:", x.shape[1])

# SALVAM DATASET-UL PREPROCESAT INTR-UN FISIER CSV
ds_final.to_csv("kickstarter-ml/data/Kickstarter_Preprocessed_Classification.csv", index=False)

# VIZUALIZAM DISTRIBUTIA CLASELOR
class_counts = ds_final['outcome'].value_counts()

# Cream un grafic cu bare
plt.figure(figsize=(8, 5))
bars = plt.bar(class_counts.index, class_counts.values)
plt.bar_label(bars)

plt.title("Classification class distribution")
plt.xlabel("Outcome")
plt.ylabel("Number of projects")

# Salvam si afisam graficul
plt.savefig("kickstarter-ml/O1_preprocessing/figures/classification_class_distribution.png", dpi=300)
plt.show()