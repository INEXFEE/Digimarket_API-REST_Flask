"""Modèles SQLAlchemy pour l'API DigiMarket.

Structure conforme au fichier Structure_des_donnees.pdf :
- Utilisateur : id, email, mot_de_passe, nom, role, date_creation
- Produit : id, nom, description, categorie, prix, quantite_stock, date_creation
- Commande : id, utilisateur_id, date_commande, adresse_livraison, statut
- LigneCommande : id, commande_id, produit_id, quantite, prix_unitaire
"""
from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


def utcnow():
    """Retourne la date/heure UTC actuelle."""
    return datetime.now(timezone.utc)


class Utilisateur(db.Model):
    """Modèle Utilisateur - stocke les informations de compte client et administrateur."""
    
    __tablename__ = "utilisateur"
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    mot_de_passe = db.Column(db.String(255), nullable=False)
    nom = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), nullable=False, default="client")  # client ou admin
    date_creation = db.Column(db.DateTime, nullable=False, default=utcnow)
    
    # Relation avec les commandes
    commandes = db.relationship("Commande", backref="utilisateur", lazy=True)
    
    def set_password(self, password: str) -> None:
        """Hache et stocke le mot de passe."""
        self.mot_de_passe = generate_password_hash(password)
    
    def check_password(self, password: str) -> bool:
        """Vérifie le mot de passe."""
        return check_password_hash(self.mot_de_passe, password)
    
    def to_dict(self) -> dict:
        """Retourne une représentation dictionnaire (sans mot de passe)."""
        return {
            "id": self.id,
            "email": self.email,
            "nom": self.nom,
            "role": self.role,
            "date_creation": self.date_creation.isoformat()
        }


class Produit(db.Model):
    """Modèle Produit - contient les informations du catalogue et des stocks."""
    
    __tablename__ = "produit"
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    categorie = db.Column(db.String(100), nullable=False)
    prix = db.Column(db.Float, nullable=False)
    quantite_stock = db.Column(db.Integer, nullable=False, default=0)
    date_creation = db.Column(db.DateTime, nullable=False, default=utcnow)
    
    # Relation avec les lignes de commande
    lignes_commande = db.relationship("LigneCommande", backref="produit", lazy=True)
    
    def to_dict(self) -> dict:
        """Retourne une représentation dictionnaire."""
        return {
            "id": self.id,
            "nom": self.nom,
            "description": self.description,
            "categorie": self.categorie,
            "prix": self.prix,
            "quantite_stock": self.quantite_stock,
            "date_creation": self.date_creation.isoformat()
        }


class Commande(db.Model):
    """Modèle Commande - enregistre les informations générales des commandes."""
    
    __tablename__ = "commande"
    
    id = db.Column(db.Integer, primary_key=True)
    utilisateur_id = db.Column(db.Integer, db.ForeignKey("utilisateur.id"), nullable=False)
    date_commande = db.Column(db.DateTime, nullable=False, default=utcnow)
    adresse_livraison = db.Column(db.String(500), nullable=False)
    statut = db.Column(db.String(50), nullable=False, default="en_attente")  # en_attente, validée, expédiée, annulée
    
    # Relation avec les lignes de commande
    lignes = db.relationship("LigneCommande", backref="commande", lazy=True)
    
    def to_dict(self) -> dict:
        """Retourne une représentation dictionnaire avec les infos du client."""
        result = {
            "id": self.id,
            "utilisateur_id": self.utilisateur_id,
            "client_nom": self.utilisateur.nom if self.utilisateur else None,
            "client_email": self.utilisateur.email if self.utilisateur else None,
            "date_commande": self.date_commande.isoformat(),
            "adresse_livraison": self.adresse_livraison,
            "statut": self.statut
        }
        return result


class LigneCommande(db.Model):
    """Modèle LigneCommande - détaille le contenu précis de chaque commande."""
    
    __tablename__ = "ligne_commande"
    
    id = db.Column(db.Integer, primary_key=True)
    commande_id = db.Column(db.Integer, db.ForeignKey("commande.id"), nullable=False)
    produit_id = db.Column(db.Integer, db.ForeignKey("produit.id"), nullable=False)
    quantite = db.Column(db.Integer, nullable=False)
    prix_unitaire = db.Column(db.Float, nullable=False)
    
    def to_dict(self) -> dict:
        """Retourne une représentation dictionnaire avec le nom du produit."""
        result = {
            "id": self.id,
            "commande_id": self.commande_id,
            "produit_id": self.produit_id,
            "produit_nom": self.produit.nom if self.produit else None,
            "quantite": self.quantite,
            "prix_unitaire": self.prix_unitaire
        }
        return result
