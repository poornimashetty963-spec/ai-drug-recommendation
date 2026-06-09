import pandas as pd
import numpy as np
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'drugs.csv')

def load_drug_data():
    df = pd.read_csv(DATA_PATH)
    return df

def clean_data(df):
    df = df.drop_duplicates(subset=['Drug Name'])
    df['Drug Name'] = df['Drug Name'].str.strip().str.title()
    df['Uses'] = df['Uses'].str.strip()
    df['Side Effects'] = df['Side Effects'].str.strip()
    df['Alternatives'] = df['Alternatives'].str.strip()
    df['Composition'] = df['Composition'].str.strip()
    return df

def get_drug_mappings(df):
    name_to_info = {}
    for _, row in df.iterrows():
        name_to_info[row['Drug Name'].lower()] = {
            'name': row['Drug Name'],
            'uses': row['Uses'],
            'side_effects': row['Side Effects'],
            'alternatives': [a.strip() for a in row['Alternatives'].split(',')],
            'composition': row['Composition'],
            'category': row['Category'],
            'therapeutic_class': row['Therapeutic Class'],
            'risk_level': row['Risk Level']
        }
    return name_to_info

def load_and_clean():
    df = load_drug_data()
    df = clean_data(df)
    mappings = get_drug_mappings(df)
    return df, mappings
