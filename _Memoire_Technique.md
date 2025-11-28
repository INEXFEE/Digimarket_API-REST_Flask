# MÉMOIRE TECHNIQUE

## Conception et Réalisation d'une API REST pour une Plateforme E-commerce

### Projet DigiMarket

---

**Formation Blent.ai**  
Développement d'une API REST E-commerce avec Flask  
Novembre 2025

---

## Table des matières

1. [Introduction](#introduction)
2. [Analyse et Choix Technologiques](#1-analyse-et-choix-technologiques)
3. [Architecture de l'Application](#2-architecture-de-lapplication)
4. [Implémentation des Fonctionnalités Clés](#3-implémentation-des-fonctionnalités-clés)
5. [Démarche Qualité et Validation](#4-démarche-qualité-et-validation)
6. [Conclusion](#conclusion)
7. [Bibliographie](#bibliographie)
8. [Annexes](#annexes)

---

## Introduction

### Contexte du projet

L'entreprise DigiMarket, spécialisée dans la vente de matériel informatique, a initié un projet de diversification de ses activités par la création d'une boutique en ligne. La première étape de cette transition numérique consiste à développer un système backend robuste et évolutif, capable de gérer l'ensemble des opérations d'une plateforme e-commerce.

### Objectif de la mission

L'objectif fondamental de ce projet était de concevoir et de réaliser une API REST (Application Programming Interface) fonctionnelle. En s'appuyant sur le framework Flask, cette API doit assurer la gestion des ressources essentielles de la future plateforme e-commerce : les utilisateurs, les produits et les commandes, tout en intégrant un système d'authentification sécurisé basé sur les JSON Web Tokens (JWT).

### Structure du mémoire

Ce rapport technique présente la démarche méthodologique adoptée. Il détaille dans un premier temps les choix technologiques structurants, puis décrit l'architecture logicielle mise en place. Il aborde ensuite l'implémentation des fonctionnalités clés avant de conclure sur la stratégie de validation et de qualité appliquée au projet.

---

## 1. Analyse et Choix Technologiques

### 1.1 Le Framework Web : Flask

Le cahier des charges imposait l'utilisation du langage Python et du framework Flask pour le développement de l'API. Flask se définit comme un « micro-framework », ce qui signifie que son noyau est volontairement simple et extensible. Cette philosophie était particulièrement adaptée au contexte pédagogique de ce projet.

La documentation officielle de Flask précise :

> « 'Micro' ne signifie pas que votre application web entière doit tenir dans un seul fichier Python [...]. Le préfixe 'micro' signifie que Flask vise à garder son noyau simple mais extensible. »

Cette approche a offert la flexibilité nécessaire pour construire l'application de manière progressive, en ajoutant des composants spécifiques uniquement lorsque le besoin se présentait. La légèreté de Flask, sa nature non-opinionée et son riche écosystème d'extensions en ont fait un choix judicieux pour un projet qui exigeait à la fois une mise en œuvre rapide et une compréhension claire de chaque composant.

### 1.2 La Gestion des Données : SQLAlchemy et SQLite

Le cahier des charges spécifiait l'utilisation d'une base de données SQLite et de l'ORM SQLAlchemy. L'approche retenue a été celle du « Mapping Objet-Relationnel » (ORM), dont SQLAlchemy est l'implémentation la plus mature dans l'écosystème Python.

Le principe d'un ORM est d'agir comme une couche de traduction entre le monde orienté objet du code Python et le monde relationnel de la base de données. Au lieu d'écrire des requêtes SQL manuelles, nous avons défini la structure des données sous forme de classes Python (les « Modèles »). Cette approche présente deux avantages majeurs :

1. **Productivité et Maintenabilité** : Le code est plus lisible et plus proche de la logique métier. La manipulation des données se fait via des objets Python.

2. **Sécurité** : En utilisant l'ORM, les interactions avec la base de données sont « paramétrées » par défaut, constituant une protection native contre les injections SQL.

Le choix de SQLite comme moteur de base de données s'est avéré pertinent pour la phase de développement. Étant une base de données sans serveur et basée sur un simple fichier (`digimarket.db`), elle ne nécessite aucune configuration complexe.

### 1.3 La Sécurité : Authentification JWT

Le cahier des charges imposait l'utilisation de JWT (JSON Web Tokens) pour l'authentification. Le JWT est un standard ouvert (RFC 7519) permettant de transmettre des informations de manière sécurisée entre parties. Son choix repose sur plusieurs avantages fondamentaux pour une API REST :

- **Nature « Sans État » (Stateless)** : Le serveur n'a pas besoin de stocker l'état de la session. Chaque requête authentifiée contient le JWT, qui est auto-suffisant.

- **Sécurité par Signature** : Le token est signé numériquement, garantissant son intégrité.

- **Contrôle d'Accès par Rôle** : Le rôle de l'utilisateur (client ou admin) est intégré au token, permettant de vérifier les autorisations.

L'implémentation s'appuie sur deux composants : **Flask-JWT-Extended** pour la gestion des tokens, et **Werkzeug** (intégré à Flask) pour le hachage sécurisé des mots de passe via les fonctions `generate_password_hash` et `check_password_hash`.

---

## 2. Architecture de l'Application

### 2.1 Structure du Projet

Une attention particulière a été portée à la structure des fichiers. La décision a été prise d'adopter une architecture modulaire, suivant le principe de *séparation des préoccupations* (Separation of Concerns).

| Fichier/Dossier | Rôle |
|-----------------|------|
| `app.py` | Application Factory - Point d'entrée |
| `config.py` | Configuration centralisée (DB, JWT) |
| `models.py` | Modèles SQLAlchemy (4 entités) |
| `routes/` | Blueprints Flask (auth, produits, commandes) |
| `tests/` | Suite de tests pytest (48 tests) |
| `digimarket.db` | Base de données SQLite |

L'application est instanciée via une fonction `create_app()` (patron de conception *Application Factory*). Cette méthode offre la flexibilité de créer différentes instances avec des configurations distinctes, notamment pour séparer l'environnement de développement de celui de test.

### 2.2 Organisation avec les Blueprints

Pour mettre en œuvre l'architecture modulaire, le projet s'appuie sur les **Blueprints** de Flask. Un Blueprint est un objet qui permet d'enregistrer des opérations destinées à être exécutées sur une application, sans nécessiter une instance de l'application au préalable.

Chaque module fonctionnel a été implémenté sous forme d'un Blueprint distinct :

- **auth_bp** : Gestion de l'authentification (inscription, connexion)
- **produits_bp** : CRUD du catalogue produits
- **commandes_bp** : Gestion des commandes et du stock

Cette organisation apporte deux bénéfices majeurs : le **découplage** (les fonctionnalités sont développées de manière isolée) et une **organisation claire** (les routes sont regroupées par domaine fonctionnel).

### 2.3 Modélisation de la Base de Données

Le modèle de données, conforme au fichier `Structure_des_donnees.pdf` du cahier des charges, s'articule autour de quatre entités :

| Entité | Description |
|--------|-------------|
| **Utilisateur** | Comptes clients et administrateurs (email, mot_de_passe haché, nom, rôle) |
| **Produit** | Catalogue avec nom, description, catégorie, prix, quantité en stock |
| **Commande** | Informations générales : utilisateur, date, adresse, statut |
| **LigneCommande** | Détail : produit, quantité commandée, prix unitaire au moment de l'achat |

Les relations entre entités ont été définies via les mécanismes `db.relationship` et `db.ForeignKey` de SQLAlchemy, créant des associations bidirectionnelles claires.

---

## 3. Implémentation des Fonctionnalités Clés

### 3.1 Gestion des Utilisateurs et Authentification

La gestion des utilisateurs constitue la fondation de la sécurité de l'API. L'implémentation s'articule autour de deux routes :

**L'inscription (POST /api/auth/register) :**
- Réception de l'email, mot de passe et nom
- Vérification de l'unicité de l'email
- Hachage du mot de passe via Werkzeug (jamais stocké en clair)
- Attribution du rôle « client » par défaut

**La connexion (POST /api/auth/login) :**
- Recherche de l'utilisateur par email
- Comparaison du mot de passe avec le hash stocké
- Génération d'un JWT contenant l'ID utilisateur et son rôle

Un décorateur personnalisé `@admin_required` a été mis en place pour inspecter le contenu du token et restreindre l'accès aux routes administrateur.

### 3.2 Gestion du Catalogue Produits

Le catalogue répond à deux besoins : la consultation publique et la gestion administrative.

**Accès public :**
- `GET /api/produits` : Liste complète du catalogue
- `GET /api/produits/{id}` : Fiche détaillée d'un produit

**Gestion administrateur (protégée par @admin_required) :**
- `POST /api/produits` : Création avec validation des champs obligatoires
- `PUT /api/produits/{id}` : Modification complète
- `DELETE /api/produits/{id}` : Suppression

Des validations métier ont été implémentées : prix et stock ne peuvent être négatifs, les champs obligatoires sont vérifiés.

### 3.3 Gestion des Commandes et des Stocks

La gestion des commandes est le processus métier le plus critique. Elle intègre une logique de contrôle des stocks pour garantir la fiabilité des transactions.

**Création d'une commande (POST /api/commandes) :**
1. Vérification de la disponibilité de chaque produit
2. Contrôle que la quantité demandée ne dépasse pas le stock
3. **Décrémentation automatique du stock** lors de la validation
4. Création de la commande avec statut « en_attente »

**Consultation :**
- **Client** : Voit uniquement ses propres commandes
- **Admin** : Voit toutes les commandes de la plateforme

**Gestion des statuts (PATCH /api/commandes/{id} - Admin) :**
L'administrateur peut faire évoluer le statut : *en_attente → validée → expédiée* ou *annulée*.

---

## 4. Démarche Qualité et Validation

### 4.1 Stratégie de Tests

Pour garantir la fiabilité et la non-régression de l'API, une stratégie de tests automatisés a été mise en place avec **pytest**. La suite de tests comprend **48 tests** couvrant l'ensemble des fonctionnalités.

| Module | Fichier | Tests |
|--------|---------|-------|
| Authentification (register, login) | `test_auth.py` | 9 |
| Catalogue produits (CRUD) | `test_produits.py` | 15 |
| Commandes et stocks | `test_commandes.py` | 24 |
| **TOTAL** | | **48** |

Les tests couvrent :
- Les cas nominaux (succès)
- Les erreurs de validation (400)
- Les erreurs d'authentification (401)
- Les erreurs de permission (403)
- Les ressources inexistantes (404)
- Les conflits métier comme le stock insuffisant (409)

Une base de données SQLite *en mémoire* (`sqlite:///:memory:`) est utilisée pour les tests, garantissant isolation et rapidité d'exécution.

### 4.2 Documentation Technique

Le fichier `README.md` a été conçu comme un véritable mode opératoire. Il centralise :

- **Instructions d'installation** : Procédure séquentielle pour cloner, créer l'environnement virtuel et installer les dépendances
- **Documentation des endpoints** : Chaque route est listée avec sa méthode HTTP, ses exigences d'authentification et des exemples de requêtes
- **Modèle de données** : Description des 4 entités et de leurs attributs
- **Données de test** : Comptes de démonstration (admin et client) avec identifiants

---

## Conclusion

### Bilan du projet

La mission de développer une API REST pour l'entreprise DigiMarket a été menée à son terme avec succès. L'analyse du projet final confirme que l'ensemble des exigences fonctionnelles et techniques définies dans le cahier des charges a été respecté :

- 12 endpoints API REST fonctionnels
- Authentification JWT avec gestion des rôles (client/admin)
- Gestion automatique des stocks lors des commandes
- 48 tests automatisés validant l'ensemble des fonctionnalités
- Documentation technique complète

### Apprentissages

Ce projet a permis de consolider la compréhension de concepts fondamentaux : l'architecture REST, le mapping objet-relationnel (ORM), les mécanismes d'authentification par token, et l'importance d'une structure de projet modulaire. La mise en place d'une suite de tests automatisés a souligné l'importance de la rigueur pour assurer la qualité d'un produit logiciel.

### Auto-critique et limites

Dans une démarche d'ingénieur, il est essentiel de porter un regard critique sur le travail accompli. Bien que le projet réponde au cahier des charges, il a été volontairement maintenu à un niveau de complexité adapté à ses objectifs pédagogiques. Pour évoluer vers une API de « niveau production », plusieurs axes d'amélioration devraient être considérés :

- **Validation des données d'entrée** : Intégration d'une bibliothèque comme Marshmallow ou Pydantic pour garantir format et type des données
- **Limitation de débit (rate limiting)** : Protection contre les requêtes abusives et attaques par déni de service
- **Politique CORS** : Autorisation sécurisée des communications avec une application cliente
- **Gestion avancée des JWT** : Tokens de rafraîchissement, stratégie de révocation, rotation des clés
- **Journalisation (logging)** : Traçabilité des événements et bases pour le monitoring

Le périmètre actuel a été défini pour se concentrer sur la maîtrise des fonctionnalités de base de Flask et de son écosystème, en posant des fondations saines avant d'aborder ces problématiques avancées.

---

## Bibliographie

- Internet Engineering Task Force (IETF). (2015). *RFC 7519 - JSON Web Token (JWT)*. https://datatracker.ietf.org/doc/html/rfc7519

- SQLAlchemy. (2024). *SQLAlchemy - The Database Toolkit for Python*. https://www.sqlalchemy.org/

- The Pallets Projects. (2024). *Flask Documentation (3.0.x)*. https://flask.palletsprojects.com/

- The Pallets Projects. (2024). *Flask-JWT-Extended Documentation*. https://flask-jwt-extended.readthedocs.io/

- The Pallets Projects. (2024). *Werkzeug Documentation*. https://werkzeug.palletsprojects.com/

---

## Annexes

### Annexe A : Fichier de configuration (config.py)

```python
"""Configuration de l'application Flask."""
import os
from datetime import timedelta
from pathlib import Path


class Config:
    """Configuration de base."""
    
    BASE_DIR = Path(__file__).parent
    
    # Base de données SQLite
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{BASE_DIR / 'digimarket.db'}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Clé secrète pour JWT
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "jwt-secret-key-change-in-production")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
```

### Annexe B : Extrait de test (test_commandes.py)

```python
def test_create_commande_success(client, client_token, app):
    """Création réussie avec décrémentation du stock."""
    # Récupérer le stock initial
    with app.app_context():
        produit = db.session.get(Produit, 1)
        stock_initial = produit.quantite_stock
    
    # Créer une commande
    response = client.post("/api/commandes",
        json={
            "adresse_livraison": "123 Rue Test, 75001 Paris",
            "lignes": [{"produit_id": 1, "quantite": 3}]
        },
        headers={"Authorization": f"Bearer {client_token}"})
    
    assert response.status_code == 201
    
    # Vérifier la décrémentation du stock
    with app.app_context():
        produit = db.session.get(Produit, 1)
        assert produit.quantite_stock == stock_initial - 3
```

### Annexe C : Liste des endpoints API

| Méthode | Endpoint                    | Accès         |
|---------|-----------------------------|---------------|
| POST    | `/api/auth/register`        | Public        |
| POST    | `/api/auth/login`           | Public        |
| GET     | `/api/produits`             | Public        |
| GET     | `/api/produits/{id}`        | Public        |
| POST    | `/api/produits`             | Admin         |
| PUT     | `/api/produits/{id}`        | Admin         |
| DELETE  | `/api/produits/{id}`        | Admin         |
| GET     | `/api/commandes`            | Authentifié   |
| GET     | `/api/commandes/{id}`       | Authentifié   |
| POST    | `/api/commandes`            | Authentifié   |
| PATCH   | `/api/commandes/{id}`       | Admin         |
| GET     | `/api/commandes/{id}/lignes`| Authentifié   |
