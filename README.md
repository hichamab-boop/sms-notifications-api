# SMS Notifications API

API REST pour envoyer des SMS et notifications a vos clients. Build avec **Python**, **FastAPI** et **SQLite**. Optimisee pour le **Niger** (Moov, Airtel, Orange) et usage international.

---

## Fonctionnalites

- Gestion complete des clients (CRUD + import en masse)
- Envoi de SMS individuels ou en masse
- Filtre par tags (ex: envoyer uniquement aux clients "vip")
- 6 providers SMS : **Moov Niger**, **Airtel Niger**, **Orange Niger**, **Twilio**, **Android Gateway**, **Console** (test)
- Endpoint `/api/send` compatible avec les SaaS (Bearer token)
- Envoi asynchrone (l'API ne bloque pas pendant l'envoi)
- Historique complet des messages avec statuts
- Statistiques d'envoi
- Documentation Swagger automatique
- Securite par cle API + Bearer token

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

```bash
copy .env.example .env
```

Ouvrez le fichier `.env` et configurez votre provider.

### 5. Lancer le serveur

```bash
python -m uvicorn app.main:app --reload --port 8000
```

Ou double-cliquez sur **`run.bat`** (Windows).

### 6. Ouvrir l'API

- **Documentation Swagger** : http://localhost:8000/docs
- **Documentation ReDoc** : http://localhost:8000/redoc

---

## Configuration des providers SMS

### Option 1 : Console (pour tester)

Aucune configuration necessaire. Les SMS sont affiches dans le terminal.

```env
SMS_PROVIDER=console
```

### Option 2 : Moov Africa Niger

1. Contacter Moov Niger pour acceder a l'API SMS
2. Recuperer votre cle API et URL

```env
SMS_PROVIDER=moov_niger
MOOV_NIGER_API_URL=https://api.sms.moov.ne/sms/send
MOOV_NIGER_API_KEY=votre_cle_api_moov
MOOV_NIGER_SENDER=MonSaaS
```

### Option 3 : Airtel Niger

1. Contacter Airtel Niger pour acceder a l'API SMS
2. Recuperer votre cle API

```env
SMS_PROVIDER=airtel_niger
AIRTEL_NIGER_API_URL=https://api.airtel.ne/sms/send
AIRTEL_NIGER_API_KEY=votre_cle_api_airtel
AIRTEL_NIGER_SENDER=MonSaaS
```

### Option 4 : Orange Niger

1. Creer un compte sur [developer.orange.com](https://developer.orange.com)
2. Creer une application et activer l'API SMS
3. Recuperer les identifiants

```env
SMS_PROVIDER=orange_niger
ORANGE_NIGER_API_URL=https://api.orange.com/sms/ne/v1/send
ORANGE_NIGER_CLIENT_ID=votre_client_id
ORANGE_NIGER_CLIENT_SECRET=votre_client_secret
ORANGE_NIGER_SENDER=MonSaaS
```

### Option 5 : Android Gateway (phone physique)

1. Installer l'application **SMS Gateway** sur un Android
2. Lancer l'app et noter l'URL IP locale
3. Configurer la cle API dans l'app

```env
SMS_PROVIDER=android_gateway
ANDROID_GATEWAY_URL=http://192.168.1.100:8080
ANDROID_GATEWAY_KEY=votre_cle_gateway
```

### Option 6 : Twilio

1. Creer un compte sur [twilio.com](https://www.twilio.com/try-twilio)
2. Acheter un numero de telephone

```env
SMS_PROVIDER=twilio
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890
```

---

## Utilisation de l'API

### Authentification

**Routes `/api/clients/*` et `/api/messages/*` :** Header `X-API-Key`

**Route `/api/send` :** Header `Authorization: Bearer <TOKEN>`

---

### Envoyer un SMS directement (compatible SaaS)

```bash
curl -X POST http://localhost:8000/api/send \
  -H "Authorization: Bearer mon-api-key-securise-2024" \
  -H "Content-Type: application/json" \
  -d '{
    "to": "+22712345678",
    "text": "Bonjour, votre commande est prete !"
  }'
```

**Reponse :**
```json
{
  "success": true,
  "message_id": 1,
  "provider_id": "moov-12345",
  "status": "sent"
}
```

### Gestion des clients

#### Ajouter un client (Niger)

```bash
curl -X POST http://localhost:8000/api/clients/ \
  -H "X-API-Key: mon-api-key-securise-2024" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Amadou Boubacar",
    "phone": "+22712345678",
    "tags": "vip,niamey"
  }'
```

#### Lister tous les clients

```bash
curl http://localhost:8000/api/clients/ \
  -H "X-API-Key: mon-api-key-securise-2024"
```

#### Filtrer par tag

```bash
curl "http://localhost:8000/api/clients/?tag=vip" \
  -H "X-API-Key: mon-api-key-securise-2024"
```

#### Modifier un client

```bash
curl -X PUT http://localhost:8000/api/clients/1 \
  -H "X-API-Key: mon-api-key-securise-2024" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Amadou Boubacar",
    "tags": "vip,premium,niamey"
  }'
```

#### Supprimer un client

```bash
curl -X DELETE http://localhost:8000/api/clients/1 \
  -H "X-API-Key: mon-api-key-securise-2024"
```

#### Importer plusieurs clients

```bash
curl -X POST http://localhost:8000/api/clients/import \
  -H "X-API-Key: mon-api-key-securise-2024" \
  -H "Content-Type: application/json" \
  -d '[
    {"name": "Amadou Boubacar", "phone": "+22712345678", "tags": "vip"},
    {"name": "Fatima Abdou", "phone": "+22787654321", "tags": "premium"},
    {"name": "Ibrahim Mahamadou", "phone": "+22790123456", "tags": ""}
  ]'
```

---

### Envoi de messages

#### Envoyer a tous les clients actifs

```bash
curl -X POST http://localhost:8000/api/messages/send \
  -H "X-API-Key: mon-api-key-securise-2024" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Promo : -20% sur toute la boutique aujourd hui !"
  }'
```

#### Envoyer a des clients specifiques (par IDs)

```bash
curl -X POST http://localhost:8000/api/messages/send \
  -H "X-API-Key: mon-api-key-securise-2024" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Offre speciale pour vous !",
    "recipient_ids": [1, 2, 3]
  }'
```

#### Envoyer aux clients avec un tag

```bash
curl -X POST http://localhost:8000/api/messages/send \
  -H "X-API-Key: mon-api-key-securise-2024" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Promo VIP : -30% exclusif !",
    "tags": "vip"
  }'
```

#### Envoyer directement a des numeros (bulk)

```bash
curl -X POST http://localhost:8000/api/messages/bulk \
  -H "X-API-Key: mon-api-key-securise-2024" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Notification importante",
    "phones": ["+22712345678", "+22787654321", "+22790123456"]
  }'
```

---

### Historique et statistiques

#### Voir l'historique

```bash
curl http://localhost:8000/api/messages/ \
  -H "X-API-Key: mon-api-key-securise-2024"
```

#### Voir les statistiques

```bash
curl http://localhost:8000/api/messages/stats/overview \
  -H "X-API-Key: mon-api-key-securise-2024"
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

## Integration dans votre SaaS

### Variables d'environnement (cote serveur)

```env
SMS_API_URL=https://mon-api-sms.up.railway.app
SMS_API_TOKEN=mon-api-key-securise-2024
```

### Route securisee (server.ts / Express)

```typescript
import axios from 'axios';

app.post("/api/sms/send", async (req, res) => {
  try {
    const { phone, message } = req.body;
    
    const response = await axios.post(
      `${process.env.SMS_API_URL}/api/send`,
      { to: phone, text: message },
      {
        headers: {
          'Authorization': `Bearer ${process.env.SMS_API_TOKEN}`,
          'Content-Type': 'application/json'
        }
      }
    );

    res.json({ success: true, data: response.data });
  } catch (error: any) {
    console.error("Erreur SMS :", error.message);
    res.status(500).json({ error: "Impossible d'envoyer le SMS" });
  }
});
```

### Cote frontend (JavaScript)

```javascript
const sendSMS = async (phone, message) => {
  const response = await fetch("https://mon-saas.com/api/sms/send", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ phone, message })
  });
  return response.json();
};

// Utilisation
sendSMS("+22712345678", "Votre commande est prete !");
```

---

## Utilisation avec Python

```python
import httpx

API_URL = "https://mon-api-sms.up.railway.app"
API_KEY = "mon-api-key-securise-2024"

# Envoyer un SMS directement
response = httpx.post(f"{API_URL}/api/send", 
    json={"to": "+22712345678", "text": "Bonjour !"},
    headers={"Authorization": f"Bearer {API_KEY}"}
)
print(response.json())

# Ajouter un client
response = httpx.post(f"{API_URL}/api/clients/", 
    json={"name": "Amadou", "phone": "+22712345678", "tags": "vip"},
    headers={"X-API-Key": API_KEY}
)
print(response.json())
```

---

## Utilisation avec JavaScript (fetch)

```javascript
const API_URL = "https://mon-api-sms.up.railway.app";
const API_KEY = "mon-api-key-securise-2024";

// Envoyer un SMS
const sendSMS = async () => {
  const response = await fetch(`${API_URL}/api/send`, {
    method: "POST",
    headers: {
      "Authorization": `Bearer ${API_KEY}`,
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      to: "+22712345678",
      text: "Votre commande est prete !"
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
│   │   ├── messages.py      # Envoi de messages (batch)
│   │   └── sms_direct.py    # Endpoint /api/send (compatible SaaS)
│   └── services/
│       └── sms_service.py   # Providers SMS (Niger + International)
├── .env.example             # Modele de configuration
├── .gitignore               # Fichiers ignores par git
├── Dockerfile               # Image Docker
├── docker-compose.yml       # Lancement Docker
├── requirements.txt         # Dependances Python
├── run.bat                  # Script de lancement (Windows)
└── README.md                # Ce fichier
```

---

## Providers SMS disponibles

| Provider | Variable | Niger | International | Prix |
|----------|----------|-------|---------------|------|
| **Moov Africa Niger** | `moov_niger` | ✅ | ❌ | Payant |
| **Airtel Niger** | `airtel_niger` | ✅ | ❌ | Payant |
| **Orange Niger** | `orange_niger` | ✅ | ❌ | Payant |
| **Twilio** | `twilio` | ✅ | ✅ | Payant |
| **Android Gateway** | `android_gateway` | ✅ | ✅ | Gratuit |
| **Console** | `console` | - | - | Gratuit (test) |

---

## Base de donnees

SQLite automatiquement cree au premier lancement (`sms_notifications.db`).

| Table | Description |
|-------|-------------|
| `clients` | Nom, telephone (+227...), tags, statut actif/inactif |
| `messages` | Contenu du message, statut, nombre de destinataires |
| `message_recipients` | Lien entre message et client, statut d'envoi |

---

## Securite

- **Cle API** : Routes `/api/clients/*` et `/api/messages/*` necessitent `X-API-Key`
- **Bearer token** : Route `/api/send` necessite `Authorization: Bearer <TOKEN>`
- **CORS** : Configure pour accepter les requetes depuis n'importe quel domaine
- **Fichier .env** : Ne jamais le commit sur Git (deja ignore)

---

## Deploiement

### Docker (recommande)

```bash
docker-compose up -d
```

### Gunicorn (Linux/Mac)

```bash
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

### Railway / Render

1. Push le code sur GitHub
2. Creer un service sur [railway.app](https://railway.app) ou [render.com](https://render.com)
3. Connecter le repo GitHub
4. Ajouter les variables d'environnement (.env)
5. Deployer

---

## Depannage

| Erreur | Solution |
|--------|----------|
| `ModuleNotFoundError: No module named 'app'` | Lancez depuis le dossier du projet |
| `Cle API invalide` | Verifiez le header `X-API-Key` ou `Authorization: Bearer` |
| `Aucun destinataire trouve` | Ajoutez des clients avant d'envoyer |
| Port 8000 deja utilise | Changez de port : `--port 8001` |
| SMS non recu (Niger) | Verifiez que le provider est configure dans `.env` |

---

## Licence

MIT
