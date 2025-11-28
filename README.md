# DigiMarket API

API REST E-commerce pour la gestion d'une boutique en ligne de matériel informatique.

## Technologies

- **Langage** : Python 3.10+
- **Framework** : Flask
- **Base de données** : SQLite avec SQLAlchemy (ORM)
- **Authentification** : JWT (JSON Web Tokens)

---

## Installation

### 1. Cloner le projet

```bash
cd digimarket
```

### 2. Créer un environnement virtuel (recommandé)

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Initialiser la base de données (optionnel)

Pour charger des données de test :
```bash
python init_db.py
```

### 5. Lancer l'application

```bash
python app.py
```

L'API sera accessible sur `http://localhost:5000`.

---

## 🚀 Guide de démarrage rapide

### Principe de fonctionnement

1. **S'inscrire** ou utiliser un compte existant
2. **Se connecter** pour obtenir un **token JWT**
3. **Utiliser le token** dans le header `Authorization` pour les requêtes protégées

### Comptes de test (si `init_db.py` exécuté)

| Rôle | Email | Mot de passe |
|------|-------|--------------|
| Admin | `admin@digimarket.com` | `admin123` |
| Client | `client@digimarket.com` | `client123` |

---

## 📘 Guide d'utilisation complet

### Étape 1 : Inscription d'un utilisateur

#### Inscription d'un CLIENT

**Requête :**
```
POST http://localhost:5000/api/auth/register
Content-Type: application/json
```

**Body :**
```json
{
    "email": "mon.email@example.com",
    "mot_de_passe": "monmotdepasse123",
    "nom": "Jean Dupont"
}
```

**Réponse (201) :**
```json
{
    "message": "Utilisateur créé avec succès",
    "utilisateur": {
        "id": 1,
        "email": "mon.email@example.com",
        "nom": "Jean Dupont",
        "role": "client",
        "date_creation": "2024-01-15T10:30:00"
    }
}
```

#### Inscription d'un ADMIN

**Body :**
```json
{
    "email": "admin@example.com",
    "mot_de_passe": "admin123",
    "nom": "Administrateur",
    "role": "admin"
}
```

> ⚠️ **Note** : Sans le champ `role`, l'utilisateur sera créé en tant que `client` par défaut.

---

### Étape 2 : Connexion (obtenir le token)

**Requête :**
```
POST http://localhost:5000/api/auth/login
Content-Type: application/json
```

**Body :**
```json
{
    "email": "admin@digimarket.com",
    "mot_de_passe": "admin123"
}
```

**Réponse (200) :**
```json
{
    "message": "Connexion réussie",
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "utilisateur": {
        "id": 1,
        "email": "admin@digimarket.com",
        "nom": "Administrateur DigiMarket",
        "role": "admin"
    }
}
```

> ⚠️ **IMPORTANT** : Copiez la valeur de `access_token`. Vous en aurez besoin pour toutes les requêtes protégées !

---

### Étape 3 : Utiliser le token

Pour toutes les requêtes nécessitant une authentification, ajoutez le header :

```
Authorization: Bearer <votre_token>
```

**Exemple dans Postman :**
1. Onglet **Headers**
2. Key : `Authorization`
3. Value : `Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`

**Exemple avec curl :**
```bash
curl -X GET http://localhost:5000/api/commandes \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

---

## 📦 Endpoints Produits

### Consulter les produits (Public - pas de token requis)

#### Liste de tous les produits
```
GET http://localhost:5000/api/produits
```

#### Recherche de produits

L'API permet de rechercher et filtrer les produits via des paramètres de requête.

| Paramètre | Type | Description |
|-----------|------|-------------|
| `search` | string | Recherche dans le nom ET la description |
| `categorie` | string | Filtre par catégorie |
| `prix_min` | float | Prix minimum |
| `prix_max` | float | Prix maximum |
| `disponible` | boolean | `true` = en stock, `false` = rupture |

**Exemples :**

```bash
# Recherche par mot-clé
GET /api/produits?search=clavier

# Filtre par catégorie
GET /api/produits?categorie=Périphériques

# Recherche combinée
GET /api/produits?search=gaming&categorie=PC Portables

# Filtre par fourchette de prix
GET /api/produits?prix_min=50&prix_max=200

# Produits disponibles uniquement
GET /api/produits?disponible=true

# Combinaison de filtres
GET /api/produits?search=RGB&categorie=Périphériques&prix_max=150&disponible=true
```

**Réponse (200) :**
```json
[
    {
        "id": 2,
        "nom": "Clavier Mécanique RGB",
        "description": "Clavier mécanique avec switches Cherry MX Red, rétroéclairage RGB",
        "categorie": "Périphériques",
        "prix": 129.99,
        "quantite_stock": 50,
        "date_creation": "2024-01-15T10:30:00"
    }
]
```

#### Détail d'un produit
```
GET http://localhost:5000/api/produits/{id}
```

---

### Créer un produit (Admin uniquement)

**Requête :**
```
POST http://localhost:5000/api/produits
Content-Type: application/json
Authorization: Bearer <token_admin>
```

**Body :**
```json
{
    "nom": "Clavier Mécanique RGB",
    "description": "Clavier gaming avec switches Cherry MX",
    "categorie": "Périphériques",
    "prix": 129.99,
    "quantite_stock": 50
}
```

**Réponse (201) :**
```json
{
    "message": "Produit créé avec succès",
    "produit": {
        "id": 1,
        "nom": "Clavier Mécanique RGB",
        "description": "Clavier gaming avec switches Cherry MX",
        "categorie": "Périphériques",
        "prix": 129.99,
        "quantite_stock": 50,
        "date_creation": "2024-01-15T10:30:00"
    }
}
```

**Réponse avec avertissements (201) :**
```json
{
    "message": "Produit créé avec succès",
    "produit": { ... },
    "avertissements": [
        "Produit créé sans description",
        "Produit créé avec un prix à 0 (gratuit)"
    ]
}
```

---

### Modifier un produit (Admin uniquement)

**Requête :**
```
PUT http://localhost:5000/api/produits/{id}
Content-Type: application/json
Authorization: Bearer <token_admin>
```

**Body :** (tous les champs obligatoires)
```json
{
    "nom": "Clavier Mécanique RGB Pro",
    "description": "Clavier gaming amélioré",
    "categorie": "Périphériques",
    "prix": 149.99,
    "quantite_stock": 45
}
```

---

### Supprimer un produit (Admin uniquement)

```
DELETE http://localhost:5000/api/produits/{id}
Authorization: Bearer <token_admin>
```

---

## 🛒 Endpoints Commandes

### Créer une commande (Client authentifié)

**Requête :**
```
POST http://localhost:5000/api/commandes
Content-Type: application/json
Authorization: Bearer <token_client_ou_admin>
```

**Body :**
```json
{
    "adresse_livraison": "123 Rue de Paris, 75001 Paris",
    "lignes": [
        {"produit_id": 1, "quantite": 2},
        {"produit_id": 3, "quantite": 1}
    ]
}
```

**Réponse (201) :**
```json
{
    "message": "Commande créée avec succès",
    "commande": {
        "id": 1,
        "utilisateur_id": 2,
        "date_commande": "2024-01-15T10:30:00",
        "adresse_livraison": "123 Rue de Paris, 75001 Paris",
        "statut": "en_attente"
    }
}
```

> ⚠️ Le stock est automatiquement décrémenté lors de la création de la commande.

---

### Consulter ses commandes (Client authentifié)

```
GET http://localhost:5000/api/commandes
Authorization: Bearer <token>
```

- **Client** : voit uniquement SES commandes
- **Admin** : voit TOUTES les commandes

---

### Détail d'une commande

```
GET http://localhost:5000/api/commandes/{id}
Authorization: Bearer <token>
```

---

### Lignes d'une commande

```
GET http://localhost:5000/api/commandes/{id}/lignes
Authorization: Bearer <token>
```

**Réponse (200) :**
```json
[
    {
        "id": 1,
        "commande_id": 1,
        "produit_id": 1,
        "quantite": 2,
        "prix_unitaire": 129.99
    },
    {
        "id": 2,
        "commande_id": 1,
        "produit_id": 3,
        "quantite": 1,
        "prix_unitaire": 79.99
    }
]
```

---

### Modifier le statut d'une commande (Admin uniquement)

**Requête :**
```
PATCH http://localhost:5000/api/commandes/{id}
Content-Type: application/json
Authorization: Bearer <token_admin>
```

**Body :**
```json
{
    "statut": "validée"
}
```

**Statuts valides :**
- `en_attente` (par défaut)
- `validée`
- `expédiée`
- `annulée`

---

## 🔐 Récapitulatif des permissions

| Endpoint | Méthode | Public | Client | Admin |
|----------|---------|--------|--------|-------|
| `/api/auth/register` | POST | ✅ | ✅ | ✅ |
| `/api/auth/login` | POST | ✅ | ✅ | ✅ |
| `/api/produits` | GET | ✅ | ✅ | ✅ |
| `/api/produits?search=...` | GET | ✅ | ✅ | ✅ |
| `/api/produits/{id}` | GET | ✅ | ✅ | ✅ |
| `/api/produits` | POST | ❌ | ❌ | ✅ |
| `/api/produits/{id}` | PUT | ❌ | ❌ | ✅ |
| `/api/produits/{id}` | DELETE | ❌ | ❌ | ✅ |
| `/api/commandes` | GET | ❌ | ✅ (ses commandes) | ✅ (toutes) |
| `/api/commandes/{id}` | GET | ❌ | ✅ (ses commandes) | ✅ (toutes) |
| `/api/commandes` | POST | ❌ | ✅ | ✅ |
| `/api/commandes/{id}` | PATCH | ❌ | ❌ | ✅ |
| `/api/commandes/{id}/lignes` | GET | ❌ | ✅ (ses commandes) | ✅ (toutes) |

---

## ⚠️ Codes d'erreur courants

| Code | Signification | Cause probable |
|------|---------------|----------------|
| 400 | Bad Request | Données manquantes ou invalides dans le body |
| 401 | Unauthorized | Token manquant ou invalide |
| 403 | Forbidden | Permissions insuffisantes (ex: client → action admin) |
| 404 | Not Found | Ressource inexistante |
| 409 | Conflict | Email déjà utilisé ou stock insuffisant |
| 422 | Unprocessable Entity | Token mal formé |

---

## 🧪 Exemple de workflow complet

### 1. Connexion admin
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@digimarket.com", "mot_de_passe": "admin123"}'
```
→ Récupérer le token : `TOKEN_ADMIN="eyJ..."`

### 2. Créer un produit
```bash
curl -X POST http://localhost:5000/api/produits \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN_ADMIN" \
  -d '{
    "nom": "Souris Gaming",
    "categorie": "Périphériques",
    "prix": 59.99,
    "quantite_stock": 100
  }'
```

### 3. Rechercher des produits
```bash
curl -X GET "http://localhost:5000/api/produits?search=gaming&disponible=true"
```

### 4. Connexion client
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "client@digimarket.com", "mot_de_passe": "client123"}'
```
→ Récupérer le token : `TOKEN_CLIENT="eyJ..."`

### 5. Passer une commande
```bash
curl -X POST http://localhost:5000/api/commandes \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN_CLIENT" \
  -d '{
    "adresse_livraison": "15 Rue de la Paix, 75002 Paris",
    "lignes": [{"produit_id": 1, "quantite": 2}]
  }'
```

### 6. Admin valide la commande
```bash
curl -X PATCH http://localhost:5000/api/commandes/1 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN_ADMIN" \
  -d '{"statut": "validée"}'
```

---

## 📁 Structure du projet

```
digimarket/
├── app.py              # Application Flask (factory pattern)
├── config.py           # Configuration (DB, JWT)
├── models.py           # Modèles SQLAlchemy
├── init_db.py          # Script d'initialisation BDD
├── requirements.txt    # Dépendances Python
├── digimarket.db       # Base de données SQLite
├── routes/
│   ├── __init__.py
│   ├── auth.py         # Authentification (register, login)
│   ├── produits.py     # CRUD produits + recherche
│   └── commandes.py    # Gestion des commandes
└── tests/
    ├── __init__.py
    ├── test_auth.py
    ├── test_produits.py
    └── test_commandes.py
```

---

## 🧪 Tests automatisés

Exécuter tous les tests :
```bash
python -m pytest tests/ -v
```

Exécuter un fichier de tests spécifique :
```bash
python -m pytest tests/test_auth.py -v
python -m pytest tests/test_produits.py -v
python -m pytest tests/test_commandes.py -v
```

---

## 📊 Modèles de données

### Utilisateur
| Champ | Type | Description |
|-------|------|-------------|
| id | Integer | Clé primaire |
| email | String | Email unique |
| mot_de_passe | String | Mot de passe haché |
| nom | String | Nom de l'utilisateur |
| role | String | `client` ou `admin` |
| date_creation | DateTime | Date de création du compte |

### Produit
| Champ | Type | Description |
|-------|------|-------------|
| id | Integer | Clé primaire |
| nom | String | Nom du produit |
| description | Text | Description détaillée |
| categorie | String | Catégorie du produit |
| prix | Float | Prix unitaire |
| quantite_stock | Integer | Quantité en stock |
| date_creation | DateTime | Date d'ajout |

### Commande
| Champ | Type | Description |
|-------|------|-------------|
| id | Integer | Clé primaire |
| utilisateur_id | Integer | Clé étrangère vers Utilisateur |
| date_commande | DateTime | Date de création |
| adresse_livraison | String | Adresse de livraison |
| statut | String | `en_attente`, `validée`, `expédiée`, `annulée` |

### LigneCommande
| Champ | Type | Description |
|-------|------|-------------|
| id | Integer | Clé primaire |
| commande_id | Integer | Clé étrangère vers Commande |
| produit_id | Integer | Clé étrangère vers Produit |
| quantite | Integer | Quantité commandée |
| prix_unitaire | Float | Prix au moment de la commande |

---

## Auteur

Projet réalisé dans le cadre de la formation Blent.ai - Développement d'une API REST E-commerce avec Flask.
