import pandas as pd
import numpy as np
import plotly.express as px
import streamlit as st
import os

def get_session_results(path, file):
    df_results = pd.read_csv(f'{path}/{file}', nrows=20)
    return (df_results)

def get_session_penalties(path, file):
    df_penalties = pd.read_csv(f'{path}/{file}', skiprows=22)
    return (df_penalties)

df_tracks = pd.DataFrame({
    'track_id': np.arange(0, 11, 1),
    'track_name': [
        'Bahrain', 'Hungary', 'Miami',
        'Great Britain', 'Spain', 'Austria',
        'Belgium', 'Singapore', 'Lusail',
        'Mexico', 'Abu Dhabi'
    ]
})

df_drivers = pd.DataFrame({
    'Driver_Id': [0, 1, 2, 3, 4, 5, 6, 7, 8],
    'Driver': [
        'Aron-Senna',
        'Gargar-Garrari',
        'Ronbonjovi',
        'Matt',
        'F1GAV1977',
        'crushedtitan 67',
        'Zarxi',
        'Sulphix',
        'GreekFazeek'
    ],
    'Driver_Name': [
        'Aron',
        'Gareth',
        'Ron',
        'Matt',
        'Gav',
        'Rebecca',
        'Jack',
        'Brandon',
        'Greek'
    ],
    'Team': [
        'Visa Cash App Racing Bulls',
        'Scuderia Ferrari HP',
        'Williams',
        'Alpine',
        'McLaren',
        'Scuderia Ferrari HP',
        'Mercedes-AMG Petronas',
        'Mercedes-AMG Petronas',
        'Red Bull'
    ]
})

team_color_map = {
    'Visa Cash App Racing Bulls': '#6C98FF',
    'Scuderia Ferrari HP': '#ED1131',
    'Williams': '#91D1F9',
    'Alpine': '#FF87BC',
    'McLaren': '#FF8000',
    'Mercedes-AMG Petronas': '#27F4D2',
    'Red Bull': '#062F6D'
}

driver_color_map = {
    'Matt': '#FF87BC',
    'Gareth': '#ED1131',
    'Ron': '#91D1F9',
    'Aron': '#6C98FF',
    'Jack': '#27F4D2',
    'Brandon': '#27F4D2',
    'Rebecca': '#ED1131',
    'Greek': '#062F6D',
    'Gav': '#FF8000'
}

session_results_path = './data/'

session_results_files = os.listdir(session_results_path)
session_results_file_list = [ file for file in session_results_files if file.endswith('.csv') ]
session_results_file_list.sort()

df_session_results = pd.concat(
    [get_session_results(session_results_path, file).assign(track_id=track_id)
     for track_id, file in enumerate(session_results_file_list)]
)

df_session_results = df_session_results.merge(
    df_tracks,
    on='track_id'
)

df_session_penalties = pd.concat(
    [get_session_penalties(session_results_path, file).assign(track_id=track_id)
     for track_id, file in enumerate(session_results_file_list)]
)

df_session_penalties = df_session_penalties.merge(
    df_tracks,
    on='track_id'
)

df_session_results.columns = df_session_results.columns.str.replace('.', '')
df_session_penalties = df_session_penalties.drop(
    columns=df_session_penalties.columns[df_session_penalties.columns.str.contains('unnamed', case=False)]
)

df_session_results = df_session_results[df_session_results['driver type'] == 'Player']

merged = df_session_penalties.merge(
    df_session_results,
    on=['Driver', 'track_id'],
    how='left',
    indicator=True,
    suffixes=('', '_y')
)

merged = merged[merged['_merge'] == 'both'].drop(columns=['_merge'])
merged = merged.drop(
    columns=df_session_penalties.columns[df_session_penalties.columns.str.contains('_y', case=False)]
)

df_session_penalties = merged[df_session_penalties.columns]

df_session_results = df_session_results.merge(
    df_drivers[['Driver', 'Driver_Name']],
    on='Driver'
)

df_session_penalties = df_session_penalties.merge(
    df_drivers[['Driver', 'Driver_Name']],
    on='Driver'
)

# ---- Streamlit

st.set_page_config(
    page_title='Garrari Cup 2025',
    page_icon=':racing_car:',
    layout='wide'
)

st.title('Garrari Cup 2025')

# st.dataframe(df_session_results)

left_column, right_column = st.columns(2)

# ---- Driver results
df_plot = df_session_results[['Driver_Name', 'Pts']].groupby(
    'Driver_Name', as_index=False
)['Pts'].sum()

df_plot.rename(columns={'Driver_Name': 'Driver'}, inplace=True)

df_plot = df_plot.sort_values(['Pts'], ascending=False)

fig = px.bar(
    df_plot,
    x='Pts',
    y='Driver',
    text_auto=True,
    orientation='h',
    color='Driver',
    color_discrete_map=driver_color_map
)

fig.update_layout(
    barcornerradius=5,
    showlegend=False
)

fig.update_traces(
    textposition='outside'
)

fig.update_xaxes(visible=False)

with left_column:
    st.subheader('Driver Standings')
    st.plotly_chart(fig, use_container_width=True)

# ---- Team results
df_plot = df_session_results[['Team', 'Pts']].groupby(
    'Team', as_index=False
)['Pts'].sum()

df_plot = df_plot.sort_values(['Pts'], ascending=False)

fig = px.bar(
    df_plot,
    x='Pts',
    y='Team',
    text_auto=True,
    orientation='h',
    color='Team',
    color_discrete_map=team_color_map
)

fig.update_layout(
    barcornerradius=5,
    showlegend=False
)

fig.update_traces(
    textposition='outside'
)

fig.update_xaxes(visible=False)

with right_column:
    st.subheader('Constructor Standings')
    st.plotly_chart(fig, use_container_width=True)