import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(BASE_DIR, "data", "worlddev.db")
HTML_PATH = os.path.join(BASE_DIR, "index.html")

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

if __name__ == "__main__":
    maj_html()
