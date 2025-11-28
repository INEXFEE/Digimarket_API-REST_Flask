"""Tests pour les routes du catalogue produits (Étape 2).

Tests couverts :
- GET /api/produits : Liste des produits avec recherche
- GET /api/produits/{id} : Détail d'un produit
- POST /api/produits : Création (admin)
- PUT /api/produits/{id} : Modification (admin)
- DELETE /api/produits/{id} : Suppression (admin)
"""
import pytest
from app import create_app
from models import db, Utilisateur, Produit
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
def sample_product(client, admin_token):
    """Crée un produit de test."""
    response = client.post("/api/produits",
        json={
            "nom": "Clavier mécanique",
            "description": "Clavier RGB gaming",
            "categorie": "Périphériques",
            "prix": 89.99,
            "quantite_stock": 50
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    return response.get_json()["produit"]


@pytest.fixture
def multiple_products(client, admin_token):
    """Crée plusieurs produits pour tester la recherche."""
    products = [
        {
            "nom": "Clavier mécanique RGB",
            "description": "Clavier gaming avec switches Cherry MX",
            "categorie": "Périphériques",
            "prix": 129.99,
            "quantite_stock": 50
        },
        {
            "nom": "Souris Gaming Logitech",
            "description": "Souris haute précision pour gaming",
            "categorie": "Périphériques",
            "prix": 79.99,
            "quantite_stock": 100
        },
        {
            "nom": "Écran 27 pouces 144Hz",
            "description": "Moniteur gaming QHD",
            "categorie": "Écrans",
            "prix": 349.99,
            "quantite_stock": 20
        },
        {
            "nom": "PC Portable Gaming",
            "description": "Ordinateur portable avec RTX 4060",
            "categorie": "PC Portables",
            "prix": 1299.99,
            "quantite_stock": 10
        },
        {
            "nom": "Casque Audio Sans Fil",
            "description": "Casque gaming surround 7.1",
            "categorie": "Audio",
            "prix": 149.99,
            "quantite_stock": 0  # Rupture de stock
        },
    ]
    
    created = []
    for product in products:
        response = client.post("/api/produits",
            json=product,
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        created.append(response.get_json()["produit"])
    
    return created


class TestGetProduits:
    """Tests pour GET /api/produits."""
    
    def test_get_produits_empty(self, client):
        """Test liste vide."""
        response = client.get("/api/produits")
        assert response.status_code == 200
        assert response.get_json() == []
    
    def test_get_produits_with_data(self, client, sample_product):
        """Test liste avec produits."""
        response = client.get("/api/produits")
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
        assert data[0]["nom"] == "Clavier mécanique"


class TestSearchProduits:
    """Tests pour la recherche de produits."""
    
    def test_search_by_name(self, client, multiple_products):
        """Test recherche par nom."""
        response = client.get("/api/produits?search=clavier")
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
        assert "Clavier" in data[0]["nom"]
    
    def test_search_by_description(self, client, multiple_products):
        """Test recherche dans la description."""
        response = client.get("/api/produits?search=RTX")
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
        assert "PC Portable" in data[0]["nom"]
    
    def test_search_case_insensitive(self, client, multiple_products):
        """Test recherche insensible à la casse."""
        response = client.get("/api/produits?search=GAMING")
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) >= 3  # Plusieurs produits contiennent "gaming"
    
    def test_filter_by_categorie(self, client, multiple_products):
        """Test filtre par catégorie."""
        response = client.get("/api/produits?categorie=Périphériques")
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 2
        for product in data:
            assert product["categorie"] == "Périphériques"
    
    def test_filter_by_prix_min(self, client, multiple_products):
        """Test filtre par prix minimum."""
        response = client.get("/api/produits?prix_min=200")
        assert response.status_code == 200
        data = response.get_json()
        for product in data:
            assert product["prix"] >= 200
    
    def test_filter_by_prix_max(self, client, multiple_products):
        """Test filtre par prix maximum."""
        response = client.get("/api/produits?prix_max=100")
        assert response.status_code == 200
        data = response.get_json()
        for product in data:
            assert product["prix"] <= 100
    
    def test_filter_by_prix_range(self, client, multiple_products):
        """Test filtre par fourchette de prix."""
        response = client.get("/api/produits?prix_min=100&prix_max=200")
        assert response.status_code == 200
        data = response.get_json()
        for product in data:
            assert 100 <= product["prix"] <= 200
    
    def test_filter_disponible_true(self, client, multiple_products):
        """Test filtre produits disponibles."""
        response = client.get("/api/produits?disponible=true")
        assert response.status_code == 200
        data = response.get_json()
        for product in data:
            assert product["quantite_stock"] > 0
    
    def test_filter_disponible_false(self, client, multiple_products):
        """Test filtre produits en rupture."""
        response = client.get("/api/produits?disponible=false")
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 1
        assert data[0]["quantite_stock"] == 0
    
    def test_search_combined_filters(self, client, multiple_products):
        """Test recherche avec filtres combinés."""
        response = client.get("/api/produits?search=gaming&categorie=Périphériques&prix_max=100")
        assert response.status_code == 200
        data = response.get_json()
        for product in data:
            assert product["categorie"] == "Périphériques"
            assert product["prix"] <= 100
    
    def test_search_no_results(self, client, multiple_products):
        """Test recherche sans résultats."""
        response = client.get("/api/produits?search=produitinexistant")
        assert response.status_code == 200
        data = response.get_json()
        assert len(data) == 0
    
    def test_search_invalid_prix_ignored(self, client, multiple_products):
        """Test que les prix invalides sont ignorés."""
        response = client.get("/api/produits?prix_min=invalid")
        assert response.status_code == 200
        # Doit retourner tous les produits (filtre ignoré)
        data = response.get_json()
        assert len(data) == 5


class TestGetProduit:
    """Tests pour GET /api/produits/{id}."""
    
    def test_get_produit_success(self, client, sample_product):
        """Test récupération d'un produit existant."""
        response = client.get(f"/api/produits/{sample_product['id']}")
        assert response.status_code == 200
        data = response.get_json()
        assert data["nom"] == "Clavier mécanique"
        assert data["prix"] == 89.99
    
    def test_get_produit_not_found(self, client):
        """Test produit inexistant."""
        response = client.get("/api/produits/999")
        assert response.status_code == 404
        assert "non trouvé" in response.get_json()["error"]


class TestCreateProduit:
    """Tests pour POST /api/produits."""
    
    def test_create_produit_admin_success(self, client, admin_token):
        """Test création par admin."""
        response = client.post("/api/produits",
            json={
                "nom": "Souris gaming",
                "description": "Souris 16000 DPI",
                "categorie": "Périphériques",
                "prix": 59.99,
                "quantite_stock": 100
            },
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 201
        data = response.get_json()
        assert data["message"] == "Produit créé avec succès"
        assert data["produit"]["nom"] == "Souris gaming"
    
    def test_create_produit_without_description_warning(self, client, admin_token):
        """Test création sans description génère un avertissement."""
        response = client.post("/api/produits",
            json={
                "nom": "Produit sans description",
                "categorie": "Test",
                "prix": 10.00,
                "quantite_stock": 5
            },
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 201
        data = response.get_json()
        assert "avertissements" in data
        assert "Produit créé sans description" in data["avertissements"]
    
    def test_create_produit_prix_zero_warning(self, client, admin_token):
        """Test création avec prix à 0 génère un avertissement."""
        response = client.post("/api/produits",
            json={
                "nom": "Produit gratuit",
                "description": "Un produit gratuit",
                "categorie": "Promo",
                "prix": 0,
                "quantite_stock": 10
            },
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 201
        data = response.get_json()
        assert "avertissements" in data
        assert "Produit créé avec un prix à 0 (gratuit)" in data["avertissements"]
    
    def test_create_produit_stock_zero_warning(self, client, admin_token):
        """Test création avec stock à 0 génère un avertissement."""
        response = client.post("/api/produits",
            json={
                "nom": "Produit indisponible",
                "description": "En rupture de stock",
                "categorie": "Test",
                "prix": 50.00,
                "quantite_stock": 0
            },
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 201
        data = response.get_json()
        assert "avertissements" in data
        assert "Produit créé avec un stock à 0 (indisponible)" in data["avertissements"]
    
    def test_create_produit_client_forbidden(self, client, client_token):
        """Test création refusée pour client."""
        response = client.post("/api/produits",
            json={
                "nom": "Souris",
                "categorie": "Périphériques",
                "prix": 29.99,
                "quantite_stock": 10
            },
            headers={"Authorization": f"Bearer {client_token}"}
        )
        assert response.status_code == 403
        assert "administrateurs" in response.get_json()["error"]
    
    def test_create_produit_no_auth(self, client):
        """Test création sans authentification."""
        response = client.post("/api/produits",
            json={
                "nom": "Souris",
                "categorie": "Périphériques",
                "prix": 29.99,
                "quantite_stock": 10
            }
        )
        assert response.status_code == 401
    
    def test_create_produit_missing_fields(self, client, admin_token):
        """Test création avec champs manquants."""
        response = client.post("/api/produits",
            json={"nom": "Souris"},
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 400
        assert "obligatoires" in response.get_json()["error"]
    
    def test_create_produit_negative_price(self, client, admin_token):
        """Test création avec prix négatif."""
        response = client.post("/api/produits",
            json={
                "nom": "Souris",
                "categorie": "Périphériques",
                "prix": -10,
                "quantite_stock": 10
            },
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 400
        assert "négatif" in response.get_json()["error"]
    
    def test_create_produit_no_json_body(self, client, admin_token):
        """Test création sans body JSON."""
        response = client.post("/api/produits",
            headers={
                "Authorization": f"Bearer {admin_token}",
                "Content-Type": "application/json"
            }
        )
        assert response.status_code == 400
        assert "Données JSON requises" in response.get_json()["error"]


class TestUpdateProduit:
    """Tests pour PUT /api/produits/{id}."""
    
    def test_update_produit_admin_success(self, client, admin_token, sample_product):
        """Test modification par admin."""
        response = client.put(f"/api/produits/{sample_product['id']}",
            json={
                "nom": "Clavier mécanique Pro",
                "description": "Clavier RGB amélioré",
                "categorie": "Périphériques",
                "prix": 129.99,
                "quantite_stock": 30
            },
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data["produit"]["nom"] == "Clavier mécanique Pro"
        assert data["produit"]["prix"] == 129.99
    
    def test_update_produit_client_forbidden(self, client, client_token, sample_product):
        """Test modification refusée pour client."""
        response = client.put(f"/api/produits/{sample_product['id']}",
            json={
                "nom": "Clavier modifié",
                "categorie": "Périphériques",
                "prix": 99.99,
                "quantite_stock": 20
            },
            headers={"Authorization": f"Bearer {client_token}"}
        )
        assert response.status_code == 403
    
    def test_update_produit_not_found(self, client, admin_token):
        """Test modification produit inexistant."""
        response = client.put("/api/produits/999",
            json={
                "nom": "Test",
                "categorie": "Test",
                "prix": 10,
                "quantite_stock": 10
            },
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 404


class TestDeleteProduit:
    """Tests pour DELETE /api/produits/{id}."""
    
    def test_delete_produit_admin_success(self, client, admin_token, sample_product):
        """Test suppression par admin."""
        response = client.delete(f"/api/produits/{sample_product['id']}",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 200
        assert "supprimé" in response.get_json()["message"]
        
        # Vérifier que le produit n'existe plus
        response = client.get(f"/api/produits/{sample_product['id']}")
        assert response.status_code == 404
    
    def test_delete_produit_client_forbidden(self, client, client_token, sample_product):
        """Test suppression refusée pour client."""
        response = client.delete(f"/api/produits/{sample_product['id']}",
            headers={"Authorization": f"Bearer {client_token}"}
        )
        assert response.status_code == 403
    
    def test_delete_produit_not_found(self, client, admin_token):
        """Test suppression produit inexistant."""
        response = client.delete("/api/produits/999",
            headers={"Authorization": f"Bearer {admin_token}"}
        )
        assert response.status_code == 404


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
