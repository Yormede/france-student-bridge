<p align="center">
  <img src="https://img.shields.io/badge/status-operational-brightgreen?style=for-the-badge" />
  <img src="https://img.shields.io/badge/models-13%2F13-brightgreen?style=for-the-badge" />
  <img src="https://img.shields.io/badge/python-3.8%2B-yellow?style=for-the-badge&logo=python" />
  <img src="https://img.shields.io/badge/platform-Win%20%7C%20Linux%20%7C%20Mac-purple?style=for-the-badge" />
  <img src="https://img.shields.io/badge/license-MIT-green?style=for-the-badge" />
</p>

<p align="center">
  <h1 align="center">France Student AI Bridge</h1>
  <p align="center"><i>Transform your favorite AI harness into a multi-model powerhouse —<br>powered by France Student's free chatbot API.</i></p>
</p>

---

## C'est quoi France Student ?

**[France Student](https://ia.francestudent.org)** est un chatbot IA en ligne gratuit propose par l'association **France Student**. Il donne acces a **13 agents d'IA** actifs — GPT, Claude et Gemini — via une interface web, sans abonnement payant.

> **Pour s'inscrire** : va sur [ia.francestudent.org](https://ia.francestudent.org) → clique sur "Se connecter" → connecte-toi avec ton compte France Student (gratuit).

---

## C'est quoi ce projet ?

Ce **Bridge Service** est un serveur local qui fait le pont entre ton **harness IA prefere** (OpenCode, Pi, Codex, OpenGravity, Cursor...) et le chatbot France Student. Il expose une API REST propre qui traduit tes requetes en appels vers France Student, et te renvoie les reponses — texte, code, raisonnement, images generees — dans un format standard.

> **En clair** : ton harness peut maintenant parler aux 13 agents actuels, envoyer des images pour analyse et generer des images, gratuitement, sans quitter ton terminal.

---

## Modeles disponibles (testes le 23/09/2026)

| Statut | Modele OpenAI | Nom France Student | Fournisseur | Agent ID |
|--------|---------------|--------------------|-------------|----------|
| Operationnel | `gpt-5.6-sol` | `gpt-5.6-sol` | OpenAI | `64` |
| Operationnel | `gpt-5.6-terra` | `gpt-5.6-terra` | OpenAI | `66` |
| Operationnel | `claude-haiku-4-5` | `claude-haiku-4-5` | Anthropic | `51` |
| Operationnel | `claude-sonnet-5` | `claude-sonnet-5` | Anthropic | `63` |
| Operationnel | `claude-opus-5` | `claude-opus-5` | Anthropic | `102` |
| Operationnel | `gpt-5.6-luna` | `gpt-5.6-luna` | OpenAI | `65` |
| Operationnel | `gpt-6-sol` | `GPT 6 Sol` | OpenAI | `-1001` |
| Operationnel | `gpt-6-luna` | `GPT 6 Luna` | OpenAI | `-1002` |
| Operationnel | `claude-opus-5-5` | `Claude 5.5` | Anthropic | `-2001` |
| Operationnel | `gemini-pro-agent` | `Gemini 3.1 Pro` | Google | `-3001` |
| Operationnel | `gemini-3.8-flash-high` | `Gemini 3.8 Flash High` | Google | `-3002` |
| Operationnel | `gemini-3.7-flash-high` | `Gemini 3.7 Flash High` | Google | `-3003` |
| Operationnel | `gemini-3.6-flash-high` | `Gemini 3.6 Flash High` | Google | `-3004` |

Le statut resulte d'un appel chat reel par agent le 23/09/2026. Les 13 reponses ont termine par `completed`; aucun `503` ni agent inactif n'a ete observe pendant ce test.

### Alias compatibles

- `/v1/models` utilise le champ `model` comme ID canonique et expose aussi `fs_agent_id`, `fs_name`, `status` et `aliases`.
- Les anciens alias `gpt-5.5`, `gpt-5.4`, `gpt-5.4-mini`, `gpt-5.4-nano`, `claude-sonnet-4-6` et `claude-opus-4-8` restent acceptes mais sont deprecies. Ils routent vers l'agent actuel le plus proche.
- Les noms d'affichage France Student (`GPT 6 Sol`, `Claude 5.5`, etc.) et les IDs numeriques restent aussi acceptes.
- Les anciens modeles sans equivalent actif (`DeepSeek-V3.2`, `Mistral-Large-3`, `Kimi-K2.5`, `gpt-oss-120b`, `FW-GLM-5`) ne sont plus resolves.

### Audit de l'API France Student — 23/09/2026

- `POST /user/login` avec `{email, password}` fonctionne toujours et renvoie `token`. La persistance locale du token dans `store.json` est confirmee.
- `GET /chats/agents?include-disabled=...` garde sa signature. La structure des agents conserve `id`, `name`, `description`, `model`, `modelProvider`, `isActive` et `isDefault`, et ajoute `namespace`.
- `POST /chats` utilise toujours `ChatCreateDto` : `agentId`, `initialContent`, `images` (UUID), `files`, `enableWebSearch`, `projectId`. `POST /chats/{chatId}` utilise `MessageDto` et accepte desormais aussi `agentId`.
- La persistance des sessions fonctionne : `GET /chats` puis `GET /chats/{chatId}` renvoient l'historique complet. La suppression amont reste `DELETE /chats/{chatId}`; le bridge conserve son raccourci `DELETE /chat/{id}/delete`.
- Le flux SSE garde `response.created`, les deltas texte, `response.completed` et le terminal `completed`. France Student emet aussi desormais `stream.open`, `response.in_progress`, `response.content_part.*`, `response.image_generation_call.*` et `response.output_item.*`. Le parser actuel les absorbe sans les transformer en texte.
- La reconnexion utilise `GET /chats/{chatId}/stream` avec `Last-Event-ID` et/ou `last_event_id`; les IDs SSE sont des entiers incrementaux.
- `/files/upload` est le chemin d'upload utilisable pour les images et pieces jointes et renvoie `uuid`, `pathname`, `contentType`, `url`. `/filesv2` existe dans OpenAPI mais renvoie actuellement `403` avec le feature flag `2026_06_storage` absent; le bridge ne l'utilise donc plus.
- France Student n'expose pas `/images/generations`. La generation est portee par `image_generation_call` dans un chat, avec sortie finale `tool-imageGeneration` et recuperation via `/chats/{chatId}/messages/{messageId}/images/{imageId}`.

---

## Tutoriel debutant (zero code)

Tu n'as jamais touche a un terminal ? Pas de panique. Suis ces etapes dans l'ordre.

### Etape 1 — Installer Python

**Windows** : va sur [python.org](https://www.python.org/downloads/), telecharge la derniere version, lance l'installeur, et **coche la case "Add Python to PATH"** avant de cliquer Installer.

**Mac** : ouvre le Terminal (Cmd+Espace → taper "Terminal") et colle :
```bash
brew install python3
```

**Linux** : Python est deja installe. Ouvre juste ton terminal.

> Pour verifier que Python est installe : tape `python --version` dans le terminal. Tu dois voir `Python 3.x.x`.

### Etape 2 — Telecharger le projet

Clique sur le bouton vert **"Code"** en haut de cette page, puis **"Download ZIP"**.

Extrais le fichier ZIP dans un dossier (par exemple `Bureau/bridge-service`).

> Alternative : dans un terminal, tape :
> ```bash
> git clone https://github.com/Yormede/france-student-bridge.git
> cd france-student-bridge
> ```

### Etape 3 — Installer les dependances

Ouvre un terminal (ou PowerShell sur Windows) **dans le dossier du projet** :

```bash
pip install -r requirements.txt
```

Tu vas voir des lignes defiler. Attends que ca finisse.

### Etape 4 — Configurer ton compte

Recupere ton email et ton mot de passe France Student (ceux avec lesquels tu te connectes sur le site).

**Sur Windows (PowerShell) :**
```powershell
$env:FS_EMAIL="ton.email@exemple.com"
$env:FS_PASSWORD="ton_mot_de_passe"
```

**Sur Mac / Linux :**
```bash
export FS_EMAIL="ton.email@exemple.com"
export FS_PASSWORD="ton_mot_de_passe"
```

> Ces infos restent sur ton ordinateur. Personne d'autre ne les voit.

### Etape 5 — Lancer le service

**Windows** : double-clique sur `run.bat`

**Mac / Linux** : dans le terminal, tape :
```bash
./run.sh
```

Tu devrais voir :
```
Bridge Service demarre sur http://0.0.0.0:8765
```

**Laisse cette fenetre ouverte.** Le service tourne en arriere-plan. Pour l'arreter, fais `Ctrl+C`.

### Etape 6 — Tester que ca marche

Ouvre un **deuxieme terminal** (ne ferme pas le premier) et tape :

```bash
curl http://localhost:8765/health
```

Si tu vois `{"status":"ok","authenticated":true}` → tout fonctionne.

### Etape 7 — Envoyer ton premier message

```bash
curl -X POST http://localhost:8765/chat/completions ^
  -H "Content-Type: application/json" ^
  -d "{\"message\":\"Explique-moi le big bang en 2 phrases\",\"model\":\"gpt-5.6-sol\",\"stream\":false}"
```

> Sur Mac/Linux, remplace `^` par `\` a la fin de chaque ligne.

Tu recevras une reponse du modele choisi.

---

## Guide utilisateur avance (pour les devs)

### Installation rapide

```bash
git clone https://github.com/Yormede/france-student-bridge.git
cd france-student-bridge
pip install -r requirements.txt
```

### Lancement

```bash
# Linux / macOS
FS_EMAIL="ton@email.com" FS_PASSWORD="tonmdp" ./run.sh

# Windows
$env:FS_EMAIL="ton@email.com"; $env:FS_PASSWORD="tonmdp"; python bridge_server.py
```

### Utilisation API

```bash
# Lister les modeles au format OpenAI
curl http://localhost:8765/v1/models

# Chat OpenAI, reponse JSON
curl -X POST http://localhost:8765/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"gpt-5.6-sol","messages":[{"role":"user","content":"Ecris quick sort en Python"}],"stream":false}'

# Chat OpenAI en streaming SSE
curl -N -X POST http://localhost:8765/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"claude-opus-5","messages":[{"role":"user","content":"Compte de 1 a 10"}],"stream":true}'

# Vision: image_url accepte une URL http(s) ou une data URL base64
curl -X POST http://localhost:8765/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"gpt-5.6-sol","messages":[{"role":"user","content":[{"type":"text","text":"Decris cette image"},{"type":"image_url","image_url":{"url":"data:image/png;base64,VOTRE_BASE64"}}]}],"stream":false}'

# Generer une image et recevoir une URL locale
curl -X POST http://localhost:8765/v1/images/generations \
  -H "Content-Type: application/json" \
  -d '{"model":"gpt-image-1","prompt":"Un cercle rouge centre sur fond blanc","n":1,"size":"1024x1024","response_format":"url"}'

# Uploader un fichier et recuperer son UUID France Student
curl -X POST http://localhost:8765/upload \
  -F "file=@mon_image.png"
```

### Tous les endpoints

| Methode | Endpoint | Description |
|---------|----------|-------------|
| `GET` | `/health` | Etat du service + auth |
| `GET` | `/models` | Modeles disponibles |
| `GET` | `/v1/models` | Catalogue et alias au format OpenAI |
| `POST` | `/auth/login` | Authentification manuelle |
| `GET` | `/auth/status` | Verifier l'auth |
| `POST` | `/chat/completions` | **Chat principal** (streaming ou JSON) |
| `POST` | `/v1/chat/completions` | Chat OpenAI multimodal + tools |
| `POST` | `/v1/images/generations` | Generation d'images par delegation |
| `POST` | `/chat/{id}/message` | Message dans un chat existant |
| `GET` | `/chat/{id}` | Historique d'un chat |
| `GET` | `/chats` | Liste des chats |
| `DELETE` | `/chat/{id}/delete` | Supprimer un chat |
| `GET` | `/chat/{id}/usage` | Consommation tokens |
| `POST` | `/upload` | Uploader fichier/image |
| `GET` | `/images/{filename}` | Servir image generee |

### Format de reponse

```json
{
  "chatId": "uuid",
  "messageId": "uuid",
  "model": "gpt-5.6-sol",
  "modelProvider": "anthropic",
  "content": {
    "text": "Le big bang est la theorie...",
    "reasoning": "Je vais expliquer simplement...",
    "codeBlocks": [{"language": "python", "code": "def quicksort..."}],
    "javascriptBlocks": [],
    "functionCalls": [],
    "webSearchCalls": []
  },
  "downloadedImages": [
    {
      "filename": "chat_msg_img_20260706_171635.png",
      "localPath": "/home/user/.../image.png",
      "downloadUrl": "http://localhost:8765/images/chat_msg_img_20260706_171635.png",
      "sizeBytes": 948005
    }
  ],
  "tokenUsage": {
    "promptTokenCount": 100,
    "candidatesTokenCount": 200,
    "totalTokenCount": 300,
    "reasoningTokenCount": 50
  },
  "isFinished": true,
  "finishedReason": "completed"
}
```

---

## Guide pour les IA / Harness

Tu es une IA (OpenCode, Claude Code, Pi, Codex, Cursor...) et tu veux utiliser ce bridge ? Voici comment.

### Connexion au bridge

Le bridge expose une API HTTP locale. Pas besoin de SDK, juste `fetch()` ou `curl`.

```python
# Exemple Python pour ton harness
import requests

def chat(message, model="gpt-5.6-sol", stream=False):
    """Appelle France Student via le bridge local."""
    r = requests.post(
        "http://localhost:8765/v1/chat/completions",
        json={
            "model": model,
            "messages": [{"role": "user", "content": message}],
            "stream": stream,
        },
    )
    r.raise_for_status()
    return r.json()

# Utilisation
reponse = chat("Explique le paradoxe de Fermi en 3 phrases", model="claude-opus-5")
print(reponse["choices"][0]["message"]["content"])
print(f"Modele utilise: {reponse['model']}")
print(f"Tokens: {reponse['usage']['total_tokens']}")
```

```javascript
// Exemple JavaScript
async function chat(message, model = "gpt-5.6-sol", stream = false) {
  const res = await fetch("http://localhost:8765/v1/chat/completions", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      model,
      messages: [{ role: "user", content: message }],
      stream
    })
  });
  return res.json();
}
```

### Architecture cible

```
[Harnass IA (Pi/Codex/OpenCode)]
          |
          v
  [Bridge Service :8765]  ←  Ce projet
          |
          v
  [api.francestudent.org]  ←  Backend France Student
          |
          v
  [GPT | Claude | Gemini]
```

### Parametres de `/chat/completions`

| Parametre | Type | Defaut | Description |
|-----------|------|--------|-------------|
| `message` | string | requis | Le prompt a envoyer |
| `agentId` | int | auto | ID France Student (`64`/`gpt-5.6-sol` par defaut) |
| `model` | string | - | Nom du modele (alternative a `agentId`) |
| `stream` | bool | true | `true`=SSE streaming, `false`=JSON |
| `images` | array | [] | UUIDs d'images uploadees |
| `files` | array | [] | IDs de fichiers uploades |
| `enableWebSearch` | bool | false | Activer la recherche web |

Pour `/v1/chat/completions`, utilise le format standard `model` + `messages`. Les parties `image_url` sont reelles : chaque URL ou data URL est telechargee, puis envoyee via `/files/upload` dans le champ `images` de France Student. Le texte reste intact et aucun placeholder `[IMAGE]` n'est substitue.

### Generation d'images

`POST /v1/images/generations` delegue chaque image au outil `image-generation` de France Student (`image_generation_call`), puis :

1. recupere l'UUID de l'image finale ;
2. la telecharge dans `storage/images/` ;
3. renvoie `http://localhost:8765/images/<fichier>.png` avec `response_format=url` ;
4. ou renvoie son contenu encode avec `response_format=b64_json`.

`model=dall-e-3`, `dall-e-2`, `gpt-image-1` et `gpt-image-1-mini` sont des alias de delegation. Le modele agent reel est configure par `FS_IMAGE_MODEL`/`FS_IMAGE_AGENT_ID` (`gpt-5.6-sol`/`64` par defaut). `n` est limite a 8. Les champs `size` et `quality` sont ajoutes a la consigne : France Student ne garantit pas une dimension ou une qualite de sortie exactement identiques au format OpenAI.

### Detection d'erreurs

Si `finishedReason` vaut `"error"`, le champ `errorMessage` contient le detail. Cela arrive souvent quand le modele est overload (503) ou indisponible.

```python
reponse = chat("Hello", model="gpt-5.6-sol")
if reponse["finishedReason"] == "error":
    print(f"Erreur: {reponse['errorMessage']}")
    # Reessaie avec un autre modele
    reponse = chat("Hello", model="claude-sonnet-5")
```

### Validation automatisee

```bash
# Tests unitaires locaux
python -m unittest discover -s tests -v

# Validation live complete: auth, modeles, chat streaming/non-streaming,
# vision URL/base64, generation et fichier local
python scripts/validate_bridge.py

# Ou valider un bridge deja lance
python scripts/validate_bridge.py --base-url http://localhost:8765
```

---

## Architecture du projet

```
bridge-service/
├── bridge_server.py     # Serveur Flask — point d'entree
├── auth.py              # Login, token, refresh automatique
├── api_client.py        # Client HTTP pour l'API France Student
├── sse_parser.py        # Parsing du flux SSE temps reel
├── image_handler.py     # Vision upload + stockage des images generees
├── model_catalog.py     # Catalogue OpenAI + alias de modeles
├── config/config.py     # Configuration centralisee
├── scripts/validate_bridge.py
├── tests/               # Tests unitaires
├── storage/images/      # Dossier de stockage des images
├── requirements.txt     # httpx, flask, aiofiles
├── run.sh               # Lancement Linux/Mac
├── run.bat              # Lancement Windows
└── .gitignore           # Protege les donnees sensibles
```

---

## Securite

Aucune donnee ne quitte ton ordinateur en dehors des appels vers France Student :

- Les credentials (`FS_EMAIL`, `FS_PASSWORD`) passent par **variables d'environnement** uniquement
- Le token API est stocke dans `store.json` (dans `.gitignore`, jamais commite)
- Le dossier `storage/images/` est exclu du repo
- Toute connexion vers France Student se fait en HTTPS
- Les images entrantes sont limitees par `MAX_UPLOAD_BYTES` et `MAX_IMAGE_DOWNLOAD_BYTES`

---

## Avertissement

> Ce projet est un **reverse-engineering** du frontend web de France Student. Il peut cesser de fonctionner a tout moment si France Student modifie son API, son authentification, ou ses endpoints.
>
> Ce projet n'est **pas affilie a France Student**. C'est un outil communautaire open-source. Utilise-le de facon raisonnable — ne spamme pas l'API, ne contourne pas les limites de rate limiting.
>
> Si le bridge ne fonctionne plus, ouvre une **issue** sur ce repo, on corrigera.

---

## Licence

MIT — fais-en ce que tu veux. Un petit mot sur le repo fait toujours plaisir.

<p align="center">
  <br>
  <b>Si ce projet t'est utile, laisse une etoile sur GitHub.</b>
  <br>
  <a href="https://github.com/Yormede/france-student-bridge">
    <img src="https://img.shields.io/github/stars/Yormede/france-student-bridge?style=social" />
  </a>
</p>
