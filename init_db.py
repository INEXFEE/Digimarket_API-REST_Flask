"""Script d'initialisation de la base de données avec données de test.

Usage :
    python init_db.py

Ce script :
1. Supprime la base existante (si présente)
2. Crée les tables
3. Insère des données de test (utilisateurs, produits, commandes)
"""
from pathlib import Path
from app import create_app
from models import db, Utilisateur, Produit, Commande, LigneCommande


def init_database():
    """Initialise la base de données avec des données de test."""
    app = create_app()
    
    with app.app_context():
        # Supprimer et recréer les tables
        db.drop_all()
        db.create_all()
        
        print("✓ Tables créées")
        
        # Créer les utilisateurs
        admin = Utilisateur(
            email="admin@digimarket.com",
            nom="Administrateur DigiMarket",
            role="admin"
        )
        admin.set_password("admin123")
        
        client1 = Utilisateur(
            email="client@digimarket.com",
            nom="Jean Dupont",
            role="client"
        )
        client1.set_password("client123")
        
        client2 = Utilisateur(
            email="marie.martin@email.com",
            nom="Marie Martin",
            role="client"
        )
        client2.set_password("marie123")
        
        db.session.add_all([admin, client1, client2])
        db.session.flush()
        
        print("✓ Utilisateurs créés")
        print(f"  - Admin : admin@digimarket.com / admin123")
        print(f"  - Client : client@digimarket.com / client123")
        print(f"  - Client : marie.martin@email.com / marie123")
        
        # Créer les produits
        produits = [
            Produit(
                nom="PC Portable Gaming MSI",
                description="PC portable gaming avec écran 15.6 pouces, processeur Intel i7, 16Go RAM, SSD 512Go, RTX 4060",
                categorie="PC Portables",
                prix=1299.99,
                quantite_stock=15
            ),
            Produit(
                nom="Clavier Mécanique RGB",
                description="Clavier mécanique avec switches Cherry MX Red, rétroéclairage RGB, repose-poignet inclus",
                categorie="Périphériques",
                prix=129.99,
                quantite_stock=50
            ),
            Produit(
                nom="Souris Gaming Logitech G502",
                description="Souris gaming haute précision, 25600 DPI, 11 boutons programmables, RGB",
                categorie="Périphériques",
                prix=79.99,
                quantite_stock=75
            ),
            Produit(
                nom="Écran 27 pouces 144Hz",
                description="Moniteur gaming 27 pouces, résolution QHD 2560x1440, 144Hz, 1ms, IPS",
                categorie="Écrans",
                prix=349.99,
                quantite_stock=20
            ),
            Produit(
                nom="Casque Audio Sans Fil",
                description="Casque gaming sans fil, son surround 7.1, autonomie 30h, micro détachable",
                categorie="Audio",
                prix=149.99,
                quantite_stock=40
            ),
            Produit(
                nom="SSD NVMe 1To",
                description="SSD NVMe PCIe 4.0, vitesse lecture 7000 Mo/s, écriture 5500 Mo/s",
                categorie="Stockage",
                prix=99.99,
                quantite_stock=100
            ),
            Produit(
                nom="Carte Graphique RTX 4070",
                description="NVIDIA GeForce RTX 4070, 12Go GDDR6X, Ray Tracing, DLSS 3",
                categorie="Composants",
                prix=649.99,
                quantite_stock=10
            ),
            Produit(
                nom="Webcam Full HD",
                description="Webcam 1080p 60fps, autofocus, correction automatique de la lumière, microphone intégré",
                categorie="Périphériques",
                prix=89.99,
                quantite_stock=60
            ),
            Produit(
                nom="Hub USB-C 7 ports",
                description="Hub USB-C multiport : 3x USB 3.0, HDMI 4K, lecteur SD, Ethernet, charge 100W",
                categorie="Accessoires",
                prix=59.99,
                quantite_stock=80
            ),
            Produit(
                nom="Tapis de Souris XL",
                description="Tapis de souris gaming XXL 900x400mm, surface optimisée, base antidérapante",
                categorie="Accessoires",
                prix=29.99,
                quantite_stock=120
            ),
        ]
        
        db.session.add_all(produits)
        db.session.flush()
        
        print(f"✓ {len(produits)} produits créés")
        
        # Créer des commandes de test
        commande1 = Commande(
            utilisateur_id=client1.id,
            adresse_livraison="15 Rue de la Paix, 75002 Paris",
            statut="validée"
        )
        db.session.add(commande1)
        db.session.flush()
        
        lignes1 = [
            LigneCommande(
                commande_id=commande1.id,
                produit_id=produits[1].id,  # Clavier
                quantite=1,
                prix_unitaire=produits[1].prix
            ),
            LigneCommande(
                commande_id=commande1.id,
                produit_id=produits[2].id,  # Souris
                quantite=1,
                prix_unitaire=produits[2].prix
            ),
        ]
        db.session.add_all(lignes1)
        
        # Décrémenter le stock
        produits[1].quantite_stock -= 1
        produits[2].quantite_stock -= 1
        
        commande2 = Commande(
            utilisateur_id=client1.id,
            adresse_livraison="15 Rue de la Paix, 75002 Paris",
            statut="expédiée"
        )
        db.session.add(commande2)
        db.session.flush()
        
        lignes2 = [
            LigneCommande(
                commande_id=commande2.id,
                produit_id=produits[5].id,  # SSD
                quantite=2,
                prix_unitaire=produits[5].prix
            ),
        ]
        db.session.add_all(lignes2)
        produits[5].quantite_stock -= 2
        
        commande3 = Commande(
            utilisateur_id=client2.id,
            adresse_livraison="8 Avenue des Champs-Élysées, 75008 Paris",
            statut="en_attente"
        )
        db.session.add(commande3)
        db.session.flush()
        
        lignes3 = [
            LigneCommande(
                commande_id=commande3.id,
                produit_id=produits[0].id,  # PC Portable
                quantite=1,
                prix_unitaire=produits[0].prix
            ),
            LigneCommande(
                commande_id=commande3.id,
                produit_id=produits[3].id,  # Écran
                quantite=1,
                prix_unitaire=produits[3].prix
            ),
            LigneCommande(
                commande_id=commande3.id,
                produit_id=produits[4].id,  # Casque
                quantite=1,
                prix_unitaire=produits[4].prix
            ),
        ]
        db.session.add_all(lignes3)
        produits[0].quantite_stock -= 1
        produits[3].quantite_stock -= 1
        produits[4].quantite_stock -= 1
        
        db.session.commit()
        
        print("✓ 3 commandes de test créées")
        print("\n✅ Base de données initialisée avec succès !")
        print(f"\n📁 Fichier : {Path(__file__).parent / 'digimarket.db'}")


if __name__ == "__main__":
    init_database()
