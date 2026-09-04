import pandas as pd

class DataCleaner:
    """
    Classe responsable du nettoyage des données INSEE.
    """

    def __init__(self, data):
        self.data = data

    def clean_data(self):
        # Convertir les années en numérique et supprimer les inconnues
        self.data = self.data.copy()  # Forcer une copie explicite du DataFrame
        self.data['annee'] = pd.to_numeric(self.data['annais'], errors='coerce')  # Convertir la colonne 'annais' en numérique
        self.data = self.data.dropna(subset=['annee'])  # Supprimer les lignes avec des NaN dans la colonne 'annee'
        self.data['annee'] = self.data['annee'].astype(int)  # Convertir la colonne 'annee' en entier
        self.data = self.data.drop(columns='annais') # Supprimer la colonne 'annais' devenue inutile

        # Identifier les départements manquants ou inconnus et attribuer "404"
        self.data['dpt'] = self.data['dpt'].replace('XX', '404')
        self.data['dpt'] = pd.to_numeric(self.data['dpt'], errors='coerce') # Convertir en numérique

        # Renommer les colonnes pour simplification
        self.data.rename(columns={'preusuel': 'prenom', 'nombre': 'naissances'}, inplace=True)

        # Extraire les prénoms rares dans une table distincte
        prenoms_rares = self.data[self.data['prenom'] == '_PRENOMS_RARES'].copy()

        # Estimation des prénoms rares (1,5 fois en moyenne)
        prenoms_rares['prenoms_estimes'] = prenoms_rares['naissances'] * (2 / 3)

        # Supprimer les prénoms rares de la table principale
        self.data = self.data[self.data['prenom'] != '_PRENOMS_RARES']

        return self.data, prenoms_rares