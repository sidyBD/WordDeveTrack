import sqlite3
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(BASE_DIR, "data", "worlddev.db")
OUTPUT = os.path.join(BASE_DIR, "site", "data")
os.makedirs(OUTPUT, exist_ok=True)

conn = sqlite3.connect(DB)
cur = conn.cursor()

# Liste des pays disponibles
cur.execute("SELECT code3 FROM PAYS")
pays_list = [r[0] for r in cur.fetchall()]

INDICATEURS = {
    "NY.GDP.PCAP.CD": ("PIB / habitant", "up"),
    "SP.DYN.LE00.IN": ("Espérance de vie", "up"),
    "IT.NET.USER.ZS": ("Internet", "up"),
    "SE.XPD.TOTL.GD.ZS": ("Dépenses éducation", "up"),
    "SI.POV.NAHC": ("Pauvreté", "down"),
}

for CODE_PAYS in pays_list:

    # ---------- INFOS PAYS ----------
    cur.execute("""
        SELECT nom, region, capitale, population, superficie, drapeau
        FROM PAYS WHERE code3 = ?
    """, (CODE_PAYS,))
    row = cur.fetchone()
    if not row:
        continue

    nom, region, capitale, population, superficie, drapeau = row
    densite = round(population / superficie, 2) if superficie else None

    tableau = []

    for code, (nom_indic, sens) in INDICATEURS.items():
        cur.execute("""
            SELECT annee, valeur
            FROM VALEUR_INDICATEUR v
            JOIN INDICATEUR i ON v.id_indic = i.id_indic
            WHERE v.code3 = ? AND i.code_indic = ? AND annee IN (2010, 2024)
        """, (CODE_PAYS, code))

        rows = dict(cur.fetchall())
        v2010 = rows.get(2010)
        v2024 = rows.get(2024)

        if v2010 is not None and v2024 is not None:
            evo = round(v2024 - v2010, 2)
            if evo == 0:
                tendance = "neutre"
            elif (evo > 0 and sens == "up") or (evo < 0 and sens == "down"):
                tendance = "positive"
            else:
                tendance = "negative"
        else:
            evo = None
            tendance = "neutre"

        tableau.append({
            "nom": nom_indic,
            "2010": v2010,
            "2024": v2024,
            "evolution": evo,
            "tendance": tendance
        })

    data = {
        "pays": {
            "code": CODE_PAYS,
            "nom": nom,
            "region": region,
            "capitale": capitale,
            "population": population,
            "superficie": superficie,
            "densite": densite,
            "drapeau": drapeau
        },
        "indicateurs": tableau
    }

    with open(os.path.join(OUTPUT, f"pays_{CODE_PAYS}.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"✔ pays_{CODE_PAYS}.json généré")

conn.close()