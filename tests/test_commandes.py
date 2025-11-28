"""Tests pour les routes de gestion des commandes (Étape 3).

Tests couverts :
- GET /api/commandes : Liste des commandes (admin vs client)
- GET /api/commandes/{id} : Détail d'une commande
- POST /api/commandes : Création avec gestion du stock
- PATCH /api/commandes/{id} : Modification du statut (admin)
- GET /api/commandes/{id}/lignes : Lignes de commande
"""
import pytest
from app import create_app
from models import db, Utilisateur, Produit, Commande, LigneCommande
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


@pytest.fixture
def admin_token(client):
    """Crée un admin et retourne son token."""
    client.post("/api/auth/register", json={
        "email": "admin@test.com",
        "mot_de_passe": "admin123",
        "nom": "Admin",
        "role": "admin"
    })
    response = client.post("/api/auth/login", json={
        "email": "admin@test.com",
        "mot_de_passe": "admin123"
    })
    return response.get_json()["access_token"]


@pytest.fixture
def client_token(client):
    """Crée un client et retourne son token."""
    client.post("/api/auth/register", json={
        "email": "client@test.com",
        "mot_de_passe": "client123",
        "nom": "Client"
    })
    response = client.post("/api/auth/login", json={
        "email": "client@test.com",
        "mot_de_passe": "client123"
    })
    return response.get_json()["access_token"]


@pytest.fixture
def autre_client_token(client):
    """Crée un autre client et retourne son token."""
    client.post("/api/auth/register", json={
        "email": "autre@test.com",
        "mot_de_passe": "autre123",
        "nom": "Autre Client"
    })
    response = client.post("/api/auth/login", json={
        "email": "autre@test.com",
        "mot_de_passe": "autre123"
    })
    return response.get_json()["access_token"]


@pytest.fixture
def sample_products(client, admin_token):
    """Crée des produits de test."""
    products = []
    for i, (nom, prix, stock) in enumerate([
        ("Clavier", 89.99, 50),
        ("Souris", 49.99, 100),
        ("Écran", 299.99, 10)
    ], 1):
        response = client.post("/api/produits",
            json={
                "nom": nom,
                "categorie": "Périphériques",
                "prix": prix,
                "quantite_stock": stock
            },
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        products.append(response.get_json()["produit"])
    return products


@pytest.fixture
def sample_commande(client, client_token, sample_products):
    """Crée une commande de test."""
    response = client.post("/api/commandes",
        json={
            "adresse_livraison": "123 Rue Test",
            "lignes": [
                {"produit_id": sample_products[0]["id"], "quantite": 2}
            ]
        },
        headers={"Authorization": f"Bearer {client_token}"}
    )
    return response.get_json()["commande"]


class TestGetCommandes:
    """Tests pour GET /api/commandes."""
    
    def test_get_commandes_client_voit_ses_commandes(self, client, client_token, sample_commande):
        """Un client voit uniquement ses commandes."""
        response = client.get("/api/commandes",
            headers={"Authorization": f"Bearer {client_token}"}
        )
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
        assert data[0]["id"] == sample_commande["id"]
    
    def test_get_commandes_client_ne_voit_pas_autres(self, client, client_token, autre_client_token, sample_commande):
        """Un client ne voit pas les commandes des autres."""
        response = client.get("/api/commandes",
            headers={"Authorization": f"Bearer {autre_client_token}"}
        )
        assert response.status_code == 200
        assert response.get_json() == []
    
    def test_get_commandes_admin_voit_tout(self, client, admin_token, client_token, sample_commande):
        """Un admin voit toutes les commandes."""
        response = client.get("/api/commandes",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
    
    def test_get_commandes_sans_auth(self, client):
        """Sans authentification, accès refusé."""
        response = client.get("/api/commandes")
        assert response.status_code == 401


class TestGetCommande:
    """Tests pour GET /api/commandes/{id}."""
    
    def test_get_commande_proprietaire(self, client, client_token, sample_commande):
        """Le propriétaire peut voir sa commande."""
        response = client.get(f"/api/commandes/{sample_commande['id']}",
            headers={"Authorization": f"Bearer {client_token}"}
        )
        assert response.status_code == 200
        assert response.get_json()["id"] == sample_commande["id"]
    
    def test_get_commande_autre_client_refuse(self, client, autre_client_token, sample_commande):
        """Un autre client ne peut pas voir la commande."""
        response = client.get(f"/api/commandes/{sample_commande['id']}",
            headers={"Authorization": f"Bearer {autre_client_token}"}
        )
        assert response.status_code == 403
    
    def test_get_commande_admin_ok(self, client, admin_token, sample_commande):
        """Un admin peut voir toute commande."""
        response = client.get(f"/api/commandes/{sample_commande['id']}",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200
    
    def test_get_commande_not_found(self, client, client_token):
        """Commande inexistante."""
        response = client.get("/api/commandes/999",
            headers={"Authorization": f"Bearer {client_token}"}
        )
        assert response.status_code == 404


class TestCreateCommande:
    """Tests pour POST /api/commandes."""
    
    def test_create_commande_success(self, client, client_token, sample_products):
        """Création réussie avec décrémentation du stock."""
        stock_initial = sample_products[0]["quantite_stock"]
        
        response = client.post("/api/commandes",
            json={
                "adresse_livraison": "456 Avenue Test",
                "lignes": [
                    {"produit_id": sample_products[0]["id"], "quantite": 3},
                    {"produit_id": sample_products[1]["id"], "quantite": 1}
                ]
            },
            headers={"Authorization": f"Bearer {client_token}"}
        )
        
        assert response.status_code == 201
        data = response.get_json()
        assert data["message"] == "Commande créée avec succès"
        assert data["commande"]["statut"] == "en_attente"
        
        # Vérifier que le stock a été décrémenté
        prod_response = client.get(f"/api/produits/{sample_products[0]['id']}")
        nouveau_stock = prod_response.get_json()["quantite_stock"]
        assert nouveau_stock == stock_initial - 3
    
    def test_create_commande_stock_insuffisant(self, client, client_token, sample_products):
        """Erreur si stock insuffisant."""
        response = client.post("/api/commandes",
            json={
                "adresse_livraison": "123 Rue Test",
                "lignes": [
                    {"produit_id": sample_products[2]["id"], "quantite": 999}
                ]
            },
            headers={"Authorization": f"Bearer {client_token}"}
        )
        
        assert response.status_code == 409
        data = response.get_json()
        assert "Stock insuffisant" in data["error"]
        assert "stock_disponible" in data
    
    def test_create_commande_produit_inexistant(self, client, client_token):
        """Erreur si produit inexistant."""
        response = client.post("/api/commandes",
            json={
                "adresse_livraison": "123 Rue Test",
                "lignes": [
                    {"produit_id": 999, "quantite": 1}
                ]
            },
            headers={"Authorization": f"Bearer {client_token}"}
        )
        
        assert response.status_code == 404
        assert "non trouvé" in response.get_json()["error"]
    
    def test_create_commande_sans_adresse(self, client, client_token, sample_products):
        """Erreur si adresse manquante."""
        response = client.post("/api/commandes",
            json={
                "lignes": [
                    {"produit_id": sample_products[0]["id"], "quantite": 1}
                ]
            },
            headers={"Authorization": f"Bearer {client_token}"}
        )
        
        assert response.status_code == 400
        assert "adresse" in response.get_json()["error"].lower()
    
    def test_create_commande_sans_lignes(self, client, client_token):
        """Erreur si aucune ligne."""
        response = client.post("/api/commandes",
            json={
                "adresse_livraison": "123 Rue Test",
                "lignes": []
            },
            headers={"Authorization": f"Bearer {client_token}"}
        )
        
        assert response.status_code == 400
        assert "ligne" in response.get_json()["error"].lower()
    
    def test_create_commande_quantite_zero(self, client, client_token, sample_products):
        """Erreur si quantité <= 0."""
        response = client.post("/api/commandes",
            json={
                "adresse_livraison": "123 Rue Test",
                "lignes": [
                    {"produit_id": sample_products[0]["id"], "quantite": 0}
                ]
            },
            headers={"Authorization": f"Bearer {client_token}"}
        )
        
        assert response.status_code == 400
        assert "supérieure à 0" in response.get_json()["error"]
    
    def test_create_commande_sans_auth(self, client, sample_products):
        """Sans authentification, accès refusé."""
        response = client.post("/api/commandes",
            json={
                "adresse_livraison": "123 Rue Test",
                "lignes": [
                    {"produit_id": sample_products[0]["id"], "quantite": 1}
                ]
            }
        )
        assert response.status_code == 401


class TestUpdateStatutCommande:
    """Tests pour PATCH /api/commandes/{id}."""
    
    def test_update_statut_admin_success(self, client, admin_token, sample_commande):
        """Admin peut modifier le statut."""
        response = client.patch(f"/api/commandes/{sample_commande['id']}",
            json={"statut": "validée"},
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        
        assert response.status_code == 200
        assert response.get_json()["commande"]["statut"] == "validée"
    
    def test_update_statut_tous_statuts(self, client, admin_token, sample_commande):
        """Test de tous les statuts valides."""
        for statut in ("validée", "expédiée", "annulée", "en_attente"):
            response = client.patch(f"/api/commandes/{sample_commande['id']}",
                json={"statut": statut},
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == 200
            assert response.get_json()["commande"]["statut"] == statut
    
    def test_update_statut_invalide(self, client, admin_token, sample_commande):
        """Erreur si statut invalide."""
        response = client.patch(f"/api/commandes/{sample_commande['id']}",
            json={"statut": "invalide"},
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        
        assert response.status_code == 400
        assert "Statut invalide" in response.get_json()["error"]
    
    def test_update_statut_client_refuse(self, client, client_token, sample_commande):
        """Un client ne peut pas modifier le statut."""
        response = client.patch(f"/api/commandes/{sample_commande['id']}",
            json={"statut": "validée"},
            headers={"Authorization": f"Bearer {client_token}"}
        )
        
        assert response.status_code == 403
    
    def test_update_statut_not_found(self, client, admin_token):
        """Commande inexistante."""
        response = client.patch("/api/commandes/999",
            json={"statut": "validée"},
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        
        assert response.status_code == 404


class TestGetLignesCommande:
    """Tests pour GET /api/commandes/{id}/lignes."""
    
    def test_get_lignes_proprietaire(self, client, client_token, sample_commande, sample_products):
        """Le propriétaire peut voir les lignes."""
        response = client.get(f"/api/commandes/{sample_commande['id']}/lignes",
            headers={"Authorization": f"Bearer {client_token}"}
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
        assert data[0]["produit_id"] == sample_products[0]["id"]
        assert data[0]["quantite"] == 2
    
    def test_get_lignes_autre_client_refuse(self, client, autre_client_token, sample_commande):
        """Un autre client ne peut pas voir les lignes."""
        response = client.get(f"/api/commandes/{sample_commande['id']}/lignes",
            headers={"Authorization": f"Bearer {autre_client_token}"}
        )
        
        assert response.status_code == 403
    
    def test_get_lignes_admin_ok(self, client, admin_token, sample_commande):
        """Un admin peut voir les lignes de toute commande."""
        response = client.get(f"/api/commandes/{sample_commande['id']}/lignes",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        
        assert response.status_code == 200
    
    def test_get_lignes_not_found(self, client, client_token):
        """Commande inexistante."""
        response = client.get("/api/commandes/999/lignes",
            headers={"Authorization": f"Bearer {client_token}"}
        )
        
        assert response.status_code == 404


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
