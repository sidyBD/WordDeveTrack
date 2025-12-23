import sqlite3
import requests
import os
from os.path import exists
from os import makedirs

## Crée un connexion avec gestionnaire_api pour récupérer les données des pays et indicateurs


class GestionnaireBDD:



    # Gestionnaire base de données : création tables, insertion, requêtes.

    def __init__(self, path="data/worlddev.db"):
        self.conn = sqlite3.connect(path)
        self.creer_tables()

    def creer_tables(self):
        cursor = self.conn.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS PAYS(
            code3 TEXT PRIMARY KEY,
            code2 TEXT,
            nom TEXT,
            capitale TEXT,
            region TEXT,
            population INTEGER,
            superficie REAL,
            drapeau TEXT
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS INDICATEUR(
            id_indic INTEGER PRIMARY KEY AUTOINCREMENT,
            code_indic TEXT,
            nom TEXT
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS VALEUR_INDICATEUR(
            id_val INTEGER PRIMARY KEY AUTOINCREMENT,
            code3 TEXT,
            id_indic INTEGER,
            annee INTEGER,
            valeur REAL,
            FOREIGN KEY(code3) REFERENCES PAYS(code3),
            FOREIGN KEY(id_indic) REFERENCES INDICATEUR(id_indic)
        )
        """)
        self.conn.commit()
        

## Récupérer via les apis et insérer dans la bdd, si pas de bdd alors créer un fichier data avec la bdd dedans.
### Tester avec une boucle sur les pays et indicateurs définis dans collecte.py
    def inserer_pays(self, pays_data):
        cursor = self.conn.cursor()
        cursor.execute("""
        INSERT OR REPLACE INTO PAYS (code3, code2, nom, capitale, region, population, superficie, drapeau)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            pays_data['cca3'],
            pays_data['cca2'],
            pays_data['name']['common'],
            pays_data.get('capital', [''])[0],
            pays_data['region'],
            pays_data.get('population', 0),
            pays_data.get('area', 0.0),
            pays_data['flags']['png']
        ))
        self.conn.commit()

    def inserer_indicateur(self, code_indic, nom):
        cursor = self.conn.cursor()
        cursor.execute("""
        INSERT OR IGNORE INTO INDICATEUR (code_indic, nom)
        VALUES (?, ?)
        """, (code_indic, nom))
        self.conn.commit()

    
    def inserer_valeur_indicateur(self, code3, code_indic, annee, valeur):
        cursor = self.conn.cursor()
        cursor.execute("SELECT id_indic FROM INDICATEUR WHERE code_indic = ?", (code_indic,))
        result = cursor.fetchone()
        if result:
            id_indic = result[0]
            cursor.execute("""
            INSERT INTO VALEUR_INDICATEUR (code3, id_indic, annee, valeur)
            VALUES (?, ?, ?, ?)
            """, (code3, id_indic, annee, valeur))
            self.conn.commit()
    
    
    def fermer(self):
        self.conn.close()

    

    @staticmethod
    def get_kpi(code_pays="FRA", annee=2022):
        conn = sqlite3.connect(GestionnaireBDD.DB_PATH)
        cursor = conn.cursor()

        query = """
        SELECT i.code_indic, v.valeur
        FROM VALEUR_INDICATEUR v
        JOIN INDICATEUR i ON v.id_indic = i.id_indic
        WHERE v.code3 = ? AND v.annee = ?
        """

        cursor.execute(query, (code_pays, annee))
        rows = cursor.fetchall()
        conn.close()

        return {code: valeur for code, valeur in rows}



if __name__ == "__main__":
    DB_PATH = "data/worlddev.db"

    pays_data = {
    "FRA": {"nom": "France", "code2": "FR"},
    "DEU": {"nom": "Allemagne", "code2": "DE"},
    "GBR": {"nom": "Royaume-Uni", "code2": "GB"},
    "BEL": {"nom": "Belgique", "code2": "BE"},
    "FIN": {"nom": "Finlande", "code2": "FI"},
    "ESP": {"nom": "Espagne", "code2": "ES"},
    "ITA": {"nom": "Italie", "code2": "IT"},
    "CAN": {"nom": "Canada", "code2": "CA"},
    "USA": {"nom": "États-Unis", "code2": "US"}
}
    try:
        gestionnaire_bdd = GestionnaireBDD()
        for code3, info in pays_data.items():
                response = requests.get(url=f"https://restcountries.com/v3.1/alpha/{code3}")
                if response.status_code == 200:
                    data = response.json()
                    population = data[0].get("population", 0)
                    region = data[0].get("region", "Unknown")
                    area = data[0].get("area", 0.0)
                    capital = data[0].get("capital", [""])[0]

                    gestionnaire_bdd.inserer_pays({
                    'cca3': code3,
                    'cca2': info['code2'],
                    'name': {'common': info['nom']},
                    'capital': [capital],
                    'region': region,
                    'population':population,
                    'area': area,
                    'flags': {'png': f"https://flagcdn.com/w320/{info['code2'].lower()}.png"}})

                else:
                    print(f"Erreur lors de la récupération des données pour le pays {code3}")
        gestionnaire_bdd.fermer()

        gestionnaire_bdd = GestionnaireBDD()
        for code_indic, nom in {
            "NY.GDP.MKTP.CD": "PIB courant (US$)",
            "NY.GDP.PCAP.CD": "PIB par habitant (US$)",
            "SI.POV.NAHC": "Taux de pauvreté (% population sous seuil national)",
            "SP.DYN.LE00.IN": "Espérance de vie à la naissance (années)",
            "IT.NET.USER.ZS": "Numérique: Utilisateurs d’Internet (% de la population)",
            "SE.XPD.TOTL.GD.ZS": "Dépenses d’éducation (% du PIB)",
            "SM.POP.NETM" : "Migration nette (nombre de migrants)",

        }.items():
            gestionnaire_bdd.inserer_indicateur(code_indic, nom)
        gestionnaire_bdd.fermer()

        gestionnaire_bdd = GestionnaireBDD()
        for code3 in pays_data.keys():
            for code_indic in [
                "NY.GDP.MKTP.CD",
                "NY.GDP.PCAP.CD",
                "SI.POV.NAHC",
                "SP.DYN.LE00.IN",
                "IT.NET.USER.ZS",
                "SE.XPD.TOTL.GD.ZS",
                "SM.POP.NETM"
            ]:
                url = f"https://api.worldbank.org/v2/country/{code3}/indicator/{code_indic}?date=2010:2024&format=json"
                response = requests.get(url)
                if response.status_code == 200:
                    data = response.json()
                    if len(data) > 1:
                        for entry in data[1]:
                            annee = entry.get('date')
                            valeur = entry.get('value')
                            if valeur is not None:
                                gestionnaire_bdd.inserer_valeur_indicateur(code3, code_indic, int(annee), float(valeur))
                else:
                    print(f"Erreur lors de la récupération des données pour l'indicateur {code_indic} du pays {code3}")
        gestionnaire_bdd.fermer()
    except Exception as e:
        print(f"Erreur lors de l'insertion des données : {e}")


    
