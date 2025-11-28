"""Tests pour les routes d'authentification (Étape 1).

Tests couverts :
- POST /api/auth/register : Inscription
- POST /api/auth/login : Connexion et génération JWT
"""
import pytest
from app import create_app
from models import db, Utilisateur
from config import Config


class TestConfig(Config):
    """Configuration pour les tests."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


@pytest.fixture
def app():
    """Crée une application de test."""
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    """Crée un client de test."""
    return app.test_client()


class TestRegister:
    """Tests pour POST /api/auth/register."""
    
    def test_register_success(self, client):
        """Test inscription réussie."""
        response = client.post("/api/auth/register", json={
            "email": "test@example.com",
            "mot_de_passe": "password123",
            "nom": "Test User"
        })
        
        assert response.status_code == 201
        data = response.get_json()
        assert data["message"] == "Utilisateur créé avec succès"
        assert data["utilisateur"]["email"] == "test@example.com"
        assert data["utilisateur"]["nom"] == "Test User"
        assert data["utilisateur"]["role"] == "client"
        assert "mot_de_passe" not in data["utilisateur"]
    
    def test_register_admin(self, client):
        """Test inscription d'un admin."""
        response = client.post("/api/auth/register", json={
            "email": "admin@example.com",
            "mot_de_passe": "admin123",
            "nom": "Admin User",
            "role": "admin"
        })
        
        assert response.status_code == 201
        data = response.get_json()
        assert data["utilisateur"]["role"] == "admin"
    
    def test_register_missing_fields(self, client):
        """Test inscription avec champs manquants."""
        response = client.post("/api/auth/register", json={
            "email": "test@example.com"
        })
        
        assert response.status_code == 400
        assert "obligatoires" in response.get_json()["error"]
    
    def test_register_duplicate_email(self, client):
        """Test inscription avec email déjà existant."""
        # Premier utilisateur
        client.post("/api/auth/register", json={
            "email": "test@example.com",
            "mot_de_passe": "password123",
            "nom": "Test User"
        })
        
        # Deuxième tentative avec même email
        response = client.post("/api/auth/register", json={
            "email": "test@example.com",
            "mot_de_passe": "other123",
            "nom": "Other User"
        })
        
        assert response.status_code == 409
        assert "déjà utilisé" in response.get_json()["error"]
    
    def test_register_invalid_role(self, client):
        """Test inscription avec rôle invalide."""
        response = client.post("/api/auth/register", json={
            "email": "test@example.com",
            "mot_de_passe": "password123",
            "nom": "Test User",
            "role": "superadmin"
        })
        
        assert response.status_code == 400
        assert "rôle" in response.get_json()["error"]


class TestLogin:
    """Tests pour POST /api/auth/login."""
    
    def test_login_success(self, client):
        """Test connexion réussie."""
        # Créer un utilisateur
        client.post("/api/auth/register", json={
            "email": "test@example.com",
            "mot_de_passe": "password123",
            "nom": "Test User"
        })
        
        # Se connecter
        response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "mot_de_passe": "password123"
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data["message"] == "Connexion réussie"
        assert "access_token" in data
        assert data["utilisateur"]["email"] == "test@example.com"
    
    def test_login_wrong_password(self, client):
        """Test connexion avec mauvais mot de passe."""
        # Créer un utilisateur
        client.post("/api/auth/register", json={
            "email": "test@example.com",
            "mot_de_passe": "password123",
            "nom": "Test User"
        })
        
        # Tenter connexion avec mauvais mot de passe
        response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "mot_de_passe": "wrongpassword"
        })
        
        assert response.status_code == 401
        assert "incorrect" in response.get_json()["error"]
    
    def test_login_unknown_email(self, client):
        """Test connexion avec email inconnu."""
        response = client.post("/api/auth/login", json={
            "email": "unknown@example.com",
            "mot_de_passe": "password123"
        })
        
        assert response.status_code == 401
        assert "incorrect" in response.get_json()["error"]
    
    def test_login_missing_fields(self, client):
        """Test connexion avec champs manquants."""
        response = client.post("/api/auth/login", json={
            "email": "test@example.com"
        })
        
        assert response.status_code == 400
        assert "obligatoires" in response.get_json()["error"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
