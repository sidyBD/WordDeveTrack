import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(BASE_DIR, "data", "worlddev.db")
OUTPUT_HTML = os.path.join(BASE_DIR, "index_pays.html")

CODE_PAYS = "ESP"  # ← tu changes ici si besoin

INDICATEURS = {
    "NY.GDP.PCAP.CD": ("PIB / habitant", "up"),
    "SP.DYN.LE00.IN": ("Espérance de vie", "up"),
    "IT.NET.USER.ZS": ("Internet (%)", "up"),
    "SE.XPD.TOTL.GD.ZS": ("Dépenses éducation (%)", "up"),
    "SI.POV.NAHC": ("Pauvreté (%)", "down"),
}

conn = sqlite3.connect(DB)
cur = conn.cursor()

# ---------- INFOS PAYS ----------
cur.execute("""
    SELECT nom, region, capitale, population, superficie, drapeau
    FROM PAYS
    WHERE code3 = ?
""", (CODE_PAYS,))
nom, region, capitale, population, superficie, drapeau = cur.fetchone()
densite = round(population / superficie, 2) if superficie else "—"

# ---------- INDICATEURS ----------
lignes = []

for code, (nom_indic, sens) in INDICATEURS.items():
    cur.execute("""
        SELECT annee, valeur
        FROM VALEUR_INDICATEUR v
        JOIN INDICATEUR i ON v.id_indic = i.id_indic
        WHERE v.code3 = ? AND i.code_indic = ? AND annee IN (2010, 2024)
    """, (CODE_PAYS, code))

    data = dict(cur.fetchall())
    v2010 = data.get(2010)
    v2024 = data.get(2024)

    if v2010 is None or v2024 is None:
        evolution = "—"
        classe = "grey"
    else:
        diff = round(v2024 - v2010, 2)
        evolution = diff
        if diff == 0:
            classe = "grey"
        elif (diff > 0 and sens == "up") or (diff < 0 and sens == "down"):
            classe = "green"
        else:
            classe = "red"

    lignes.append((nom_indic, v2010, v2024, evolution, classe))

conn.close()


html = f"""<!DOCTYPE html><!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard World DevTrack</title>

    <!-- CSS -->
    <link rel="stylesheet" href="css/style.css">
</head>
<body>

    <!-- ============ SIDEBAR ============ -->
    <div class="sidebar">
        <h2>Mon Dashboard</h2>
        <a href="#">Accueil</a>
        <a href="#graphiques">Graphiques</a>
        <a href="#tableau">Tableau</a>
        <a href="index.html">🌍 Dashboard</a>

        <div class="sidebar-footer">
            <strong>World DevTrack</strong>
            <p>Diop Sidy B.</p>
            <p>Le Cannelier Charles</p>
            <p>Alphonse Raj Jean-Paul</p>
        </div>
    </div>

    <!-- ============ MAIN ============ -->
    <div class="main">

        <!-- Header -->
        <div class="header">
            <h1>Dashboard World DevTrack</h1>
        </div>

        <!-- ============ CONTENT ============ -->
        <div class="content">

            <!-- ============ CARD PAYS ============ -->
            <div class="card">
                <h3>Fiche pays – {nom}</h3>

                <img src="{drapeau}" alt="Drapeau de {nom}">

                <p><strong>Région :</strong> {region}</p>
                <p><strong>Capitale :</strong> {capitale}</p>
                <p><strong>Population :</strong> {population:,}</p>
                <p><strong>Superficie :</strong> {superficie} km²</p>
                <p><strong>Densité :</strong> {densite} hab/km²</p>
            </div>

        </div>


        <div class="table-container">
    <h3>Synthèse des indicateurs de développement (2010 vs 2024)</h3>

    <table>
        <thead>
            <tr>
                <th>Indicateur</th>
                <th>Valeur 2010</th>
                <th>Valeur 2024</th>
                <th>Évolution</th>
                <th>Tendance</th>
            </tr>
        </thead>

        <tbody>
            <!-- Exemple amélioration -->
            <tr class="positive">
                <td>Espérance de vie (années)</td>
                <td>62,4</td>
                <td>68,1</td>
                <td>+5,7</td>
                <td>Amélioration</td>
            </tr>

            <!-- Exemple dégradation -->
            <tr class="negative">
                <td>Taux de chômage (%)</td>
                <td>7,2</td>
                <td>10,1</td>
                <td>+2,9</td>
                <td>Dégradation</td>
            </tr>

            <!-- Exemple amélioration -->
            <tr class="positive">
                <td>Taux d’alphabétisation (%)</td>
                <td>71</td>
                <td>83</td>
                <td>+12</td>
                <td>Amélioration</td>
            </tr>

            <!-- Exemple stable -->
            <tr class="neutre">
                <td>Croissance démographique (%)</td>
                <td>2,5</td>
                <td>2,4</td>
                <td>-0,1</td>
                <td>Stable</td>
            </tr>

            <!-- Exemple amélioration en % -->
            <tr class="positive">
                <td>PIB par habitant ($)</td>
                <td>2 100</td>
                <td>3 450</td>
                <td>+64,3 %</td>
                <td>Amélioration</td>
            </tr>
        </tbody>
    </table>
</div>

    </div>

</body>
</html>
"""

with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
    f.write(html)

print("✔ index_pays.html généré")
