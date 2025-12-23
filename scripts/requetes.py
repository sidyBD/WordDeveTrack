import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(BASE_DIR, "data", "worlddev.db")
HTML_PATH = os.path.join(BASE_DIR, "index.html")
OUTPUT_HTML = os.path.join(BASE_DIR, "Site", "generated", "fiche_pays.html")

INDICATEURS = {
    "NY.GDP.MKTP.CD": "kpi-pib",
    "NY.GDP.PCAP.CD": "kpi-pib-hab",
    "SI.POV.NAHC": "kpi-pauvrete",
    "SP.DYN.LE00.IN": "kpi-vie",
    "IT.NET.USER.ZS": "kpi-internet",
    "SE.XPD.TOTL.GD.ZS": "kpi-education",
    "SM.POP.NETM": "kpi-migration"
}

def get_kpi(code_pays="FRA"):
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT i.code_indic, v.valeur
        FROM VALEUR_INDICATEUR v
        JOIN INDICATEUR i ON i.id_indic = v.id_indic
        WHERE v.code3 = ?
        AND v.annee = (
            SELECT MAX(annee)
            FROM VALEUR_INDICATEUR v2
            WHERE v2.code3 = v.code3
            AND v2.id_indic = v.id_indic
        )
    """, (code_pays,))

    data = {code: val for code, val in cursor.fetchall()}
    conn.close()
    return data

def maj_html():
    with open(HTML_PATH, "r", encoding="utf-8") as f:
        html = f.read()

    kpis = get_kpi("FRA")

    for code_indic, html_id in INDICATEURS.items():
        val = kpis.get(code_indic, "—")

        if val != "—":
            val = f"{val:,.2f}".replace(",", " ")

        html = html.replace(
            f'<strong id="{html_id}">—</strong>',
            f'<strong id="{html_id}">{val}</strong>'
        )

    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(html)

    print("✔ KPI injectés dans index.html")




    os.makedirs(os.path.dirname(OUTPUT_HTML), exist_ok=True)

def get_conn():
    return sqlite3.connect(DB)

def fiche_pays(code3="FRA"):
    conn = get_conn()
    cur = conn.cursor()

    # --- Infos générales ---
    cur.execute("""
        SELECT nom, region, capitale, population, superficie, drapeau
        FROM PAYS
        WHERE code3 = ?
    """, (code3,))
    nom, region, capitale, population, superficie, drapeau = cur.fetchone()

    densite = round(population / superficie, 2) if superficie else "—"

    # --- Indicateurs ---
    indicateurs = {
        "NY.GDP.PCAP.CD": ("PIB / habitant", "up"),
        "SP.DYN.LE00.IN": ("Espérance de vie", "up"),
        "IT.NET.USER.ZS": ("Internet (%)", "up"),
        "SE.XPD.TOTL.GD.ZS": ("Dépenses éducation", "up"),
        "SI.POV.NAHC": ("Pauvreté (%)", "down"),
    }

    lignes = []

    for code, (nom_indic, sens) in indicateurs.items():
        cur.execute("""
            SELECT annee, valeur
            FROM VALEUR_INDICATEUR v
            JOIN INDICATEUR i ON v.id_indic=i.id_indic
            WHERE v.code3=? AND i.code_indic=? AND annee IN (2010, 2024)
        """, (code3, code))

        data = dict(cur.fetchall())
        v2010 = data.get(2010)
        v2024 = data.get(2024)

        if v2010 is None or v2024 is None:
            evolution = "—"
            tendance = "neutre"
        else:
            diff = round(v2024 - v2010, 2)
            evolution = diff

            if diff == 0:
                tendance = "neutre"
            elif (diff > 0 and sens == "up") or (diff < 0 and sens == "down"):
                tendance = "positif"
            else:
                tendance = "negatif"

        lignes.append((nom_indic, v2010, v2024, evolution, tendance))

    conn.close()

    # --- Génération HTML ---
    html = f"""
<section class="card">
<h3>Fiche pays – {nom}</h3>

<div style="display:flex; gap:20px; align-items:center;">
    <img src="{drapeau}" alt="drapeau" style="width:120px;">
    <ul>
        <li><strong>Région :</strong> {region}</li>
        <li><strong>Capitale :</strong> {capitale}</li>
        <li><strong>Population :</strong> {population:,}</li>
        <li><strong>Superficie :</strong> {superficie} km²</li>
        <li><strong>Densité :</strong> {densite} hab/km²</li>
    </ul>
</div>
</section>

<section class="card">
<h3>Évolution des indicateurs (2010 → 2024)</h3>
<table class="table">
<tr>
    <th>Indicateur</th>
    <th>2010</th>
    <th>2024</th>
    <th>Évolution</th>
</tr>
"""

    for nom_indic, v2010, v2024, evo, t in lignes:
        cls = "green" if t == "positif" else "red" if t == "negatif" else "grey"
        html += f"""
<tr class="{cls}">
    <td>{nom_indic}</td>
    <td>{v2010 if v2010 is not None else "—"}</td>
    <td>{v2024 if v2024 is not None else "—"}</td>
    <td>{evo}</td>
</tr>
"""

    html += "</table></section>"

    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)

    print("✔ Fiche pays générée")

if __name__ == "__main__":
    maj_html()
    fiche_pays("FRA")
