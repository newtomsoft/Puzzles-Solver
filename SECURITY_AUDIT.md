# Analyse de sécurité — PuzzleSolver

**Date :** 24 octobre 2026
**Commit analysé :** `81c2b872ba29cdedcd42620b8ad8f38b531f56be` (branche `development`)
**Périmètre :** code Python (`Api/`, `Run/`, `GridProviders/`, `GridPlayers/`, `PuzzleSolver/`, `Utils/`), extensions navigateur (`BrowserExtension/`, `ChromeExtension/`), workflows GitHub Actions, dépendances Python et npm, configuration de sécurité du dépôt.
**Méthode :** revue statique du code, recherche de motifs sensibles, audit des dépendances (API OSV, `npm audit`), lecture de l'historique Git. Aucun test d'exploitation dynamique n'a été réalisé.

---

## 1. Synthèse exécutive

L'application est un solveur de puzzles local, composé d'un backend Flask, d'un automate de navigateur Playwright (rebrowser-playwright) et de deux extensions navigateur. Le modèle de menace principal est celui d'un **outil local manipulant des sessions authentifiées (LinkedIn, YouTube) et naviguant sur des sites tiers**.

Les points les plus préoccupants sont :

1. **Le serveur Flask est lancé en mode debug sur `0.0.0.0`** (`Api/app.py:144`), ce qui expose le débogueur interactif Werkzeug au réseau et peut mener à une exécution de code à distance si le PIN du débogueur est compromis ou deviné.
2. **L'API n'a ni authentification, ni limitation de taille, ni limitation de débit**, avec un **CORS ouvert à toutes les origines** (`CORS(app)`). N'importe quel site web visité par l'utilisateur peut déclencher des calculs de solveur coûteux sur `localhost:5000` (déni de service), et lire les réponses.
3. **Le navigateur Playwright est lancé avec `--no-sandbox`**, l'isolation de site désactivée, la protection contre les requêtes vers le réseau privé désactivée, et un profil persistant pouvant contenir des cookies de session LinkedIn.
4. **La validation des URLs est faite par des regex permissives** (`https://.*\.puzzle-sudoku\.com`) qui acceptent des URLs de la forme `https://attaquant.example/?x=.puzzle-sudoku.com`. La GUI et la console passent ensuite l'URL brute à `page.goto()`, ce qui permet une navigation arbitraire du navigateur authentifié (SSRF / open navigation).
5. **Des secrets sont stockés en clair** (mot de passe LinkedIn, refresh token OAuth YouTube, champs `email`/`password` dans un INI versionné) et le fichier INI est **embarqué dans les binaires PyInstaller** publiés par la CI.

### Tableau récapitulatif

| ID | Sévérité | Vulnérabilité | Emplacement principal |
|----|----------|---------------|-----------------------|
| S-01 | **Critique** | Débogueur Flask exposé sur toutes les interfaces | `Api/app.py:144` |
| S-02 | **Élevé** | API non authentifiée, CORS `*`, aucune limite → DoS piloté par le web | `Api/app.py:17,73-141` |
| S-03 | **Élevé** | Navigateur Playwright affaibli (`--no-sandbox`, isolation désactivée) + profil authentifié | `GridProviders/PlaywrightGridProvider.py:96-132` |
| S-04 | **Élevé** | Validation d'URL par regex permissive → navigation arbitraire / SSRF | `Run/GameRegistry.py:29`, `Run/GameComponentFactory.py:18`, `Run/Games/SudokuConfig.py:14` |
| S-05 | **Moyen** | Secrets en clair et embarqués dans les artefacts de release | `Run/UploadToLinkedin.py:38`, `Run/UploadToYoutube.py:200`, `GridProviders/ScrapingGridProvider.ini:5-6`, `PuzzleGUI.spec:42` |
| S-06 | **Moyen** | Dépendances vulnérables, non verrouillées, lock incohérent | `requirements.txt`, `uv.lock` |
| S-07 | **Moyen** | Fuite d'informations internes via erreurs et tracebacks | `Api/app.py:91-93,119,137-141` |
| S-08 | **Moyen** | Chaîne CI/CD : actions non épinglées, workflow tiers `@main` avec `contents: write` | `.github/workflows/*` |
| S-09 | **Moyen** | Extensions tierces vendues et chargées dans un profil authentifié | `GridProviders/Browsers/Chromium/extensions/*` |
| S-10 | Faible | `sys.path` basé sur le répertoire courant | `Api/app.py:6` |
| S-11 | Faible | `requests.get()` sans timeout ni liste d'hôtes autorisés | `GridProviders/PlaySumplete/PlaySumpleteGridProvider.py:11` |
| S-12 | Faible | Désérialisation `pickle` non signée | `PuzzleSolver/Puzzles/NumberChain/NumberChainGenerator.py:189,210` |
| S-13 | Faible | Extension : `<all_urls>`, DOM complet vers `localhost` en HTTP, injection de script inline | `BrowserExtension/manifest.chrome.json:16-38`, `.../content.ts:32-38` |
| S-14 | Faible | Artefacts de build et binaires tiers versionnés sans intégrité | `ChromeExtension/dist/`, `BrowserExtension/libs/` |
| S-15 | Faible | Enregistrement vidéo par défaut de sessions authentifiées | `GridProviders/PlaywrightGridProvider.py:91-93` |
| S-16 | Faible | `SECURITY.md` factice et versions supportées incohérentes | `SECURITY.md:5-13` |
| S-17 | Info | Hygiène des dépendances (paquets inutiles, BOM, outils de dev en runtime) | `requirements.txt` |

---

## 2. Détail des vulnérabilités

### S-01 — Débogueur Flask exposé sur `0.0.0.0` (Critique)

**Constat.** Le point d'entrée de l'API lance Flask en mode debug et écoute sur toutes les interfaces :

```python
# Api/app.py:143-144
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
```

Le script `package.json` (`"api": "python Api/app.py"`) utilise précisément ce mode.

**Impact.**
- Le serveur de développement Flask/Werkzeug n'est pas conçu pour la production.
- En debug, toute exception non gérée déclenche la **console interactive Werkzeug**. L'accès à cette console permet l'exécution de code Python arbitraire si le PIN est obtenu (divulgation, prédiction dans certains environnements conteneurisés, absence de protection réseau).
- Les pages d'erreur exposent les chemins de fichiers, le code source, les variables locales et parfois des secrets d'environnement.
- L'écoute sur `0.0.0.0` expose le service au réseau local, aux autres conteneurs et à tout port forwarding accidentel.

**Recommandation.**
```python
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
```
En production locale, utiliser un serveur WSGI (Waitress sous Windows, Gunicorn sous Linux) lié à la boucle locale, par exemple :
```bash
waitress-serve --listen=127.0.0.1:5000 Api.app:app
```
Ne jamais exposer le port 5000 au-delà de `127.0.0.1` ; si un accès distant est nécessaire, passer par un reverse proxy TLS avec authentification et désactiver totalement le débogueur.

---

### S-02 — API non authentifiée, CORS ouvert, sans limites (Élevé)

**Constat.**
```python
# Api/app.py:16-17
app = Flask(__name__)
CORS(app)   # Access-Control-Allow-Origin: *
```
L'endpoint `POST /api/solve` (`Api/app.py:71-141`) :
- n'exige aucun jeton ni authentification ;
- accepte un JSON arbitraire (`request.json`) sans `MAX_CONTENT_LENGTH` ;
- accepte un `html` arbitraire et le fait parser par BeautifulSoup (`Api/app.py:82-93`) ;
- construit une `Grid` à partir d'une matrice arbitraire (`Api/app.py:104-117`) sans contrôle de dimensions ;
- exécute le solveur de façon synchrone, sans timeout (`Api/app.py:121-125`).

`GridBase.__init__` (`PuzzleSolver/Board/GridBase.py:21-25`) ne valide ni la forme rectangulaire ni la taille maximale.

**Scénario d'attaque.**
1. L'utilisateur visite un site malveillant pendant que l'API tourne.
2. Le site envoie un `POST` vers `http://127.0.0.1:5000/api/solve` avec une grille énorme ou un puzzle exponentiel.
3. Le CORS `*` autorise la lecture de la réponse ; aucune authentification n'empêche l'appel.
4. Le solveur consomme CPU et RAM jusqu'à épuisement (le serveur Flask de développement est multi-threadé, donc plusieurs requêtes suffisent).

Même sans exfiltration de données, l'impact est un déni de service local et un épuisement de ressources. La lecture des réponses permet aussi à un site de confirmer la présence et le comportement de l'API.

**Recommandations.**
- Lier Flask à `127.0.0.1` (voir S-01).
- Restreindre le CORS aux origines réellement utilisées : l'extension (`chrome-extension://<id>`) et, si nécessaire, les domaines de puzzles supportés.
- Ajouter un jeton partagé vérifié avant chaque requête `/api/*`.
- Ajouter `MAX_CONTENT_LENGTH` et une validation stricte des dimensions de grille.
- Ajouter une limitation de débit et un timeout d'exécution du solveur.

```python
import os
from flask import abort, request

app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024
API_TOKEN = os.environ["PUZZLE_API_TOKEN"]

@app.before_request
def require_api_token():
    if request.path.startswith("/api/"):
        if request.headers.get("X-API-Token") != API_TOKEN:
            abort(401)
```

```python
MAX_ROWS = MAX_COLS = 100

def validate_grid(matrix):
    if not isinstance(matrix, list) or not 0 < len(matrix) <= MAX_ROWS:
        raise ValueError("invalid grid height")
    width = len(matrix[0])
    if not 0 < width <= MAX_COLS:
        raise ValueError("invalid grid width")
    if any(not isinstance(row, list) or len(row) != width for row in matrix):
        raise ValueError("ragged grid")
```

Le solveur doit être exécuté dans un processus séparé avec timeout (par exemple `concurrent.futures.ProcessPoolExecutor` + `future.result(timeout=…)`), afin qu'un calcul pathologique ne bloque pas le serveur.

---

### S-03 — Navigateur Playwright affaibli avec profil authentifié (Élevé)

**Constat.** Les arguments Chromium suivants sont activés :

```python
# GridProviders/PlaywrightGridProvider.py:96-124
"--no-sandbox",
"--disable-setuid-sandbox",
"--disable-features=IsolateOrigins,site-per-process",
"--disable-features=BlockInsecurePrivateNetworkRequests",
"--password-store=basic",
"--disable-client-side-phishing-detection",
"--disable-popup-blocking",
"--safebrowsing-disable-auto-update",
```

Le contexte est **persistant** (`launch_persistent_context`, `user_data_path = Browsers/Chromium/user`) et sert à se connecter à des sites réels (LinkedIn, YouTube). Un script d'initialisation masque aussi `navigator.webdriver` (`PlaywrightGridProvider.py:139-148`).

**Impact.**
- `--no-sandbox` supprime le bac à sable du renderer : une vulnérabilité du moteur Chromium déclenchée par une page visitée peut aboutir à une compromission de l'hôte.
- La désactivation de `IsolateOrigins,site-per-process` supprime l'isolation entre sites, ce qui facilite les attaques de type Spectre et la fuite de données inter-origines.
- `BlockInsecurePrivateNetworkRequests` désactivé permet à une page publique de scanner/attaquer le réseau privé (routeur, services locaux, métadonnées cloud).
- `--password-store=basic` stocke les mots de passe sans chiffrement par le trousseau de l'OS.
- Ces réglages sont combinés à un profil qui peut contenir des **cookies de session LinkedIn** et à des extensions tierces (S-09).

**Recommandations.**
- Retirer `--no-sandbox` et `--disable-setuid-sandbox`. Si le contournement est indispensable en conteneur, exécuter le conteneur en utilisateur non privilégié, avec `--cap-drop ALL`, `no-new-privileges`, un profil seccomp, un système de fichiers en lecture seule et une liste blanche de sortie réseau.
- Retirer `--disable-features=IsolateOrigins,site-per-process` et `BlockInsecurePrivateNetworkRequests`.
- Remplacer `--password-store=basic` par le trousseau natif, ou ne jamais enregistrer de mot de passe dans ce profil.
- Utiliser un profil dédié par service et par identité ; ne jamais utiliser un compte personnel.
- Bloquer les navigations `file://`, `data:` et les téléchargements via `page.route()`.
- Ne pas charger d'extensions non vérifiées (voir S-09).
- Vérifier les conditions d'utilisation des sites automatisés (LinkedIn interdit l'automatisation non autorisée).

---

### S-04 — Validation d'URL par regex permissive → navigation arbitraire / SSRF (Élevé)

**Constat.** L'enregistrement des jeux associe des regex à des fournisseurs, puis `GameRegistry.get_components_for_url` applique `re.match` sur l'URL complète :

```python
# Run/GameRegistry.py:26-31
url = cls.normalize_url(url.strip())
for pattern, components in cls._registry.items():
    if re.match(pattern, url):
        return components
```

Exemples de motifs :
```python
# Run/Games/SudokuConfig.py:13-17
r"https://.*\.puzzle-sudoku\.com"
# Run/Games/SudokuConfig.py:25-29
r"https://.*gridpuzzle\.com/.*sudoku"
```

Or `.*` accepte les `/` et les `?`. Une URL comme
`https://attaquant.example/?x=.puzzle-sudoku.com`
ou `https://attaquant.example/gridpuzzle.com/sudoku`
correspond au motif. Le fournisseur sélectionné est ensuite instancié et l'URL brute est passée à `get_grid(url)` :

```python
# Run/GameComponentFactory.py:13-18
url = GameRegistry.normalize_url(url.strip())
game_class, grid_provider_class, player_class = self._url_matcher.get_components_for_url(url)
grid_provider = grid_provider_class()
game_data, browser_context, playwright = await grid_provider.get_grid(url)
```

Les fournisseurs Playwright exécutent `await page.goto(url)` sur cette URL. La GUI (`Run/PuzzleGUI.py:63-72`) et la console (`Run/PuzzleMainConsole.py:26-30`) acceptent une URL saisie par l'utilisateur.

**Impact.**
- Un lien piégé collé dans la GUI/console ouvre le site de l'attaquant dans un navigateur authentifié, avec les réglages affaiblis de S-03.
- Le fournisseur `PlaySumpleteGridProvider` fait en plus un `requests.get(source)` côté serveur (`GridProviders/PlaySumplete/PlaySumpleteGridProvider.py:11`), ce qui constitue un SSRF si ce chemin est un jour exposé par l'API.
- Le nom d'hôte n'est jamais validé : usurpation, IDN, redirections, `userinfo` (`https://puzzle-sudoku.com@evil.example`) ne sont pas traités.

**Recommandation.** Remplacer la validation par une analyse structurelle de l'URL et une liste blanche d'hôtes par fournisseur :

```python
from urllib.parse import urlsplit

ALLOWED_HOSTS = {
    "www.puzzle-sudoku.com",
    "puzzle-sudoku.com",
    "www.gridpuzzle.com",
    # ...
}

def validate_url(raw: str) -> str:
    u = urlsplit(raw)
    if u.scheme != "https":
        raise ValueError("https required")
    if u.username or u.password or u.port not in (None, 443):
        raise ValueError("userinfo/port not allowed")
    if u.hostname not in ALLOWED_HOSTS:
        raise ValueError("host not allowed")
    return raw
```

Pour tout accès serveur (comme `requests.get`), ajouter :
- `timeout=(3.05, 10)` et `allow_redirects=False` (ou revalider chaque redirection) ;
- `raise_for_status()` et une limite de taille de réponse ;
- un rejet des IP privées, loopback, link-local, réservées et des métadonnées cloud (`169.254.169.254`) après résolution DNS, avec protection contre le DNS rebinding (épinglage de l'IP ou proxy de sortie).

---

### S-05 — Secrets en clair et embarqués dans les artefacts (Moyen)

**Constats.**
1. **Mot de passe LinkedIn en clair** :
   ```python
   # Run/UploadToLinkedin.py:35-40
   data = {"email": email, "password": password}
   with open(CREDENTIALS_FILE, 'w') as f:
       json.dump(data, f)
   ```
   Aucun `chmod` n'est appliqué : le fichier est créé avec le umask par défaut (souvent `0644`, lisible par tous les utilisateurs locaux).
2. **Refresh token OAuth YouTube + client_secret en clair** :
   ```python
   # Run/UploadToYoutube.py:190-202
   data = {'token': ..., 'refresh_token': ..., 'client_secret': ...}
   with open(CREDENTIALS_FILE, 'w') as f:
       json.dump(data, f)
   ```
3. **Champs d'identifiants dans un fichier versionné** :
   ```ini
   # GridProviders/ScrapingGridProvider.ini:5-6
   email =
   password =
   ```
   Le fichier est suivi par Git. Le `.gitignore` ignore `*.ini`, mais ce fichier ayant été ajouté avant la règle reste suivi : si un développeur y saisit ses identifiants, `git status` les proposera au commit.
4. **Embarquement dans les binaires** :
   ```python
   # PuzzleGUI.spec:41-44
   datas = [
       ('GridProviders/ScrapingGridProvider.ini', 'GridProviders'),
       ...
   ]
   ```
   Les workflows `build_release.yml` publient ces binaires en release GitHub. Un build local effectué avec un INI renseigné embarquerait les identifiants dans l'artefact distribué.
5. **Profil navigateur** : `GridProviders/Browsers/Chromium/user` contient les cookies de session des sites visités. Il est ignoré par Git, mais reste en clair sur le disque, avec `--password-store=basic`.
6. **Vidéos** : `videos/` peut contenir des captures de sessions authentifiées (voir S-15).

**Recommandations.**
- Ne jamais stocker de mot de passe LinkedIn : utiliser une session navigateur dédiée ou une authentification déléguée. À défaut, utiliser le trousseau de l'OS (`keyring`) et un compte dédié.
- Pour YouTube, stocker le refresh token dans le trousseau ou un coffre (Windows Credential Manager, libsecret, 1Password CLI) et restreindre les permissions du fichier :
  ```python
  import os
  fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
  with os.fdopen(fd, "w") as f:
      json.dump(data, f)
  ```
- Supprimer `email`/`password` du fichier INI suivi et le remplacer par des variables d'environnement (`PUZZLE_EMAIL`, `PUZZLE_PASSWORD`) lues à l'exécution.
- Retirer `ScrapingGridProvider.ini` des `datas` PyInstaller, ou le remplacer par un fichier modèle sans secrets (`ScrapingGridProvider.ini.example`).
- Utiliser un profil navigateur chiffré (BitLocker/FileVault/LUKS) et un utilisateur OS dédié.
- Ajouter une détection de secrets dans la CI (Gitleaks/TruffleHog) et activer la protection push de GitHub.
- En cas de fuite avérée, révoquer immédiatement le refresh token et changer le mot de passe.

**Point positif :** aucune clé en dur (AWS, Google, GitHub, clé privée) n'a été trouvée dans les fichiers suivis ni dans l'historique lors des recherches manuelles. Les fichiers `client_secrets.json`, `youtube_credentials.json` et `linkedin_credentials.json` sont bien dans `.gitignore`.

---

### S-06 — Dépendances vulnérables et non verrouillées (Moyen)

#### Audits réalisés

**Python (OSV).** Les versions plancher déclarées dans `requirements.txt` présentent les avis suivants :

| Paquet | Version plancher | Avis | Version corrigée |
|--------|------------------|------|------------------|
| `requests` | 2.32.3 (`~=2.32.3`) | CVE-2024-47081 — fuite d'identifiants `.netrc` via URL malveillante | 2.32.4 |
| `requests` | 2.32.3 (`~=2.32.3`) | CVE-2026-25645 — réutilisation de fichier temporaire insecure dans `extract_zipped_paths()` | 2.33.0 |
| `flask-cors` | 5.0.1 (`>=5.0.1`) | CVE-2024-6839, CVE-2024-6844, CVE-2024-6866 — correspondance CORS/regex incorrecte | 6.0.0 |
| `Flask` | 3.1.1 (`~=3.1.1`) | CVE-2026-27205 — absence de `Vary: Cookie` (faible) | 3.1.3 |
| `setuptools` | 80.9.0 (`>=80.9.0`) | CVE-2026-59890 — contournement d'exclusion `MANIFEST.in` (moyen) ; GHSA-xmj3-9gf7-h52w — évasion de chemin Windows (faible) | 83.0.0 / 84.1.0 |

**Nuance importante :** comme les versions ne sont pas verrouillées, une installation fraîche récupère généralement la dernière version compatible et corrige certains de ces avis. Mais :
- `requests~=2.32.3` **interdit** la 2.33.0, donc CVE-2026-25645 reste inaccessible à une mise à jour corrective ;
- rien ne garantit la version réellement installée sur un poste ou dans un ancien environnement ;
- les builds ne sont pas reproductibles.

**npm (`npm audit`).** Toutes les vulnérabilités détectées sont dans des dépendances de **développement** ; `npm audit --omit=dev` retourne 0 vulnérabilité pour les deux extensions. Elles restent pertinentes pour la chaîne de build :

| Projet | Paquet | Sévérité | Correctif |
|--------|--------|----------|-----------|
| BrowserExtension | `handlebars` | **critique** (≤ 4.7.9) | disponible |
| BrowserExtension | `js-yaml` | élevée | disponible |
| BrowserExtension | `minimatch` | élevée | disponible |
| BrowserExtension | `brace-expansion` | élevée | disponible |
| BrowserExtension | `browserslist` | élevée | disponible |
| BrowserExtension | `ajv`, `@humanfs/node`, `baseline-browser-mapping` | moyenne | disponible |
| BrowserExtension | `@babel/core` | faible | disponible |
| ChromeExtension | `fast-uri` | élevée | disponible |

#### Incohérence du lock Python

- `pyproject.toml` ne déclare que 5 dépendances (`ortools`, `numpy`, `bitarray`, `rebrowser-playwright`, `configparser`).
- `uv.lock` ne contient que **16 paquets** et ne couvre pas les dépendances réellement utilisées par l'API et les providers : `Flask`, `flask-cors`, `requests`, `beautifulsoup4`/`bs4`, `z3-solver`, `PySCIPOpt`, `moviepy`, `tqdm`, `puzzlekit`, `parameterized`.
- Le README d'exécution demande `pip install -r requirements.txt`, mais `requirements.txt` n'a ni versions exactes ni hashes.
- `pip install .` (via `pyproject.toml`) produirait une installation incomplète pour l'API et une partie des solveurs.

#### Hygiène des dépendances

- `utils~=1.0.2` : paquet générique « grab-bag » qui n'est importé nulle part dans le code ; surface d'attaque inutile.
- `bs4~=0.0.2` : paquet factice qui ne sert qu'à installer `beautifulsoup4` ; à supprimer.
- `configparser~=7.2.0` : backport inutile en Python ≥ 3.12 (le module est dans la bibliothèque standard) ; `configparser` est déjà importé depuis la stdlib.
- `setuptools` n'est pas une dépendance d'exécution.
- `ruff` et `pytest` sont dans les dépendances de production au lieu d'un extra `dev`.
- Le fichier `requirements.txt` commence par un BOM UTF-8 (`\ufeff` en ligne 1), à nettoyer.
- Aucun hash SHA-256, aucune contrainte de version exacte, aucun fichier `constraints.txt`.

**Recommandations.**
```bash
uv pip compile requirements.txt --generate-hashes -o requirements.lock
pip install --require-hashes -r requirements.lock
```
- Aligner `pyproject.toml` sur les dépendances réelles (ou supprimer `uv.lock` s'il n'est pas utilisé), et générer un lock unique pour l'application.
- Mettre à jour : `Flask>=3.1.3`, `flask-cors>=6.0.0`, `requests>=2.33.0` (ou 2.34.2), `setuptools>=84.2.1` (ou le retirer), `beautifulsoup4>=4.15.0`.
- Exécuter `npm audit fix` dans les deux extensions et mettre à jour les lockfiles.
- Ajouter `pip-audit`, `npm audit --omit=dev`, Dependabot (pip, npm, github-actions) et CodeQL dans la CI.
- Activer les alertes Dependabot et le scan de secrets dans les paramètres GitHub (les API correspondantes ont renvoyé 403 avec le jeton d'intégration utilisé pour cet audit ; à vérifier manuellement dans l'UI).

---

### S-07 — Fuite d'informations via erreurs et tracebacks (Moyen)

**Constat.**
```python
# Api/app.py:90-93
except (ValueError, NotImplementedError) as e:
    return jsonify({"error": f"Failed to extract grid from HTML: {str(e)}"}), 400
except Exception as e:
    return jsonify({"error": f"Error during Python extraction: {str(e)}"}), 500
```
```python
# Api/app.py:137-141
except Exception as e:
    print(f"Error solving puzzle: {e}")
    import traceback
    traceback.print_exc()
    return jsonify({"error": str(e)}), 500
```

**Impact.** Les messages d'exception peuvent révéler des chemins absolus, des noms de classes, des URLs internes, des paramètres de configuration, voire des secrets présents dans l'environnement. Combiné à S-01, cela alimente le débogueur et facilite la reconnaissance.

**Recommandation.**
```python
import uuid

@app.errorhandler(Exception)
def handle_unexpected(e):
    request_id = uuid.uuid4().hex
    app.logger.exception("unhandled error request_id=%s", request_id)
    return jsonify({"error": "internal error", "request_id": request_id}), 500
```
Journaliser les détails côté serveur uniquement, avec un identifiant de corrélation renvoyé au client. Ne jamais renvoyer `str(e)` ni de traceback.

---

### S-08 — Chaîne CI/CD perfectible (Moyen)

**Constats.**
- **Actions épinglées par tag mobile** : `actions/checkout@v4` (`tests.yml:18`, `build_release.yml:18`), `actions/checkout@v3` (`qodana_code_quality.yml:22`), `actions/setup-python@v5`, `actions/cache@v4`, `JetBrains/qodana-action@v2025.2`, `softprops/action-gh-release@v2`. Un tag peut être déplacé si le dépôt de l'action est compromis.
- **Workflow tiers sur une branche mobile avec permission d'écriture** :
  ```yaml
  # .github/workflows/junie.yml:4-19
  permissions:
    contents: write
  ...
  uses: jetbrains-junie/junie-workflows/.github/workflows/ej-issue.yml@main
  ```
- **Qodana sur `pull_request` avec `contents: write` et checkout du SHA de la PR** (`qodana_code_quality.yml:17-31`). Pour une PR provenant d'une branche interne, le jeton dispose de droits d'écriture ; l'action tierce s'exécute sur du code non fusionné.
- **Absence de bloc `permissions:`** dans `tests.yml` et `lint.yml` : les permissions du `GITHUB_TOKEN` dépendent des réglages du dépôt et peuvent être plus larges que nécessaire.
- **Artefacts de release** : `build_release.yml` exécute `pyinstaller` sur le dépôt puis publie avec `contents: write`. Cela combine S-05 (INI embarqué) et le risque de compromission de la chaîne de build.
- `integration_tests.yml` utilise `continue-on-error: true` au niveau du job et de l'étape : les échecs ne bloquent pas la fusion.

**Recommandations.**
- Déclarer `permissions: contents: read` au niveau du workflow, puis élever les droits uniquement dans le job qui en a besoin.
- Épingler chaque action à un **SHA de commit complet** (et non à un tag), avec un commentaire de version.
- Remplacer `jetbrains-junie/junie-workflows@main` par un SHA/tag immuable, après revue ; restreindre `contents: write` au strict nécessaire.
- Pour Qodana : `contents: read`, `pr-mode: true`, pas de secret exposé aux PR de forks.
- Ajouter `persist-credentials: false` aux checkouts des jobs qui ne poussent pas.
- Signer les artefacts (Sigstore/cosign) et publier des sommes de contrôle.
- Activer la protection de branche, les revues obligatoires et l'analyse CodeQL.

---

### S-09 — Extensions tierces vendues et chargées dans un profil authentifié (Moyen)

**Constat.**
- `GridProviders/Browsers/Chromium/extensions/` contient **237 fichiers suivis**, dont :
  - `NoScript` 13.5.2 (~3,2 Mo), sous **GPLv3**, avec les permissions `debugger`, `tabs`, `scripting`, `webRequest`, `declarativeNetRequest`, `dns` et `host_permissions: <all_urls>` ;
  - `Consent-O-Matic` 1.1.3 (~300 Ko), avec `host_permissions: <all_urls>` et un content script sur toutes les URLs.
- `extensions-crx/` contient en plus les CRX Web Store (~1,1 Mo).
- La configuration versionnée charge `Consent-O-Matic` (le chemin `uBlock-Origin-Lite` est absent) :
  ```ini
  extensions_path = Browsers/Chromium/extensions/uBlock-Origin-Lite,Browsers/Chromium/extensions/Consent-O-Matic
  ```
- Ces extensions s'exécutent dans le même profil que les sessions LinkedIn/YouTube, avec accès à toutes les pages.

**Impact.**
- Une extension compromise ou malveillante avec `debugger` peut piloter le navigateur, lire le contenu des pages, effectuer des requêtes authentifiées et exfiltrer des données.
- L'intégrité du code vendu n'est pas vérifiée (pas de hash, pas de signature, pas de mise à jour contrôlée).
- Le code NoScript est sous GPLv3 : sa redistribution dans ce dépôt peut imposer des obligations de licence.
- Surface d'attaque et bruit de revue importants (des milliers de lignes JavaScript tierces).

**Recommandations.**
- Supprimer les extensions vendues du dépôt et les CRX ; ne pas les charger dans un profil contenant des identifiants.
- Si un bloqueur de consentement est réellement nécessaire, l'installer depuis le Chrome Web Store avec une version épinglée, vérifier le hash du CRX et documenter la provenance.
- Ne jamais charger NoScript (permission `debugger`) dans un contexte authentifié.
- Isoler les profils par service et exécuter l'automate dans un conteneur jetable.
- Vérifier la conformité des licences avant toute redistribution.

---

### S-10 — `sys.path` basé sur le répertoire courant (Faible)

**Constat.**
```python
# Api/app.py:6
sys.path.append(os.getcwd())
```
**Impact.** Si le service est lancé depuis un répertoire inscriptible par un autre utilisateur (par exemple `/tmp`), un module nommé `Run`, `PuzzleSolver` ou `Utils` peut être chargé à la place du code attendu. Le chemin étant ajouté en fin de `sys.path`, l'exploitation est limitée, mais la pratique est fragile.

**Recommandation.**
```python
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
```
Mieux : installer le projet comme paquet (`pip install -e .`) et ne pas manipuler `sys.path`.

---

### S-11 — `requests.get()` sans timeout ni liste d'hôtes (Faible)

**Constat.**
```python
# GridProviders/PlaySumplete/PlaySumpleteGridProvider.py:9-12
@staticmethod
def get_grid(source: str):
    response = requests.get(source)
    soup = BeautifulSoup(response.text, 'html.parser')
```
**Impact.** Requête sans timeout (blocage potentiel), redirections suivies sans contrôle, pas de limite de taille, pas de validation d'hôte. Si ce fournisseur est appelé avec une URL utilisateur (CLI, futur endpoint), c'est un SSRF.

**Recommandation.**
```python
response = requests.get(source, timeout=(3.05, 10), allow_redirects=False)
response.raise_for_status()
if len(response.content) > 2 * 1024 * 1024:
    raise ValueError("response too large")
```
Ajouter la validation d'URL de S-04 et le rejet des adresses privées.

---

### S-12 — Désérialisation `pickle` non signée (Faible)

**Constat.**
```python
# PuzzleSolver/Puzzles/NumberChain/NumberChainGenerator.py:186-196
with open(file_path, "rb") as file:
    existing_grids = pickle.load(file)
...
with open(file_path, "wb") as file:
    pickle.dump(existing_grids, file)
```
et ligne 210 (`extract_grid`).

**Impact.** `pickle.load` peut exécuter du code arbitraire si le fichier `number_chain_grids.bin` est remplacé ou provient d'une source non fiable. Le risque est local, mais le fichier peut être échangé entre utilisateurs ou inclus dans une archive.

**Recommandation.** Remplacer par JSON avec validation de schéma, ou signer le fichier (HMAC) et restreindre ses permissions. Ne jamais charger un pickle non fiable.

---

### S-13 — Extension navigateur : périmètre large et transport local non authentifié (Faible)

**Constats.**
- `BrowserExtension/manifest.chrome.json:16-24` injecte un content script sur `<all_urls>` ; au clic, il envoie **tout le DOM** (`document.documentElement.outerHTML`) et l'URL à l'arrière-plan (`content.ts:13-14`).
- L'arrière-plan poste vers `http://localhost:5000/api/solve` en **HTTP clair**, sans jeton (`base-puzzle-handler.ts:41-47`).
- Le manifest ne déclare pas `host_permissions` pour `localhost`/`127.0.0.1`, ce qui peut bloquer le `fetch` en MV3 (problème fonctionnel) ; l'ajout naïf de `<all_urls>` élargirait encore les droits.
- `content.ts:32-38` construit un `<script>` inline par concaténation de `rows` (non échappé) ; `path` et `blackCells` passent par `JSON.stringify`, donc l'injection directe est limitée, mais le pattern est fragile et contraire à la CSP de nombreuses pages.
- `web_accessible_resources` expose `z3-built.wasm` et `z3-built.js` à `<all_urls>`.
- `ChromeExtension` est mieux configurée (`activeTab`, `scripting`, `host_permissions: http://127.0.0.1/`), mais poste aussi vers `http://127.0.0.1:5000` et `:5001` sans authentification.

**Impact.** Confidentialité (envoi de pages complètes, potentiellement authentifiées, à un service local), surface d'attaque (content script sur tous les sites), et exécution de script inline dans le contexte de pages arbitraires. Le risque est faible car l'API est locale, mais il augmente avec S-01/S-02.

**Recommandations.**
- Restreindre `content_scripts.matches` aux domaines de puzzles réellement supportés.
- Déplacer le `fetch` dans le service worker et déclarer `host_permissions: ["http://127.0.0.1/*"]` (et `http://localhost/*` si utilisé).
- N'envoyer que la grille extraite, pas le DOM complet.
- Ajouter un jeton d'API (S-02) et utiliser HTTPS ou un socket local.
- Remplacer l'injection de script inline par `chrome.scripting.executeScript({ func, args })` ou des événements DOM ; valider `rows` comme entier.
- Restreindre `web_accessible_resources.matches` aux sites de puzzles.

---

### S-14 — Artefacts de build et binaires tiers versionnés (Faible)

**Constat.**
- `ChromeExtension/dist/background.js` (minifié) et `dist/manifest.json` sont suivis par Git.
- `BrowserExtension/libs/z3-built.js`, `z3-built.wasm`, `z3-bundle.js` sont versionnés sans hash ni métadonnées de version.
- `ChromeExtension/public/manifest.json` et `dist/manifest.json` sont actuellement identiques, mais rien ne garantit cette synchronisation.

**Impact.** Le code livré peut diverger du source sans revue, et un binaire tiers peut être remplacé sans détection. Les reviewers ne peuvent pas auditer efficacement le JavaScript minifié.

**Recommandations.**
- Ne pas versionner `dist/` ; le construire en CI et vérifier l'absence de diff (`git diff --exit-code`) ou publier un artefact signé.
- Épingler la version de z3 wasm, enregistrer son SHA-256 et sa licence, et automatiser la mise à jour.
- Ajouter une étape de vérification d'intégrité dans le build.

---

### S-15 — Enregistrement vidéo par défaut de sessions authentifiées (Faible)

**Constat.**
```python
# GridProviders/PlaywrightGridProvider.py:55
self.record_video = os.environ.get("PLAYWRIGHT_RECORD_VIDEO", "True") == "True"
# :91-93
launch_args["record_video_dir"] = "videos/"
```
**Impact.** Les vidéos peuvent contenir des données personnelles, des flux LinkedIn/YouTube, des identifiants saisis ou des informations internes. Elles sont stockées en clair et peuvent être publiées par `UploadToYoutube.py`.

**Recommandations.**
- Enregistrer uniquement sur demande explicite (valeur par défaut `False`).
- Stocker les vidéos dans un répertoire `0700`, hors du dépôt, avec suppression automatique après upload.
- Avertir l'utilisateur et permettre le masquage des zones sensibles.
- Ne jamais publier automatiquement une vidéo sans validation humaine.

---

### S-16 — Politique de sécurité factice (Faible)

**Constat.** `SECURITY.md` est un modèle non renseigné : il demande encore « Use this section to tell people… », et déclare supporter les versions `5.1.x`/`4.0.x` alors que le projet est en `1.0.0` (`pyproject.toml:7`). Aucun canal de signalement, aucun délai de réponse, aucun périmètre.

**Recommandation.** Remplacer par une politique réelle :
- versions supportées (1.x) ;
- signalement privé via GitHub Security Advisories (`/security/advisories/new`) ;
- accusé de réception sous 72 h, correctif sous 30 jours selon gravité ;
- périmètre (API, extensions, automatisation navigateur) et hors périmètre ;
- clé PGP éventuelle, safe harbor.

---

### S-17 — Hygiène des dépendances (Information)

En complément de S-06 :
- retirer `utils`, `bs4`, `configparser`, `setuptools` des dépendances d'exécution ;
- déplacer `ruff`, `pytest` et `parameterized` vers un extra `[project.optional-dependencies].dev` ;
- supprimer le BOM en tête de `requirements.txt` ;
- ajouter `pip-audit`, `bandit` (ou `ruff` avec règles `S`), `semgrep` et `gitleaks` dans la CI ;
- documenter la procédure de mise à jour et la politique de versions.

---

## 3. Points positifs

- **Aucun secret en dur** (AWS, Google, GitHub, clé privée) trouvé dans les fichiers suivis ni dans l'historique Git lors des recherches manuelles.
- Les fichiers d'identifiants (`client_secrets.json`, `youtube_credentials.json`, `linkedin_credentials.json`) et les profils navigateur sont bien dans `.gitignore`.
- **Aucun `eval`, `exec`, `os.system`, `shell=True`** dans le code Python de première partie ; pas d'extraction d'archive ni de téléchargement de fichier arbitraire.
- `ChromeExtension` utilise des permissions minimales (`activeTab`, `scripting`) et `chrome.scripting.executeScript` avec des références de fonctions, sans `innerHTML`.
- L'API vérifie qu'un motif d'URL est connu avant de résoudre (`Api/app.py:99-102`) et ne fait pas de fetch serveur dans le chemin `/api/solve` (le risque SSRF reste latent via les fournisseurs).
- Les dépendances npm de **production** des deux extensions sont propres (`npm audit --omit=dev` : 0 vulnérabilité).
- Le code se compile (`python -m py_compile Api/app.py GridProviders/PlaywrightGridProvider.py Run/GameRegistry.py` : OK) et une suite de tests existe (`Api/tests`, `Run/tests`, `PuzzleSolver/**/tests`).

---

## 4. Plan de remédiation priorisé

### Immédiat (0–7 jours)

1. **S-01** : passer `debug=False`, écouter sur `127.0.0.1`, utiliser Waitress/Gunicorn.
2. **S-02** : ajouter un jeton d'API, restreindre le CORS, `MAX_CONTENT_LENGTH`, validation des dimensions, timeout solveur.
3. **S-05** : retirer `email`/`password` de l'INI, ne plus l'embarquer dans PyInstaller, `chmod 600` sur les fichiers d'identifiants, révoquer tout secret ayant pu être exposé.
4. **S-04** : remplacer les regex par une validation `urlsplit` + liste blanche d'hôtes.
5. **S-03** : retirer `--no-sandbox`, la désactivation de l'isolation de site et de la PNA ; si conteneur, appliquer les restrictions de sécurité.

### Court terme (7–30 jours)

6. **S-06** : mettre à jour Flask, flask-cors, requests, setuptools, beautifulsoup4 ; générer un lock avec hashes ; `npm audit fix`.
7. **S-07** : erreurs génériques + identifiant de corrélation, logs serveur.
8. **S-08** : `permissions: contents: read` par défaut, épinglage des actions par SHA, sécurisation de Junie et Qodana, Dependabot/CodeQL/secret scanning.
9. **S-09** : retirer les extensions vendues et les CRX, ou les épingler/vérifier.
10. **S-13** : restreindre le content script, déplacer le fetch dans le background, jeton, ne plus envoyer le DOM complet.

### Moyen terme (30–90 jours)

11. **S-10, S-11, S-12, S-14, S-15, S-16, S-17** : durcissement du code, remplacement de pickle, nettoyage des dépendances, politique de sécurité, signature des artefacts.
12. Ajouter des tests de sécurité automatisés (SAST, SCA, secret scanning) et une revue de menace annuelle.
13. Mettre en place une politique de divulgation responsable et un canal privé.

---

## 5. Annexe — Commandes et résultats

### Recherche de motifs sensibles

```bash
grep -rniE 'api[_-]?key|secret|token|password|credential|BEGIN (RSA |EC |OPENSSH )?PRIVATE' \
  --include=*.py --include=*.ts --include=*.js --include=*.json --include=*.yml .
```
Résultat : uniquement des références à des variables d'environnement/secrets GitHub, des champs de configuration vides et des noms de fichiers d'identifiants ; aucun secret en dur.

### Audit Python (OSV)

- `uv.lock` : 16 paquets interrogés, 0 vulnérabilité connue.
- Versions plancher de `requirements.txt` : avis listés en S-06.

### Audit npm

```bash
cd ChromeExtension && npm audit
cd BrowserExtension && npm audit
```
- ChromeExtension : 1 faible, 1 moyenne, 1 élevée (toutes en dev), 0 critique.
- BrowserExtension : 1 faible, 3 moyennes, 4 élevées, 1 critique (toutes en dev), 0 en production.
- `npm audit --omit=dev` : 0 vulnérabilité dans les deux projets.

### Vérifications de compilation

```bash
python3 -m py_compile Api/app.py GridProviders/PlaywrightGridProvider.py Run/GameRegistry.py
# OK
```

### Limites de l'audit

- Analyse statique uniquement ; aucun test d'intrusion, de charge ou d'exploitation n'a été effectué.
- Les alertes GitHub Dependabot / Code Scanning / Secret Scanning n'ont pas pu être consultées via l'API (`403 Resource not accessible by integration`) ; à vérifier dans l'interface GitHub.
- Le test dynamique de l'API n'a pas pu être exécuté dans cet environnement car Flask n'y est pas installé ; les conclusions reposent sur la lecture du code et sur le comportement documenté de Flask/Werkzeug.
- Les versions des dépendances installées en production peuvent différer des planchers analysés, faute de lockfile complet.
