# Projet Django API REST sécurisée

## Description
Ce projet implémente une API REST sécurisée avec Django, Django REST Framework et JWT, pensée pour être consommée par une application front-end.

## Fonctionnalités
- Inscription et gestion du profil utilisateur
- Authentification JWT avec access/refresh token
- Gestion des produits avec CRUD
- Permissions par propriétaire
- Validation des données côté API
- CORS activé pour les appels depuis le front-end

## Installation
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Base URL API
Par défaut, l’API est disponible sur :
- http://127.0.0.1:8000

## Documentation orientée front-end

### 1. Authentification
Le front-end peut utiliser les endpoints suivants.

#### Inscription
- Method: POST
- URL: /api/auth/register/
- Body:
```json
{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "motdepasse123"
}
```

#### Connexion
- Method: POST
- URL: /api/auth/token/
- Body:
```json
{
  "email": "john@example.com",
  "password": "motdepasse123"
}
```

Réponse attendue :
```json
{
  "access": "<token>",
  "refresh": "<refresh_token>"
}
```

#### Rafraîchir le token
- Method: POST
- URL: /api/auth/token/refresh/
- Body:
```json
{
  "refresh": "<refresh_token>"
}
```

#### Profil utilisateur
- Method: GET / PATCH / DELETE
- URL: /api/auth/profile/
- Header obligatoire :
```http
Authorization: Bearer <access_token>
```

### 2. Produits

#### Lister les produits
- Method: GET
- URL: /api/products/
- Accès : public

#### Créer un produit
- Method: POST
- URL: /api/products/
- Header obligatoire :
```http
Authorization: Bearer <access_token>
Content-Type: multipart/form-data
```
- Body (form-data) :
```
name: "Nom du produit"
description: "Description du produit"
price: 25.5
quantity: 10
image: [fichier image]
```
- Note : Pour l'upload d'images, utilisez `multipart/form-data` au lieu de JSON

#### Voir un produit
- Method: GET
- URL: /api/products/<id>/

#### Modifier un produit
- Method: PATCH
- URL: /api/products/<id>/
- Header obligatoire :
```http
Authorization: Bearer <access_token>
```
- Seul le propriétaire peut modifier ou supprimer un produit.

#### Supprimer un produit
- Method: DELETE
- URL: /api/products/<id>/
- Header obligatoire :
```http
Authorization: Bearer <access_token>
```

### 3. Exemple d’intégration front-end avec fetch
```javascript
async function login(email, password) {
  const response = await fetch("http://127.0.0.1:8000/api/auth/token/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password })
  });

  const data = await response.json();
  localStorage.setItem("access_token", data.access);
  localStorage.setItem("refresh_token", data.refresh);
  return data;
}

async function getProducts() {
  const token = localStorage.getItem("access_token");

  const response = await fetch("http://127.0.0.1:8000/api/products/", {
    headers: {
      "Authorization": `Bearer ${token}`
    }
  });

  return response.json();
}
```

### 4. Notes importantes
- Les routes de produits sont publiques en lecture et protégées en écriture.
- Le champ d’email est utilisé comme identifiant de connexion.
- En développement, les appels CORS sont autorisés.

## Endpoints principaux
- POST /api/auth/register/
- POST /api/auth/token/
- POST /api/auth/token/refresh/
- GET/PATCH/DELETE /api/auth/profile/
- GET/POST /api/products/
- GET/PATCH/DELETE /api/products/<id>/
