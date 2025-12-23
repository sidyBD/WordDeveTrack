import sqlite3
import matplotlib.pyplot as plt
import os

# Chemins sûrs
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(BASE_DIR, "data", "worlddev.db")
OUTPUT_DIR = os.path.join(BASE_DIR, "site", "graphs")

os.makedirs(OUTPUT_DIR, exist_ok=True)

def req(query, params=()):
    c = sqlite3.connect(DB).cursor()
    c.execute(query, params)
    return c.fetchall()

def afficher_valeurs(barres, unite=""):
    for barre in barres:
        hauteur = barre.get_height()
        if hauteur is None:
            continue
        plt.text(
            barre.get_x() + barre.get_width() / 2,
            hauteur,
            f"{hauteur:.1f}{unite}",
            ha="center",
            va="bottom",
            fontsize=8
        )




# PIB / habitant 2024
rows = req("""
    SELECT p.code3, v.valeur
    FROM VALEUR_INDICATEUR v
    JOIN INDICATEUR i ON v.id_indic=i.id_indic
    JOIN PAYS p ON p.code3=v.code3
    WHERE i.code_indic='NY.GDP.PCAP.CD' AND v.annee=2024
""")

plt.bar([r[0] for r in rows], [r[1] for r in rows])
plt.title("PIB par habitant (2024)")
afficher_valeurs(plt.gca().containers[0], " $")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/economie.png")
plt.close()



# Taux de pauvreté 2024
rows = req("""
    SELECT p.code3, v.valeur
    FROM VALEUR_INDICATEUR v
    JOIN INDICATEUR i ON v.id_indic = i.id_indic
    JOIN PAYS p ON p.code3 = v.code3
    WHERE i.code_indic = 'SI.POV.NAHC'
    AND v.annee = 2024
""")

plt.figure(figsize=(8, 4))
plt.bar([r[0] for r in rows], [r[1] for r in rows])
plt.title("Taux de pauvreté (2024)")
plt.ylabel("% de la population")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/pauvrete.png")
plt.close()



# Dépenses d'éducation 2024
rows = req("""
    SELECT p.code3, v.valeur
    FROM VALEUR_INDICATEUR v
    JOIN INDICATEUR i ON v.id_indic = i.id_indic
    JOIN PAYS p ON p.code3 = v.code3
    WHERE i.code_indic = 'SE.XPD.TOTL.GD.ZS'
    AND v.annee = 2024
""")

plt.figure(figsize=(8, 4))
plt.bar([r[0] for r in rows], [r[1] for r in rows])
plt.title("Dépenses d’éducation (% du PIB) – 2024")
plt.ylabel("% du PIB")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/education.png")
plt.close()



# Migration nette 2024
rows = req("""
    SELECT p.code3, v.valeur
    FROM VALEUR_INDICATEUR v
    JOIN INDICATEUR i ON v.id_indic = i.id_indic
    JOIN PAYS p ON p.code3 = v.code3
    WHERE i.code_indic = 'SM.POP.NETM'
    AND v.annee = 2024
""")

plt.figure(figsize=(8, 4))
plt.bar([r[0] for r in rows], [r[1] for r in rows])
plt.title("Migration nette (2024)")
afficher_valeurs(plt.gca().containers[0], " pers")
plt.ylabel("Nombre de migrants")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/migration.png")
plt.close()


# Internet progression
rows = req("""
SELECT p.nom, v.annee, v.valeur
FROM VALEUR_INDICATEUR v
JOIN INDICATEUR i ON v.id_indic=i.id_indic
JOIN PAYS p ON p.code3=v.code3
WHERE i.code_indic='IT.NET.USER.ZS'
AND v.annee IN (2010, 2024)
""")

data = {}
for nom, annee, val in rows:
    data.setdefault(nom, {})[annee] = val

labels, values = [], []
for k, v in data.items():
    if 2010 in v and 2024 in v:
        labels.append(k)
        values.append(v[2024] - v[2010])

plt.bar(labels, values)
plt.title("Progression des utilisateurs d'internet (2010–2024)")
afficher_valeurs(plt.gca().containers[0], " %")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/progression_internet_2010_2024.png")
plt.close()

print("✔ Graphiques générés")
