class DataAnalyser:
    """
    Classe responsable de l'analyse des données des prénoms.
    """
    def __init__(self, data, prenoms_rares):
        self.data = data
        self.prenoms_rares = prenoms_rares

    def calcul_total(self, dpt=None):
        if dpt:
            dpt = int(dpt)
            data = self.data[self.data['dpt'] == dpt]
            prenoms_rares = self.prenoms_rares[self.prenoms_rares['dpt'] == dpt]
        else:
            data = self.data
            prenoms_rares = self.prenoms_rares

        # Calculer le nombre total de naissances et de prénoms par année
        total_par_annee = data.groupby('annee').agg(
            total_naissances=('naissances', 'sum'),
            total_prenoms=('prenom', 'nunique')
        ).reset_index()
        
        # Ajouter le poids estimé des prénoms rares
        total_par_annee['total_naissances'] += prenoms_rares.groupby('annee')['naissances'].sum().reindex(
            total_par_annee['annee'], fill_value=0).values
        total_par_annee['total_prenoms'] += prenoms_rares.groupby('annee')['prenoms_estimes'].sum().reindex(
            total_par_annee['annee'], fill_value=0).values
        # Arrondir les valeurs total_premons
        total_par_annee['total_prenoms'] = total_par_annee['total_prenoms'].astype(int)
        
        # Calculer le nombre moyen de naissances par prénom par année
        total_par_annee['moyenne_naissances'] = total_par_annee['total_naissances'] / total_par_annee['total_prenoms']
        return total_par_annee
    
    def popularite_prenoms(self, total_par_annee, dpt=None):
        if dpt:
            dpt = int(dpt)
            data = self.data[self.data['dpt'] == dpt]
        else:
            data = self.data.groupby(['annee', 'prenom', 'sexe']).agg(
                naissances=('naissances', 'sum')
            ).reset_index()
        
        # Fusionner avec les données globales pour ajouter les totaux
        prenoms_data = data.merge(total_par_annee, on='annee', how='left')
        
        # Calculer l'indice de popularité normalisé
        prenoms_data['indice_popularite'] = prenoms_data['naissances'] / prenoms_data['moyenne_naissances']

        return prenoms_data
    
    def filtered_prenoms(self, prenoms_data, prenoms_a_analyser, sexe='1'):
        """
        Filtre les données pour un ensemble de prénoms spécifiques et un sexe donné.
        """
        # Convertir le sexe en entier pour assurer une comparaison correcte
        sexe = int(sexe)

        filtered_prenoms_data = prenoms_data[
            (prenoms_data['prenom'].isin(prenoms_a_analyser)) &
            (prenoms_data['sexe'] == sexe)
        ]
        return filtered_prenoms_data
    
    def top_prenoms(self, prenoms_data, annee, sexe='1', top=100):
        # Convertir le sexe en entier pour assurer une comparaison correcte
        sexe = int(sexe)

        # Filtrer les données pour l'année et le sexe spécifiés
        top_prenoms_data = prenoms_data[(prenoms_data['annee'] == annee) & (prenoms_data['sexe'] == sexe)]

        # Regrouper par prénom et sommer les naissances
        top_prenoms_data = top_prenoms_data.groupby('prenom').agg(
            naissances=('naissances', 'sum')
        ).reset_index()

        # Trier par nombre de naissances et garder les 'top' premiers
        top_prenoms_data = top_prenoms_data.sort_values('naissances', ascending=False).head(top)

        return top_prenoms_data
    
    def trending_prenoms(self, prenoms_data, annee_debut=2017, annee_fin=2022, sexe='1', top=10, floor=15):
        # Convertir le sexe en entier pour assurer une comparaison correcte
        sexe = int(sexe)
       
        # Filtrer les données pour les années et le sexe spécifiés
        trending_prenoms_data = prenoms_data[
            ((prenoms_data['annee'] == annee_debut) | (prenoms_data['annee'] == annee_fin)) &
            (prenoms_data['sexe'] == sexe)
        ]

        # Pivot pour avoir une ligne par prénom avec les indices de popularité pour chaque année
        trending_prenoms_data = trending_prenoms_data.pivot_table(
            index='prenom',
            columns='annee',
            values='indice_popularite',
            aggfunc='sum'  # Si plusieurs lignes pour le même prénom et année
        ).reset_index()

        # Supprimer les prénoms qui n'apparaissent pas dans les deux années
        trending_prenoms_data = trending_prenoms_data.dropna(subset=[annee_debut, annee_fin])
        # Calculer la variation de popularité
        trending_prenoms_data['variation_popularite'] = trending_prenoms_data[annee_fin] / trending_prenoms_data[annee_debut]
        # Filtrer les prénoms avec un nombre minimum de naissances
        trending_prenoms_data = trending_prenoms_data[trending_prenoms_data[annee_fin] > floor]
        # Trier par variation de popularité et garder les 'top' premiers
        trending_prenoms_data = trending_prenoms_data.sort_values('variation_popularite', ascending=False).head(top)

        return trending_prenoms_data
            


