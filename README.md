# World DevTrack — Dashboard Statique

## Présentation du projet

Ce projet a pour objectif de visualiser et comparer des indicateurs de développement des pays européens à partir d’une base de données (worlddev.db).

## Objectifs du projet
- Extraire des données socio-économiques depuis une base SQLite
- Générer plusieurs diagrammes en barres avec matplotlib
- Comparer les pays européens pour l’année 2024
- Calculer la progression du taux d’utilisateurs d’Internet entre 2010 et 2024
- Afficher les résultats dans une page HTML statique


##  Structure du projet: 
```bash
world-devtrack/
││
├── css/
│ └── style.css # Style du site web
│
├── data/
│ └── worlddev.db # Base de données SQLite
│
├── scripts/
│ ├── collecte.py # Définition des pays et indicateurs
│ ├── gestionnaire_bdd.py # Création et remplissage de la base de données
│ ├── requetes.py # Requêtes KPI depuis la BDD
│ └── graphiques.py # Génération des graphiques avec matplotlib
│
├── site/
│ ├── index.html # Dashboard principal
│ └── index_pays.html # Page pays 
│
├── requirements.txt # Dépendances Python
├── README.md # Documentation
├── LICENSE
└── SAE_sujet.pdf

```


## ⚙️ Technologies utilisées

- **Python 3**
- **SQLite3**
- **Matplotlib**
- **HTML5 / CSS3**

---

## Installation
Choisir méthode 1 ou 2

### 1️⃣ Créer un environnement virtuel (optionnel mais recommandé)

```bash
python -m venv env
```

Activer l’environnement :

- Windows :
```bash
env\Scripts\activate
```
- Linux / Mac :
```bash
source env/bin/activate
```

### 2️⃣ Installer les dépendances

```bash
pip install -r requirements.txt
```

### Base de données

Le fichier data/worlddev.db est une base SQLite contenant :

- PAYS
- INDICATEUR
- VALEUR_INDICATEUR

La base est :
- soit déjà fournie
- soit générée via gestionnaire_bdd.py

### Collecte des données

```bash
scripts/collecte.py
```
Ce fichier centralise :
- la liste des pays étudiés
- la liste des indicateurs World Bank


### Création & remplissage de la base de données

```bash
python scripts/gestionnaire_bdd.py
```

Ce script :
- crée les tables SQLite
- récupère les données via les APIs
- insère les valeurs dans data/worlddev.db


### Génération des graphiques
```bash
python scripts/graphiques.py
```
Ce script :
- lit les données depuis la base
- génère des graphiques avec matplotlib
- enregistre les images dans :
```bash
site/graphs/
```
Les graphiques :
- PIB par habitant
- Progression d’Internet
- Taux de pauvreté
- Dépenses d’éducation
- Migration nette

Matplotlib est utilisé pour les graphiques.



### Génération KPI
```bash
python scripts/requetes.py
```


### Génération fiches pays
```bash
python scripts/fiche_pays.py
```

###  Site web
Le site est entièrement statique.

Fichiers principaux :
```bash
site/index.html
css/style.css
```
Pour afficher le site :
- double-cliquer sur index.html
- ou ouvrir avec un navigateur


### Objectif pédagogique
Ce projet répond aux objectifs de la SAE :
- manipulation d’API
- stockage relationnel (SQLite)
- visualisation de données
- séparation données / traitement / affichage
- site web statique clair et lisible

## Auteurs

Projet réalisé par :
- Diop Sidy B.
- Le Cannelier Charles
- Alphonse Raj Jean‑Paul
