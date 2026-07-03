# ShopEase MongoDB

## Description

Ce projet a été réalisé dans le cadre du module NoSQL.

L'objectif est de développer une application d'analyse de données e-commerce en utilisant MongoDB comme base de données NoSQL, Flask pour créer une API REST et Streamlit pour réaliser un tableau de bord interactif.

Les données proviennent du dataset **Olist Brazilian E-commerce** disponible sur Kaggle.

L'application permet d'analyser les produits, les commandes, les catégories, les vendeurs et les clients à travers différentes requêtes MongoDB et des visualisations interactives.

---

# Objectifs

Les principaux objectifs du projet sont :

- Utiliser une base de données NoSQL (MongoDB).
- Importer un dataset réel provenant de Kaggle.
- Concevoir une base de données orientée documents.
- Réaliser des requêtes MongoDB répondant à des besoins métiers.
- Développer une API REST avec Flask.
- Concevoir un tableau de bord interactif avec Streamlit.

---

# Technologies utilisées

- Python
- MongoDB
- MongoDB Compass
- Flask
- Streamlit
- PyMongo
- Pandas
- Plotly
- Requests

---

# Structure du projet

```
shopease-mongodb
│
├── api
│   ├── app.py
│   ├── import_kaggle.py
│   └── dataset
│
├── frontend
│   └── streamlit_app.py
│
├── .gitignore
└── README.md
```

---

# Dataset

Dataset utilisé :

**Olist Brazilian E-commerce Dataset**

Source :

https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Collections importées :

- customers
- products
- orders
- order_items
- reviews
- categories

---

# Base de données

Nom de la base MongoDB :

```
shopease_kaggle
```

Collections utilisées :

- customers
- products
- orders
- order_items
- reviews
- categories

---

# Besoins utilisateurs

L'application répond aux besoins suivants :

1. Afficher les produits disponibles.
2. Identifier les produits appartenant à une catégorie.
3. Connaître le nombre de produits par catégorie.
4. Suivre les commandes selon leur statut.
5. Identifier les produits les plus vendus.
6. Identifier les vendeurs générant le plus de chiffre d'affaires.
7. Analyser les notes attribuées aux produits.
8. Identifier les avis positifs.
9. Connaître le nombre total de commandes.
10. Connaître le nombre total de produits.
11. Calculer le chiffre d'affaires global.
12. Identifier les clients les plus fidèles.
13. Suivre l'évolution mensuelle des ventes.
14. Analyser les délais de livraison.
15. Visualiser les résultats à travers un tableau de bord interactif.

---

# Requêtes MongoDB réalisées

Le projet comprend les requêtes suivantes :

- Afficher les produits
- Produits par catégorie
- Nombre de produits par catégorie
- Nombre de commandes par statut
- Top 10 des produits les plus vendus
- Top vendeurs par chiffre d'affaires
- Répartition des notes des produits
- Avis positifs
- Nombre total de commandes
- Nombre total de produits
- Chiffre d'affaires total
- Top clients fidèles
- Ventes mensuelles
- Commandes livrées
- Analyse des délais de livraison

---

# API REST

L'API Flask permet d'interroger la base MongoDB.

Quelques routes disponibles :

```
GET /dashboard
GET /products
GET /categories
GET /orders/status
GET /top-products
GET /top-sellers
GET /reviews
GET /customers/loyalty
GET /sales/monthly
GET /orders/delivery-delays
```

Lancement :

```bash
cd api
python app.py
```

API disponible à l'adresse :

```
http://127.0.0.1:5000
```

---

# Tableau de bord Streamlit

Le tableau de bord permet de visualiser les données sous forme de graphiques interactifs.

Il comprend notamment :

- Dashboard général
- Produits
- Catégories
- Commandes
- Avis clients
- Top produits vendus
- Top vendeurs
- Clients fidèles
- Ventes mensuelles
- Analyse des délais de livraison

Lancement :

```bash
cd frontend
streamlit run streamlit_app.py
```

---

# Visualisations

Le tableau de bord utilise Plotly afin de produire des visualisations interactives :

- Diagrammes en barres
- Diagrammes circulaires
- Courbes temporelles
- Histogrammes
- Treemap
- Nuages de points (Scatter Plot)
- Indicateurs (KPI)

---

# Installation

Cloner le dépôt :

```bash
git clone https://github.com/rossaina12/shopease-mongodb.git
```

Installer les dépendances :

```bash
pip install -r requirements.txt
```

Importer les données :

```bash
python api/import_kaggle.py
```

Lancer l'API :

```bash
python api/app.py
```

Lancer Streamlit :

```bash
streamlit run frontend/streamlit_app.py
```

---

# Résultat

Ce projet fournit :

- Une base MongoDB alimentée avec un dataset réel.
- Une API REST développée avec Flask.
- Un tableau de bord interactif réalisé avec Streamlit.
- Quinze requêtes MongoDB répondant à des besoins métiers.
- Des visualisations interactives facilitant l'analyse des données.

---

# Auteur

Hamza Laztouti

Bachelor 3 Data & IA

Ynov Campus Paris

---

# Licence

Projet académique réalisé dans le cadre du module NoSQL.
