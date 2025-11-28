"""Package contenant les blueprints des routes API."""
from routes.auth import auth_bp
from routes.produits import produits_bp
from routes.commandes import commandes_bp

__all__ = ["auth_bp", "produits_bp", "commandes_bp"]
