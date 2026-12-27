import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

ds = pd.read_csv("kickstarter-ml/data/Kickstarter_Visualization.csv")

# print("Dimensiune ds: ", ds.shape)

#Excludem campaniile lansate dupa 2017 deoarece sunt incomplete
ds = ds[(ds['launch_year'] <= 2017)].copy()

# print("\nDimensiunea dupa filtrare:", ds.shape)
# print("\nDistributia anilor de lansare:",ds['launch_year'].value_counts())
# print("\nDistributia rezultatelor:",ds['outcome'].value_counts())

# Mapam codurile tarilor la denumirile complete
country_names = {
    'AT': 'Austria',
    'AU': 'Australia',
    'BE': 'Belgium',
    'CA': 'Canada',
    'CH': 'Switzerland',
    'DE': 'Germany',
    'DK': 'Denmark',
    'ES': 'Spain',
    'FR': 'France',
    'GB': 'United Kingdom',
    'HK': 'Hong Kong',
    'IE': 'Ireland',
    'IT': 'Italy',
    'JP': 'Japan',
    'LU': 'Luxembourg',
    'MX': 'Mexico',
    'NL': 'Netherlands',
    'NO': 'Norway',
    'NZ': 'New Zealand',
    'SE': 'Sweden',
    'SG': 'Singapore',
    'US': 'United States',
    'N,0"': 'Unknown country'
}

#Calculam rata de succes pentru fiecare categorie
success_by_category = (
    ds.groupby('main_category')['is_successful']
    .mean()
    .reset_index()
)

# print(success_by_category)

#Grafic cu bare orizontale pentru rata de succes pe categorii
fig = px.bar(
    success_by_category,
    x='is_successful',
    y='main_category',
    orientation='h',
    labels={'is_successful': 'Success Rate', 'main_category': 'Main Category'},
    title='Kickstarter Success Rate by Category'
)

#Afisam rata de succes la capatul barelor ca procent si lasam spatiu pentru etichete
fig.update_xaxes(tickformat='.0%')
fig.update_traces(texttemplate='%{x:.2%}', textposition='outside')
max_rate = success_by_category['is_successful'].max()
fig.update_xaxes(range=[0, max_rate * 1.15])

fig.update_yaxes(categoryorder='total ascending')

# fig.show()

# Calculam numarul de campanii lansate in fiecare an

campaigns_by_year = (
    ds.groupby('launch_year')
    .size()
    .reset_index(name='campaign_count')
    .sort_values(by='launch_year')
)

# print(campaigns_by_year)

# Grafic liniar - evolutia numarului de campanii pe ani
fig_year = px.line(
    campaigns_by_year,
    x='launch_year',
    y='campaign_count',
    labels={'launch_year': 'Launch Year', 'campaign_count': 'Number of Campaigns'},
    title='Kickstarter Campaigns by Year'
)
# Afisam numarul de campanii in fiecare an
fig_year.update_xaxes(dtick=1)
# fig_year.show()

#Calculam mediile financiare pentru fiecare categorie principala
funding_by_category = (
    ds.groupby('main_category')
    .agg({'usd_goal_real': 'mean', 'usd_pledged_real': 'mean'})
    .reset_index()
)

# print(funding_by_category.round(2))

# Scatter Plot - obiectivul mediu vs finantarea medie pentru fiecare categorie principala
fig_funding = px.scatter(
    funding_by_category,
    x='usd_goal_real',
    y='usd_pledged_real',
    hover_name='main_category',
    labels={'usd_goal_real': 'Average Funding Goal (USD)', 'usd_pledged_real': 'Average Pledged Amount (USD)'},
    title='Average Funding Goal vs Average Pledged Amount by Category'
)
# Adaptam axa X la obiectivul maxim din datele filtrate
max_goal = funding_by_category['usd_goal_real'].max()
fig_funding.update_xaxes(range=[0, max_goal * 1.1])
fig_funding.update_traces(marker=dict(size=10))

# fig_funding.show()

# Calculam numarul de campanii pentru fiecare rezultat
outcome_counts = (
    ds.groupby('outcome')
    .size()
    .reset_index(name='campaign_count')
)

# print(outcome_counts)

#Donut Chart - distributia rezultatelor campaniilor
fig_outcome = px.pie(
    outcome_counts,
    names='outcome',
    values='campaign_count',
    hole=0.55,
    title='Kickstarter Campaign Outcomes'
)
fig_outcome.update_traces(texttemplate='%{label}<br>%{percent:.2%}', textposition='outside')
# fig_outcome.show()

#Cream aplicatia Dash pentru vizualizare interactiva
app = Dash(__name__)

# Cream layout-ul aplicatiei
app.layout = html.Div([
    html.H1("Kickstarter Crowdfunding Campaign Analysis", 
            style={'textAlign': 'center'}),
    #Cream filtru pentru selectarea tarii
        html.Div([
            html.Label("Select Country:"),
            dcc.Dropdown(
                id='country-filter',
                options=[
                    {'label': 'All Countries', 'value': 'all'}] +
                    [{'label': country_names.get(country, country), 'value': country} 
                    for country in sorted(ds['country'].dropna().unique())
                    ],
                value='all',
                clearable=False
            )
        ], style = {'width': '300px', 'margin': '20px auto'}),
    html.Div([
        dcc.Graph(id='success-chart', figure=fig),
        dcc.Graph(id='year-chart', figure=fig_year),
        dcc.Graph(id='funding-chart', figure=fig_funding),
        dcc.Graph(id='outcome-chart', figure=fig_outcome)
    ], style={'display': 'grid', 
              'grid-template-columns': 'minmax(0, 1fr) minmax(0, 1fr)', 
              'gap': '20px'})
])

# Actualizam rata de succes cand utilizatorul selecteaza o tara
@app.callback(
    Output('success-chart', 'figure'),
    Output('year-chart', 'figure'),
    Output('funding-chart', 'figure'),
    Output('outcome-chart', 'figure'),
    Input('country-filter', 'value')
)

def update__charts(selected_country):

    display_country = (
    'All countries'
    if selected_country == 'all'
    else country_names.get(selected_country, selected_country)
    )

    # Filtram datele doar daca a fost selectata o tara specifica
    if selected_country == 'all':
        filtered_ds = ds
    else:
        filtered_ds = ds[ds['country'] == selected_country]

    # Recalculam rata de succes pentru tara selectata
    success_by_category = (
        filtered_ds.groupby('main_category')['is_successful']
        .mean()
        .reset_index()
    )

    #Reconstruim graficul folosind datele filtrate
    updated_fig = px.bar(
        success_by_category,
        x='is_successful',
        y='main_category',
        orientation='h',
        labels={'is_successful': 'Success Rate', 'main_category': 'Main Category'},
        title=f'Kickstarter Success Rate by Category ({display_country})'
    )
    updated_fig.update_xaxes(tickformat='.0%')
    updated_fig.update_traces(texttemplate='%{x:.2%}', textposition='outside')
    max_rate = success_by_category['is_successful'].max()
    updated_fig.update_xaxes(range=[0, max_rate * 1.15])
    updated_fig.update_yaxes(categoryorder='total ascending')

    # Recalculam numarul de campanii pe ani pentru tara selectata
    campaigns_by_year = (
    filtered_ds.groupby('launch_year')
    .size()
    .reset_index(name='campaign_count')
    .sort_values(by='launch_year')
    )

    #Reconstruim Line Chart-ul folosind datele filtrate
    updated_year = px.line(
    campaigns_by_year,
    x='launch_year',
    y='campaign_count',
    labels={'launch_year': 'Launch Year', 'campaign_count': 'Number of Campaigns'},
    title=f'Kickstarter Campaigns by Year ({display_country})'
    )
    updated_year.update_xaxes(dtick=1)

    # SCATTER PLOT - mediile financiare pentru tara selectata
    funding_by_category = (
    filtered_ds.groupby('main_category')
    .agg({'usd_goal_real': 'mean', 'usd_pledged_real': 'mean'})
    .reset_index()
    )

    updated_funding = px.scatter(
    funding_by_category,
    x='usd_goal_real',
    y='usd_pledged_real',
    hover_name='main_category',
    labels={'usd_goal_real': 'Average Funding Goal (USD)', 'usd_pledged_real': 'Average Pledged Amount (USD)'},
    title=f'Average Funding Goal vs Average Pledged Amount by Category ({display_country})'
    )

    max_goal = funding_by_category['usd_goal_real'].max()
    updated_funding.update_xaxes(range=[0, max_goal * 1.1])
    updated_funding.update_traces(marker=dict(size=10))

    # Recalculam numarul de campanii pentru fiecare rezultat pe tari
    outcome_counts = (
    filtered_ds.groupby('outcome')
    .size()
    .reset_index(name='campaign_count')
    )

    #Donut Chart - distributia rezultatelor pentru tara selectata
    updated_outcome = px.pie(
    outcome_counts,
    names='outcome',
    values='campaign_count',
    hole=0.55,
    title=f'Kickstarter Campaign Outcomes ({display_country})'
    )
    updated_outcome.update_traces(texttemplate='%{label}<br>%{percent:.2%}', textposition='outside')
    return updated_fig, updated_year, updated_funding, updated_outcome


# Pornim serverul Dash
if __name__ == '__main__':
    app.run(debug=True)