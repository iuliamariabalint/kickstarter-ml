"""
O3 - Interactive Kickstarter Campaign Dashboard

Acest script implementeaza un dashboard interactiv pentru analiza
campaniilor Kickstarter, utilizand Plotly si Dash.

Datele sunt citite din fisierul Kickstarter_Visualization.csv,
pregatit in etapa de preprocesare pentru Power BI.
Analiza include campaniile lansate pana in anul 2017.

Dashboardul contine patru vizualizari:
- Rata de succes pentru fiecare categorie principala;
- Evolutia numarului de campanii pe ani;
- Obiectivul mediu de finantare vs. suma medie atrasa;
- Distributia campaniilor reusite si nereusite.

Un filtru interactiv permite selectarea tarii, iar toate cele
patru grafice sunt actualizate automat printr-un callback Dash.

Biblioteci utilizate: pandas, plotly, dash.
"""

import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

ds = pd.read_csv("kickstarter-ml/data/Kickstarter_Visualization.csv")


# Excludem anul 2018, pentru care datele sunt incomplete
ds = ds[(ds['launch_year'] <= 2017)].copy()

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

# Initializam aplicatia web Dash
app = Dash(__name__)

# Definim pagina: titlu, filtru dupa tara si patru grafice
app.layout = html.Div([
    html.H1("Kickstarter Crowdfunding Campaign Analysis", 
            style={'textAlign': 'center'}),
    # Cream filtru pentru selectarea tarii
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
        dcc.Graph(id='success-chart'),
        dcc.Graph(id='year-chart'),
        dcc.Graph(id='funding-chart'),
        dcc.Graph(id='outcome-chart')
    ], style={'display': 'grid', 
              'gridTemplateColumns': 'minmax(0, 1fr) minmax(0, 1fr)', 
              'gap': '20px'})
])

# Actualizam toate cele patru grafice cand se schimba tara selectata
@app.callback(
    Output('success-chart', 'figure'),
    Output('year-chart', 'figure'),
    Output('funding-chart', 'figure'),
    Output('outcome-chart', 'figure'),
    Input('country-filter', 'value')
)

def update_charts(selected_country):
    """
    Actualizeaza cele patru grafice in functie de tara selectata.

    Args:
        selected_country: Codul tarii selectate sau 'all'.

    Returns:
        Patru figuri Plotly actualizate pentru selectia curenta.
    """
    # Selectam campaniile din tara aleasa sau toate campaniile
    if selected_country == 'all':
        filtered_ds = ds
    else:
        filtered_ds = ds[ds['country'] == selected_country]

    # Calculam rata de succes ca medie a indicatorului binar is_successful
    success_by_category = (
        filtered_ds.groupby('main_category')['is_successful']
        .mean()
        .reset_index()
    )

    # Construim Bar Chart-ul cu ratele de succes pe categorii
    updated_fig = px.bar(
        success_by_category,
        x='is_successful',
        y='main_category',
        orientation='h',
        labels={'is_successful': 'Success Rate', 'main_category': 'Main Category'},
        title='Kickstarter Success Rate by Category'
    )
    updated_fig.update_xaxes(tickformat='.0%')
    updated_fig.update_traces(texttemplate='%{x:.2%}', textposition='outside')
    max_rate = success_by_category['is_successful'].max()
    updated_fig.update_xaxes(range=[0, max_rate * 1.15])
    updated_fig.update_yaxes(categoryorder='total ascending')

   	# Numaram campaniile lansate in fiecare an
    campaigns_by_year = (
        filtered_ds.groupby('launch_year')
        .size()
        .reset_index(name='campaign_count')
        .sort_values(by='launch_year')
    )

    # Construim Line Chart-ul pentru evolutia anuala
    updated_year = px.line(
        campaigns_by_year,
        x='launch_year',
        y='campaign_count',
        labels={'launch_year': 'Launch Year', 'campaign_count': 'Number of Campaigns'},
        title='Kickstarter Campaigns by Year'
    )
    updated_year.update_xaxes(dtick=1)

    # Calculam obiectivul si finantarea medie pentru fiecare categorie
    funding_by_category = (
        filtered_ds.groupby('main_category')
        .agg({'usd_goal_real': 'mean', 'usd_pledged_real': 'mean'})
        .reset_index()
    )

    # Construim Scatter Plot-ul: fiecare punct reprezinta o categorie
    updated_funding = px.scatter(
        funding_by_category,
        x='usd_goal_real',
        y='usd_pledged_real',
        hover_name='main_category',
        labels={'usd_goal_real': 'Average Funding Goal (USD)', 'usd_pledged_real': 'Average Pledged Amount (USD)'},
        title='Average Funding Goal vs Average Pledged Amount by Category'
    )
    max_goal = funding_by_category['usd_goal_real'].max()
    updated_funding.update_xaxes(range=[0, max_goal * 1.1])
    updated_funding.update_traces(marker=dict(size=10))

    # Numaram campaniile reusite si nereusite
    outcome_counts = (
        filtered_ds.groupby('outcome')
        .size()
        .reset_index(name='campaign_count')
    )

    # Construim Donut Chart-ul pentru distributia rezultatelor
    updated_outcome = px.pie(
        outcome_counts,
        names='outcome',
        values='campaign_count',
        hole=0.55,
        title='Kickstarter Campaign Outcomes'
    )
    updated_outcome.update_traces(texttemplate='%{label}<br>%{percent:.2%}', textposition='outside')

    return updated_fig, updated_year, updated_funding, updated_outcome


# Pornim serverul Dash
if __name__ == '__main__':
    app.run(debug=True)