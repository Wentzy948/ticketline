# 🎟️ TicketLine – Système réparti de vente de tickets

> **Devoir de Systèmes Répartis** – Remise le **17 novembre 2025**

Projet réalisé dans le cadre du cours de **Systèmes Répartis**.  
Implémente un système distribué de vente de tickets basé sur **l’architecture MVC** et un modèle **client–serveur réparti**.

---

## 📌 Description

- **Vue (Client)** : Interface web permettant de consulter les événements, choisir une agence, acheter un ticket et afficher le reçu (QR code).
- **Contrôleur** : API REST Flask gérant la logique métier (disponibilité, achat, synchronisation avec le serveur central).
- **Modèle** : Base de données répartie :
  - **Serveur central** (`ticketline_central`) : événements, quotas globaux.
  - **Agence locale** (`ticketline_agence1`) : ventes, cache local.

---

## ✅ Fonctionnalités

- Consultation des événements disponibles
- Achat de tickets via API REST
- Gestion des quotas distribués
- Génération de ticket électronique (QR code en base64)
- Synchronisation en temps réel des stocks
- Journalisation des transactions

---

## 🛠️ Technologies

- **Backend** : Python + Flask
- **Base de données** : PostgreSQL
- **Frontend** : HTML5, CSS, JavaScript
- **Dépendances** : `flask`, `psycopg2-binary`, `qrcode[pil]`

---

## 🚀 Installation

1. **Créer les bases dans pgAdmin** :
   - `ticketline_central` + table `events`
   - `ticketline_agence1` + table `sales`  
   *(Scripts SQL fournis dans le code source)*

2. **Configurer l’environnement** :
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   pip install flask psycopg2-binary qrcode[pil]