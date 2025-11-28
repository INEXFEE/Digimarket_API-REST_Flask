"""Routes API d'authentification.

Endpoints :
- POST /api/auth/register : Inscription d'un nouvel utilisateur
- POST /api/auth/login : Connexion et génération de token JWT
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from models import db, Utilisateur

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    """Inscription d'un nouvel utilisateur.
    
    Body JSON attendu :
        - email (str) : Email unique de l'utilisateur
        - mot_de_passe (str) : Mot de passe
        - nom (str) : Nom de l'utilisateur
        - role (str, optionnel) : "client" (défaut) ou "admin"
    
    Returns:
        201 : Utilisateur créé avec succès
        400 : Données manquantes ou invalides
        409 : Email déjà utilisé
    """
    data = request.get_json(silent=True)
    
    if not data:
        return jsonify({"error": "Données JSON requises"}), 400
    
    # Validation des champs obligatoires
    email = data.get("email")
    mot_de_passe = data.get("mot_de_passe")
    nom = data.get("nom")
    
    if not email or not mot_de_passe or not nom:
        return jsonify({"error": "Les champs email, mot_de_passe et nom sont obligatoires"}), 400
    
    # Vérifier si l'email existe déjà
    if Utilisateur.query.filter_by(email=email).first():
        return jsonify({"error": "Cet email est déjà utilisé"}), 409
    
    # Valider le rôle
    role = data.get("role", "client")
    if role not in ("client", "admin"):
        return jsonify({"error": "Le rôle doit être 'client' ou 'admin'"}), 400
    
    # Créer l'utilisateur
    utilisateur = Utilisateur(
        email=email,
        nom=nom,
        role=role
    )
    utilisateur.set_password(mot_de_passe)
    
    db.session.add(utilisateur)
    db.session.commit()
    
    return jsonify({
        "message": "Utilisateur créé avec succès",
        "utilisateur": utilisateur.to_dict()
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    """Connexion et génération de token JWT.
    
    Body JSON attendu :
        - email (str) : Email de l'utilisateur
        - mot_de_passe (str) : Mot de passe
    
    Returns:
        200 : Connexion réussie avec token JWT
        400 : Données manquantes
        401 : Identifiants invalides
    """
    data = request.get_json(silent=True)
    
    if not data:
        return jsonify({"error": "Données JSON requises"}), 400
    
    email = data.get("email")
    mot_de_passe = data.get("mot_de_passe")
    
    if not email or not mot_de_passe:
        return jsonify({"error": "Les champs email et mot_de_passe sont obligatoires"}), 400
    
    # Rechercher l'utilisateur
    utilisateur = Utilisateur.query.filter_by(email=email).first()
    
    if not utilisateur or not utilisateur.check_password(mot_de_passe):
        return jsonify({"error": "Email ou mot de passe incorrect"}), 401
    
    # Générer le token JWT avec l'identité et les informations supplémentaires
    access_token = create_access_token(
        identity=str(utilisateur.id),
        additional_claims={
            "email": utilisateur.email,
            "role": utilisateur.role
        }
    )
    
    return jsonify({
        "message": "Connexion réussie",
        "access_token": access_token,
        "utilisateur": utilisateur.to_dict()
    }), 200