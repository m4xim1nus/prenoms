from data_cleaning import DataCleaner
from data_analysis import DataAnalyser
from data_visualisation import DataVisualizer

class WorkflowManager:
    """
    Classe qui gère le workflow complet pour l'analyse et la visualisation des données.
    """
    def __init__(self, data):
        self.cleaner = DataCleaner(data)
        self.data, self.prenoms_rares = self.cleaner.clean_data()
        self.analyzer = DataAnalyser(self.data, self.prenoms_rares)
        self.visualizer = DataVisualizer()

    def filtrer_prenoms(self, prenoms_a_analyser, sexe='1', dpt=None):
        """
        Filtre les prénoms spécifiques pour un sexe et un département donnés.
        """
        total_par_annee = self.analyzer.calcul_total(dpt)
        prenoms_data = self.analyzer.popularite_prenoms(total_par_annee, dpt)
        filtered_prenoms = self.analyzer.filtered_prenoms(prenoms_data, prenoms_a_analyser, sexe)

        filtered_prenoms.to_csv('data/output/filtered_prenoms.csv', index=False)
        return filtered_prenoms

    def topper_prenoms(self, annee, sexe='1', top=100, dpt=None):
        """
        Récupère les prénoms les plus populaires pour une année et un sexe donnés.
        """
        total_par_annee = self.analyzer.calcul_total(dpt)
        prenoms_data = self.analyzer.popularite_prenoms(total_par_annee, dpt)
        top_prenoms = self.analyzer.top_prenoms(prenoms_data, annee, sexe, top)

        top_prenoms.to_csv('data/output/top_prenoms.csv', index=False)    
        return self.analyzer.top_prenoms(prenoms_data, annee, sexe, top)

    def trender_prenoms(self, annee_debut=2017, annee_fin=2022, sexe='1', top=10, floor=15, dpt=None):
        """
        Identifie les prénoms en tendance entre deux années pour un sexe donné.
        """
        total_par_annee = self.analyzer.calcul_total(dpt)
        prenoms_data = self.analyzer.popularite_prenoms(total_par_annee, dpt)
        trending_prenoms = self.analyzer.trending_prenoms(prenoms_data, annee_debut, annee_fin, sexe, top, floor)
        
        trending_prenoms.to_csv('data/output/trending_prenoms.csv', index=False)
        return trending_prenoms

    def visualiser_tendance(self):
        """
        Visualise les tendances globales des prénoms.
        """
        total_par_annee = self.analyzer.calcul_total()
        self.visualizer.visualiser_dispersion_prenoms(total_par_annee)