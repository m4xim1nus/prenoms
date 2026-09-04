import plotly.express as px

class DataVisualizer:
    """
    Classe pour gérer les visualisations des données.
    """

    def visualiser_tendance_globale(self, total_par_annee):
        """
        Visualise l'évolution globale des prénoms.
        """
        fig = px.line(
            total_par_annee,
            x="annee",
            y=["moyenne_naissances", "total_naissances", "total_prenoms"],
            labels={"value": "Nombre", "variable": "Indicateur", "annee": "Année"},
            title="Evolution globale des prénoms"
        )
        fig.update_layout(legend_title="Indicateur")
        fig.show()

    def visualiser_prenoms_cibles(self, filtered_data, prenoms, metric="indice_popularite"):
        """
        Visualise l'évolution de prénoms spécifiques.
        """
        filtered_data = filtered_data[filtered_data["prenom"].isin(prenoms)]
        fig = px.line(
            filtered_data,
            x="annee",
            y=metric,
            color="prenom",
            labels={metric: "Valeur (log)", "annee": "Année"},
            title=f"Evolution des prénoms : {', '.join(prenoms)} ({metric})"
        )
        # Ajouter une échelle logarithmique à l'axe des y
        fig.update_yaxes(type="log")
        fig.update_layout(legend_title="Prénoms")
        fig.show()
