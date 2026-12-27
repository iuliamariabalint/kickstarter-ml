"""
O3 - Kickstarter Data Preparation for Visualization

Acest script pregateste setul de date Kickstarter Projects
pentru realizarea rapoartelor in Power BI si Python Dash.
"""

import pandas as pd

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

# GRUPAM REZULTATELE CAMPANIILOR PENTRU VIZUALIZARE
ds['outcome'] = ds['state'].replace({'failed': 'not successful', 'canceled': 'not successful', 'suspended': 'not successful'})
print(ds['outcome'].value_counts())
print("\nDimensiunea dupa fuziunea claselor:", ds.shape)

# GENERAM UN INDICATOR PENTRU RATA DE SUCCES
ds['is_successful'] = (ds['state'] == 'successful').astype(int)

# SELECTAM ATRIBUTELE RELEVANTE PENTRU VIZUALIZARE
ds = ds[['ID', 'category', 'main_category', 'country', 'currency', 'state', 'outcome', 'is_successful', 'usd_goal_real', 
         'usd_pledged_real', 'backers', 'campaign_duration', 'launch_year', 'launch_month']].copy()

# VERIFICAM DATASET-UL
print("Dimensiunea finala:", ds.shape)
print("Distributia claselor:")
print(ds['outcome'].value_counts())
print("Rata de succes:", round(ds['outcome'].value_counts()['successful'] / len(ds) * 100, 2), "%")


# SALVAM DATASET-UL PENTRU POWER BI
ds.to_csv("kickstarter-ml/data/Kickstarter_Visualization.csv", index=False)

print("Datasetul pentru Power BI a fost salvat.")