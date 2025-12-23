# Fichier de configuration pour la collecte de données économiques et sociales


# si ça n'existe pas créer un environnement virtuel avec "python -m venv envCollecte"
# L'activer avec \envCollecte\Scripts\activate
# Une fois activé, installer les modules avec avec pip install nom_module
# Lister les modules instalés avec pip list


PAYS_ETUDIES = {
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


INDICATEURS = {
    "NY.GDP.MKTP.CD": "PIB courant (US$)",
    "NY.GDP.PCAP.CD": "PIB par habitant (US$)",
    "SI.POV.NAHC": "Taux de pauvreté (% population sous seuil national)",
    "SP.DYN.LE00.IN": "Espérance de vie (années)",
    "IT.NET.USER.ZS": "Utilisateurs Internet (% population)",
    "SE.XPD.TOTL.GD.ZS": "Dépenses éducation (% du PIB)",
    "SM.POP.NETM": "Migration nette (nombre de migrants)",
    # vous pouvez ajouter par exemple :
    "SP.POP.TOTL": "Population totale",
    "EN.ATM.CO2E.PC": "Émissions de CO2 par personne",
    # etc.
}