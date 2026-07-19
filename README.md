# SMS Notifications API

API REST pour envoyer des SMS et notifications push a vos clients. Build avec **Python**, **FastAPI** et **SQLite**.

---

## Fonctionnalites

- Gestion complete des clients (CRUD + import en masse)
- Envoi de SMS individuels ou en masse
- Filtre par tags (ex: envoyer uniquement aux clients "vip")
- 3 providers SMS : **Twilio**, **Free Mobile**, **Console** (test)
- Envoi asynchrone (l'API ne bloque pas pendant l'envoi)
- Historique complet des messages avec statuts
- Statistiques d'envoi
- Documentation Swagger automatique
- Securite par cle API

---

## Installation

### 1. Cloner le projet

```bash
git clone https://github.com/hichamab-boop/sms-notifications-api.git
cd sms-notifications-api
```

### 2. Creer un environnement virtuel

```bash
python -m venv venv
```

**Windows :**
```bash
venv\Scripts\activate
```

**Mac/Linux :**
```bash
source venv/bin/activate
```

### 3. Installer les dependances

```bash
pip install -r requirements.txt
```

### 4. Configurer l'environnement

Copiez le fichier d'exemple et editez-le :

```bash
copy .env.example .env
```

Ouvrez le fichier `.env` avec un editeur de texte et configurez :

```env
# La cle API protege vos requetes (changez-la !)
API_KEY=mon-cle-securisee-2024

# Provider SMS : "console" | "twilio" | "freemobile"
SMS_PROVIDER=console
```

### 5. Lancer le serveur

```bash
python -m uvicorn app.main:app --reload --port 8000
```

Ou double-cliquez sur **`run.bat`** (Windows).

### 6. Ouvrir l'API

- **Documentation Swagger** : http://localhost:8000/docs
- **Documentation ReDoc** : http://localhost:8000/redoc
- **Page d'accueil** : http://localhost:8000

---

## Configuration des providers SMS

### Option 1 : Console (pour tester)

Aucune configuration necessaire. Les SMS sont affiches dans le terminal au lieu d'etre envoyes.

```env
SMS_PROVIDER=console
```

### Option 2 : Twilio (recommande pour la production)

1. Creer un compte sur [twilio.com](https://www.twilio.com/try-twilio)
2. Recuperer vos identifiants dans le [Console Twilio](https://console.twilio.com)
3. Acheter un numero de telephone Twilio

```env
SMS_PROVIDER=twilio
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890
```

### Option 3 : Free Mobile (gratuit)

1. Avoir un abonnement Free Mobile avec l'option SMS
2. Activer l'API SMS sur [mobile.free.fr](https://mobile.free.fr)
3. Recuperer votre identifiant et mot de passe

```env
SMS_PROVIDER=freemobile
FREEMOBILE_USER=0612345678
FREEMOBILE_PASS=votre_mot_de_passe_sms
```

> **Note :** Free Mobile envoie uniquement a votre propre numero Free.

---

## Utilisation de l'API

Dans toutes les requetes, ajoutez le header :

```
X-API-Key: votre-cle-api
```

### Gestion des clients

#### Ajouter un client

```bash
curl -X POST http://localhost:8000/api/clients/ \
  -H "X-API-Key: mon-cle-securisee-2024" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Jean Dupont",
    "phone": "+33612345678",
    "tags": "vip,premium"
  }'
```

**Reponse :**
```json
{
  "id": 1,
  "name": "Jean Dupont",
  "phone": "+33612345678",
  "tags": "vip,premium",
  "active": true,
  "created_at": "2024-01-15 10:30:00"
}
```

#### Lister tous les clients

```bash
curl http://localhost:8000/api/clients/ \
  -H "X-API-Key: mon-cle-securisee-2024"
```

#### Filtrer par tag

```bash
curl "http://localhost:8000/api/clients/?tag=vip" \
  -H "X-API-Key: mon-cle-securisee-2024"
```

#### Modifier un client

```bash
curl -X PUT http://localhost:8000/api/clients/1 \
  -H "X-API-Key: mon-cle-securisee-2024" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Jean-Pierre Dupont",
    "tags": "vip,premium,nouveau"
  }'
```

#### Supprimer un client

```bash
curl -X DELETE http://localhost:8000/api/clients/1 \
  -H "X-API-Key: mon-cle-securisee-2024"
```

#### Importer plusieurs clients

```bash
curl -X POST http://localhost:8000/api/clients/import \
  -H "X-API-Key: mon-cle-securisee-2024" \
  -H "Content-Type: application/json" \
  -d '[
    {"name": "Alice Martin", "phone": "+33611111111", "tags": "vip"},
    {"name": "Bob Durand", "phone": "+33622222222", "tags": "premium"},
    {"name": "Claire Leroy", "phone": "+33633333333", "tags": ""}
  ]'
```

**Reponse :**
```json
{
  "imported": 3,
  "skipped": 0,
  "total": 3
}
```

---

### Envoi de messages

#### Envoyer a tous les clients actifs

```bash
curl -X POST http://localhost:8000/api/messages/send \
  -H "X-API-Key: mon-cle-securisee-2024" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Bonjour ! Ceci est un test de notification SMS."
  }'
```

#### Envoyer a des clients specifiques (par IDs)

```bash
curl -X POST http://localhost:8000/api/messages/send \
  -H "X-API-Key: mon-cle-securisee-2024" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Offre speciale pour vous !",
    "recipient_ids": [1, 2, 3]
  }'
```

#### Envoyer aux clients avec un tag

```bash
curl -X POST http://localhost:8000/api/messages/send \
  -H "X-API-Key: mon-cle-securisee-2024" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Promo exclusive pour nos clients VIP !",
    "tags": "vip"
  }'
```

#### Envoyer directement a des numeros (bulk)

```bash
curl -X POST http://localhost:8000/api/messages/bulk \
  -H "X-API-Key: mon-cle-securisee-2024" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Notification importante",
    "phones": ["+33612345678", "+33698765432", "+33611111111"]
  }'
```

---

### Historique et statistiques

#### Voir l'historique des messages

```bash
curl http://localhost:8000/api/messages/ \
  -H "X-API-Key: mon-cle-securisee-2024"
```

#### Voir les details d'un message

```bash
curl http://localhost:8000/api/messages/1 \
  -H "X-API-Key: mon-cle-securisee-2024"
```

#### Voir les destinataires d'un message

```bash
curl http://localhost:8000/api/messages/1/recipients \
  -H "X-API-Key: mon-cle-securisee-2024"
```

#### Voir les statistiques

```bash
curl http://localhost:8000/api/messages/stats/overview \
  -H "X-API-Key: mon-cle-securisee-2024"
```

**Reponse :**
```json
{
  "total_clients": 25,
  "total_messages": 10,
  "total_sms_sent": 150,
  "failed_messages": 2
}
```

---

## Utilisation avec Python

```python
import httpx

API_URL = "http://localhost:8000"
API_KEY = "mon-cle-securisee-2024"
headers = {"X-API-Key": API_KEY}

# Ajouter un client
response = httpx.post(f"{API_URL}/api/clients/", json={
    "name": "Jean Dupont",
    "phone": "+33612345678",
    "tags": "vip"
}, headers=headers)
print(response.json())

# Envoyer un SMS
response = httpx.post(f"{API_URL}/api/messages/send", json={
    "content": "Bonjour Jean, votre commande est prete !",
    "recipient_ids": [1]
}, headers=headers)
print(response.json())

# Envoyer a tous les clients VIP
response = httpx.post(f"{API_URL}/api/messages/send", json={
    "content": "Offre exclusive VIP : -30% sur toute la boutique !",
    "tags": "vip"
}, headers=headers)
print(response.json())
```

---

## Utilisation avec JavaScript (fetch)

```javascript
const API_URL = "http://localhost:8000";
const API_KEY = "mon-cle-securisee-2024";

const headers = {
  "X-API-Key": API_KEY,
  "Content-Type": "application/json"
};

// Ajouter un client
const addClient = async () => {
  const response = await fetch(`${API_URL}/api/clients/`, {
    method: "POST",
    headers,
    body: JSON.stringify({
      name: "Jean Dupont",
      phone: "+33612345678",
      tags: "vip"
    })
  });
  return response.json();
};

// Envoyer un SMS
const sendSMS = async () => {
  const response = await fetch(`${API_URL}/api/messages/send`, {
    method: "POST",
    headers,
    body: JSON.stringify({
      content: "Bonjour ! Votre commande est prete.",
      tags: "vip"
    })
  });
  return response.json();
};
```

---

## Structure du projet

```
sms-notifications-api/
├── app/
│   ├── main.py              # Point d'entree FastAPI
│   ├── config.py            # Configuration (lit le fichier .env)
│   ├── models/
│   │   ├── database.py      # SQLite - tables clients, messages
│   │   └── schemas.py       # Modeles Pydantic (validation)
│   ├── routes/
│   │   ├── clients.py       # CRUD clients
│   │   └── messages.py      # Envoi de messages
│   └── services/
│       └── sms_service.py   # Providers SMS (Twilio, Free, Console)
├── .env.example             # Modele de configuration
├── .gitignore               # Fichiers ignores par git
├── requirements.txt         # Dependances Python
├── run.bat                  # Script de lancement (Windows)
└── README.md                # Ce fichier
```

---

## Base de donnees

SQLite automatiquement cree au premier lancement (`sms_notifications.db`).

### Tables

| Table | Description |
|-------|-------------|
| `clients` | Nom, telephone, tags, statut actif/inactif |
| `messages` | Contenu du message, statut, nombre de destinataires |
| `message_recipients` | Lien entre message et client, statut d'envoi par destinataire |

---

## Securite

- **Cle API** : Toutes les routes `/api/*` necessitent le header `X-API-Key`
- **CORS** : Configure pour accepter les requetes depuis n'importe quel domaine (a restreindre en production)
- **Fichier .env** : Ne jamais le commit sur Git (deja ignore dans `.gitignore`)

---

## Deploiement en production

### Avec Gunicorn (Linux/Mac)

```bash
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

### Avec Docker

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
docker build -t sms-api .
docker run -d -p 8000:8000 --env-file .env sms-api
```

---

## Depannage

| Erreur | Solution |
|--------|----------|
| `ModuleNotFoundError: No module named 'app'` | Lancez la commande depuis le dossier du projet |
| `Cl API invalide` | Verifiez le header `X-API-Key` et le fichier `.env` |
| `Aucun destinataire trouve` | Ajoutez des clients avant d'envoyer |
| Port 8000 deja utilise | Changez de port : `--port 8001` |

---

## Licence

MIT
