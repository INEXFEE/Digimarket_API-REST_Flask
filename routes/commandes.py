"""Routes API de gestion des commandes.

Endpoints :
- GET /api/commandes : Liste des commandes (admin: toutes, client: les siennes)
- GET /api/commandes/{id} : Détail d'une commande
- POST /api/commandes : Créer une commande (avec vérification/décrémentation stock)
- PATCH /api/commandes/{id} : Modifier le statut (admin uniquement)
- GET /api/commandes/{id}/lignes : Lignes de commande
"""
from functools import wraps
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt, get_jwt_identity
from models import db, Commande, LigneCommande, Produit, Utilisateur

commandes_bp = Blueprint("commandes", __name__, url_prefix="/api/commandes")

STATUTS_VALIDES = ("en_attente", "validée", "expédiée", "annulée")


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


@commandes_bp.route("", methods=["GET"])
@jwt_required()
def get_commandes():
    """Liste des commandes.
    
    - Admin : voit toutes les commandes
    - Client : voit uniquement ses commandes
    
    Returns:
        200 : Liste des commandes
    """
    claims = get_jwt()
    user_id = int(get_jwt_identity())
    
    if claims.get("role") == "admin":
        commandes = Commande.query.all()
    else:
        commandes = Commande.query.filter_by(utilisateur_id=user_id).all()
    
    return jsonify([c.to_dict() for c in commandes]), 200


@commandes_bp.route("/<int:id>", methods=["GET"])
@jwt_required()
def get_commande(id: int):
    """Récupère une commande par son ID.
    
    - Admin : peut voir toute commande
    - Client : peut voir uniquement ses commandes
    
    Args:
        id: ID de la commande
    
    Returns:
        200 : Commande trouvée
        403 : Accès refusé
        404 : Commande non trouvée
    """
    commande = db.session.get(Commande, id)
    if not commande:
        return jsonify({"error": "Commande non trouvée"}), 404
    
    claims = get_jwt()
    user_id = int(get_jwt_identity())
    
    if claims.get("role") != "admin" and commande.utilisateur_id != user_id:
        return jsonify({"error": "Accès refusé"}), 403
    
    return jsonify(commande.to_dict()), 200


@commandes_bp.route("", methods=["POST"])
@jwt_required()
def create_commande():
    """Crée une nouvelle commande.
    
    Body JSON attendu :
        - adresse_livraison (str) : Adresse de livraison
        - lignes (list) : Liste des produits à commander
            - produit_id (int) : ID du produit
            - quantite (int) : Quantité commandée
    
    Contraintes :
        - Vérifie que le stock est suffisant pour chaque produit
        - Décrémente le stock lors de la création
    
    Returns:
        201 : Commande créée
        400 : Données manquantes, invalides ou stock insuffisant
        404 : Produit non trouvé
    """
    data = request.get_json(silent=True)
    
    if not data:
        return jsonify({"error": "Données JSON requises"}), 400
    
    adresse_livraison = data.get("adresse_livraison")
    lignes = data.get("lignes")
    
    if not adresse_livraison:
        return jsonify({"error": "L'adresse de livraison est obligatoire"}), 400
    
    if not lignes or not isinstance(lignes, list) or len(lignes) == 0:
        return jsonify({"error": "Au moins une ligne de commande est requise"}), 400
    
    user_id = int(get_jwt_identity())
    
    # Vérifier le stock et préparer les lignes
    lignes_a_creer = []
    for ligne in lignes:
        produit_id = ligne.get("produit_id")
        quantite = ligne.get("quantite")
        
        if produit_id is None or quantite is None:
            return jsonify({"error": "Chaque ligne doit avoir produit_id et quantite"}), 400
        
        try:
            quantite = int(quantite)
        except (ValueError, TypeError):
            return jsonify({"error": "La quantité doit être un entier"}), 400
        
        if quantite <= 0:
            return jsonify({"error": "La quantité doit être supérieure à 0"}), 400
        
        produit = db.session.get(Produit, produit_id)
        if not produit:
            return jsonify({"error": f"Produit {produit_id} non trouvé"}), 404
        
        if produit.quantite_stock < quantite:
            return jsonify({
                "error": f"Stock insuffisant pour {produit.nom}",
                "stock_disponible": produit.quantite_stock,
                "quantite_demandee": quantite
            }), 400
        
        lignes_a_creer.append({
            "produit": produit,
            "quantite": quantite,
            "prix_unitaire": produit.prix
        })
    
    # Créer la commande
    commande = Commande(
        utilisateur_id=user_id,
        adresse_livraison=adresse_livraison,
        statut="en_attente"
    )
    db.session.add(commande)
    db.session.flush()  # Pour obtenir l'ID de la commande
    
    # Créer les lignes et décrémenter le stock
    for ligne_data in lignes_a_creer:
        produit = ligne_data["produit"]
        quantite = ligne_data["quantite"]
        
        ligne_commande = LigneCommande(
            commande_id=commande.id,
            produit_id=produit.id,
            quantite=quantite,
            prix_unitaire=ligne_data["prix_unitaire"]
        )
        db.session.add(ligne_commande)
        
        # Décrémenter le stock
        produit.quantite_stock -= quantite
    
    db.session.commit()
    
    return jsonify({
        "message": "Commande créée avec succès",
        "commande": commande.to_dict()
    }), 201


@commandes_bp.route("/<int:id>", methods=["PATCH"])
@admin_required
def update_statut_commande(id: int):
    """Modifie le statut d'une commande (admin uniquement).
    
    Args:
        id: ID de la commande
    
    Body JSON attendu :
        - statut (str) : Nouveau statut (en_attente, validée, expédiée, annulée)
    
    Returns:
        200 : Statut modifié
        400 : Statut invalide ou données manquantes
        404 : Commande non trouvée
    """
    commande = db.session.get(Commande, id)
    if not commande:
        return jsonify({"error": "Commande non trouvée"}), 404
    
    data = request.get_json(silent=True)
    
    if not data:
        return jsonify({"error": "Données JSON requises"}), 400
    
    statut = data.get("statut")
    
    if not statut:
        return jsonify({"error": "Le champ statut est obligatoire"}), 400
    
    if statut not in STATUTS_VALIDES:
        return jsonify({
            "error": f"Statut invalide. Valeurs acceptées : {', '.join(STATUTS_VALIDES)}"
        }), 400
    
    commande.statut = statut
    db.session.commit()
    
    return jsonify({
        "message": "Statut modifié avec succès",
        "commande": commande.to_dict()
    }), 200


@commandes_bp.route("/<int:id>/lignes", methods=["GET"])
@jwt_required()
def get_lignes_commande(id: int):
    """Récupère les lignes d'une commande.
    
    - Admin : peut voir les lignes de toute commande
    - Client : peut voir uniquement les lignes de ses commandes
    
    Args:
        id: ID de la commande
    
    Returns:
        200 : Liste des lignes
        403 : Accès refusé
        404 : Commande non trouvée
    """
    commande = db.session.get(Commande, id)
    if not commande:
        return jsonify({"error": "Commande non trouvée"}), 404
    
    claims = get_jwt()
    user_id = int(get_jwt_identity())
    
    if claims.get("role") != "admin" and commande.utilisateur_id != user_id:
        return jsonify({"error": "Accès refusé"}), 403
    
    lignes = LigneCommande.query.filter_by(commande_id=id).all()
    
    return jsonify([l.to_dict() for l in lignes]), 200
