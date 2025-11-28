"""Routes API du catalogue produits.

Endpoints :
- GET /api/produits : Liste des produits (avec recherche optionnelle)
- GET /api/produits/{id} : Détail d'un produit (public)
- POST /api/produits : Créer un produit (admin uniquement)
- PUT /api/produits/{id} : Modifier un produit (admin uniquement)
- DELETE /api/produits/{id} : Supprimer un produit (admin uniquement)

Règles de validation :
+------------------+-----------+------------------+
| Champ            | Absence   | Vide ("")        |
+------------------+-----------+------------------+
| nom              | ❌ Blocage | ❌ Blocage        |
| categorie        | ❌ Blocage | ✅ Créé + ⚠️     |
| prix             | ❌ Blocage | ✅ Créé + ⚠️ (0) |
| quantite_stock   | ❌ Blocage | ✅ Créé + ⚠️ (0) |
| description      | ✅ Créé + ⚠️| ✅ Créé + ⚠️     |
+------------------+-----------+------------------+
"""
from functools import wraps
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt
from models import db, Produit

produits_bp = Blueprint("produits", __name__, url_prefix="/api/produits")


def admin_required(fn):
    """Décorateur pour restreindre l'accès aux administrateurs."""
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        claims = get_jwt()
        if claims.get("role") != "admin":
            return jsonify({"error": "Accès réservé aux administrateurs"}), 403
        return fn(*args, **kwargs)
    return wrapper


def est_chaine_vide(valeur):
    """Vérifie si une chaîne est vide ou contient uniquement des espaces."""
    if valeur is None:
        return True
    if isinstance(valeur, str) and valeur.strip() == "":
        return True
    return False


def est_description_vide(description):
    """Vérifie si la description est considérée comme absente ou vide.
    
    Cas considérés comme description vide :
    - None
    - Chaîne vide ""
    - Chaîne avec uniquement des espaces "   "
    - "sans description" (insensible à la casse)
    - "pas de description" (insensible à la casse)
    """
    if description is None:
        return True
    
    description_nettoyee = description.strip().lower()
    
    valeurs_vides = [
        "",
        "sans description",
        "pas de description"
    ]
    
    return description_nettoyee in valeurs_vides


def convertir_prix(valeur):
    """Convertit la valeur en prix (float).
    
    Args:
        valeur: La valeur à convertir
    
    Returns:
        tuple (prix, est_vide, erreur)
        - prix: le prix converti (float) ou None si erreur
        - est_vide: True si la valeur était vide (sera traité comme 0)
        - erreur: message d'erreur ou None
    """
    # Absent
    if valeur is None:
        return None, False, "Le champ prix est obligatoire"
    
    # Vide → traiter comme 0
    if isinstance(valeur, str) and valeur.strip() == "":
        return 0.0, True, None
    
    # Conversion
    try:
        prix = float(valeur)
        if prix < 0:
            return None, False, "Le prix ne peut pas être négatif"
        return prix, False, None
    except (ValueError, TypeError):
        return None, False, "Le prix doit être un nombre"


def convertir_stock(valeur):
    """Convertit la valeur en quantité de stock (int).
    
    Args:
        valeur: La valeur à convertir
    
    Returns:
        tuple (stock, est_vide, erreur)
        - stock: la quantité convertie (int) ou None si erreur
        - est_vide: True si la valeur était vide (sera traité comme 0)
        - erreur: message d'erreur ou None
    """
    # Absent
    if valeur is None:
        return None, False, "Le champ quantite_stock est obligatoire"
    
    # Vide → traiter comme 0
    if isinstance(valeur, str) and valeur.strip() == "":
        return 0, True, None
    
    # Conversion
    try:
        stock = int(valeur)
        if stock < 0:
            return None, False, "La quantité en stock ne peut pas être négative"
        return stock, False, None
    except (ValueError, TypeError):
        return None, False, "La quantité en stock doit être un entier"


def generer_avertissements(description, categorie, prix, quantite_stock, action="créé"):
    """Génère une liste d'avertissements selon les valeurs des champs."""
    avertissements = []
    
    if est_description_vide(description):
        avertissements.append(f"Produit {action} sans description")
    
    if est_chaine_vide(categorie):
        avertissements.append(f"Produit {action} sans catégorie")
    
    if prix == 0:
        avertissements.append(f"Produit {action} avec un prix à 0 (gratuit)")
    
    if quantite_stock == 0:
        avertissements.append(f"Produit {action} avec un stock à 0 (indisponible)")
    
    return avertissements


@produits_bp.route("", methods=["GET"])
def get_produits():
    """Liste tous les produits avec recherche optionnelle.
    
    Query Parameters (optionnels) :
        - search (str) : Recherche dans le nom et la description
        - categorie (str) : Filtre par catégorie
        - prix_min (float) : Prix minimum
        - prix_max (float) : Prix maximum
        - disponible (bool) : Si "true", uniquement les produits en stock
    """
    search = request.args.get("search", "").strip()
    categorie = request.args.get("categorie", "").strip()
    prix_min = request.args.get("prix_min")
    prix_max = request.args.get("prix_max")
    disponible = request.args.get("disponible", "").lower()
    
    query = Produit.query
    
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            db.or_(
                Produit.nom.ilike(search_pattern),
                Produit.description.ilike(search_pattern)
            )
        )
    
    if categorie:
        query = query.filter(Produit.categorie.ilike(f"%{categorie}%"))
    
    if prix_min:
        try:
            prix_min = float(prix_min)
            query = query.filter(Produit.prix >= prix_min)
        except ValueError:
            pass
    
    if prix_max:
        try:
            prix_max = float(prix_max)
            query = query.filter(Produit.prix <= prix_max)
        except ValueError:
            pass
    
    if disponible == "true":
        query = query.filter(Produit.quantite_stock > 0)
    elif disponible == "false":
        query = query.filter(Produit.quantite_stock == 0)
    
    produits = query.all()
    
    return jsonify([p.to_dict() for p in produits]), 200


@produits_bp.route("/<int:id>", methods=["GET"])
def get_produit(id: int):
    """Récupère un produit par son ID."""
    produit = db.session.get(Produit, id)
    if not produit:
        return jsonify({"error": "Produit non trouvé"}), 404
    return jsonify(produit.to_dict()), 200


@produits_bp.route("", methods=["POST"])
@admin_required
def create_produit():
    """Crée un nouveau produit (admin uniquement)."""
    data = request.get_json(silent=True)
    
    if not data:
        return jsonify({"error": "Données JSON requises"}), 400
    
    nom = data.get("nom")
    categorie = data.get("categorie")
    prix_raw = data.get("prix")
    stock_raw = data.get("quantite_stock")
    description = data.get("description", "")
    
    # BLOCAGE : nom absent OU vide
    if est_chaine_vide(nom):
        return jsonify({"error": "Le champ nom est obligatoire et ne peut pas être vide"}), 400
    
    # BLOCAGE : categorie absent (vide = avertissement)
    if categorie is None:
        return jsonify({"error": "Le champ categorie est obligatoire"}), 400
    
    # Conversion prix (vide = 0 avec avertissement)
    prix, prix_vide, prix_erreur = convertir_prix(prix_raw)
    if prix_erreur:
        return jsonify({"error": prix_erreur}), 400
    
    # Conversion stock (vide = 0 avec avertissement)
    quantite_stock, stock_vide, stock_erreur = convertir_stock(stock_raw)
    if stock_erreur:
        return jsonify({"error": stock_erreur}), 400
    
    # Créer le produit
    produit = Produit(
        nom=nom.strip(),
        description=description,
        categorie=categorie,
        prix=prix,
        quantite_stock=quantite_stock
    )
    
    db.session.add(produit)
    db.session.commit()
    
    # Générer les avertissements
    avertissements = generer_avertissements(description, categorie, prix, quantite_stock, "créé")
    
    response = {
        "message": "Produit créé avec succès",
        "produit": produit.to_dict()
    }
    
    if avertissements:
        response["avertissements"] = avertissements
    
    return jsonify(response), 201


@produits_bp.route("/<int:id>", methods=["PUT"])
@admin_required
def update_produit(id: int):
    """Modifie un produit existant (admin uniquement)."""
    produit = db.session.get(Produit, id)
    if not produit:
        return jsonify({"error": "Produit non trouvé"}), 404
    
    data = request.get_json(silent=True)
    
    if not data:
        return jsonify({"error": "Données JSON requises"}), 400
    
    nom = data.get("nom")
    categorie = data.get("categorie")
    prix_raw = data.get("prix")
    stock_raw = data.get("quantite_stock")
    description = data.get("description", "")
    
    # BLOCAGE : nom absent OU vide
    if est_chaine_vide(nom):
        return jsonify({"error": "Le champ nom est obligatoire et ne peut pas être vide"}), 400
    
    # BLOCAGE : categorie absent (vide = avertissement)
    if categorie is None:
        return jsonify({"error": "Le champ categorie est obligatoire"}), 400
    
    # Conversion prix (vide = 0 avec avertissement)
    prix, prix_vide, prix_erreur = convertir_prix(prix_raw)
    if prix_erreur:
        return jsonify({"error": prix_erreur}), 400
    
    # Conversion stock (vide = 0 avec avertissement)
    quantite_stock, stock_vide, stock_erreur = convertir_stock(stock_raw)
    if stock_erreur:
        return jsonify({"error": stock_erreur}), 400
    
    # Mettre à jour le produit
    produit.nom = nom.strip()
    produit.description = description
    produit.categorie = categorie
    produit.prix = prix
    produit.quantite_stock = quantite_stock
    
    db.session.commit()
    
    # Générer les avertissements
    avertissements = generer_avertissements(description, categorie, prix, quantite_stock, "modifié")
    
    response = {
        "message": "Produit modifié avec succès",
        "produit": produit.to_dict()
    }
    
    if avertissements:
        response["avertissements"] = avertissements
    
    return jsonify(response), 200


@produits_bp.route("/<int:id>", methods=["DELETE"])
@admin_required
def delete_produit(id: int):
    """Supprime un produit (admin uniquement)."""
    produit = db.session.get(Produit, id)
    if not produit:
        return jsonify({"error": "Produit non trouvé"}), 404
    
    db.session.delete(produit)
    db.session.commit()
    
    return jsonify({"message": "Produit supprimé avec succès"}), 200
