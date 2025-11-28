"""Application Flask principale pour l'API DigiMarket."""
from flask import Flask
from flask_jwt_extended import JWTManager
from config import Config
from models import db
from routes.auth import auth_bp
from routes.produits import produits_bp
from routes.commandes import commandes_bp


def create_app(config_class=Config):
    """Factory function pour créer l'application Flask.
    
    Args:
        config_class: Classe de configuration à utiliser
    
    Returns:
        Application Flask configurée
    """
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialiser les extensions
    db.init_app(app)
    JWTManager(app)
    
    # Enregistrer les blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(produits_bp)
    app.register_blueprint(commandes_bp)
    
    # Créer les tables si elles n'existent pas
    with app.app_context():
        db.create_all()
    
    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
