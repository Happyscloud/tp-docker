# TP 4 - Réponses détaillées aux questions de réflexion (Docker)

## Exercice 1 — Docker simple et interaction

### Q1. Quelles sont les étapes réalisées par Docker, d'après le message de hello-world ?
D'après le message affiché par le conteneur `hello-world`, Docker a réalisé les étapes suivantes :
1. **Le client Docker a contacté le démon Docker** : le client (la commande `docker run`) a envoyé une requête au démon (le service qui tourne en arrière-plan) pour lui demander de lancer un conteneur.
2. **Le démon a téléchargé l'image** : comme l'image `hello-world` n'était pas présente localement, le démon l'a téléchargée depuis le registre public Docker Hub.
3. **Le démon a créé un conteneur** : à partir de cette image, il a créé une instance exécutable (le conteneur) qui lance un petit programme.
4. **Le démon a transmis la sortie** : le programme du conteneur a affiché le message, et le démon a transmis cette sortie standard au client, qui l'a affichée dans le terminal.

### Q2. Que signifient les options -i et -t ?
- **`-i` (interactif)** : garde le flux d'entrée standard (STDIN) ouvert, ce qui permet à l'utilisateur d'envoyer des commandes au conteneur.
- **`-t` (tty)** : alloue un pseudo-terminal (TTY) au conteneur. Cela permet d'avoir un affichage propre (un prompt), de gérer les couleurs et les caractères spéciaux.
Ensemble, `-it` permet d'avoir un shell interactif dans le conteneur, comme si on était dans un terminal normal.

### Q3. Pourquoi le conteneur s'arrête-t-il quand vous quittez le shell ?
Un conteneur Docker ne vit que tant que son **processus principal** (PID 1) est en cours d'exécution. Dans notre cas, le processus principal est le shell `sh`. Quand on tape `exit`, le shell se termine, et donc le conteneur s'arrête automatiquement. C'est le comportement normal : le conteneur n'est pas un système d'exploitation complet, il ne tourne que pour exécuter une tâche précise.

### Q4. Le fichier /fichier-test existe-t-il toujours ? Pourquoi ?
Oui, le fichier `/fichier-test` existe toujours. Quand on a quitté le conteneur, il a été **arrêté** (état `Exited`), mais pas supprimé. Le système de fichiers du conteneur est conservé tant que le conteneur existe (même arrêté). C'est seulement quand on le supprime (`docker rm`) que son système de fichiers est détruit.

### Q5. Le fichier existe-t-il encore ? Que peut-on en conclure ?
Non, le fichier n'existe plus. Quand on a supprimé le conteneur (`docker rm alpine1`), Docker a détruit son système de fichiers, y compris le fichier `/fichier-test`. Cela nous montre que **les données dans un conteneur ne sont pas persistantes** : elles disparaissent avec le conteneur. C'est pour cette raison qu'on utilise des volumes (Exercice 2) pour conserver les données importantes.

### Q6. Quel est le rôle de l'option --rm ?
L'option `--rm` demande à Docker de **supprimer automatiquement le conteneur** dès qu'il s'arrête. C'est très pratique pour les conteneurs temporaires (comme ceux qu'on lance pour exécuter une commande ponctuelle), car cela évite d'accumuler des conteneurs arrêtés dans `docker ps -a` et de saturer le disque.

### Q7. Quelle est l'adresse IP du conteneur et quel est le mapping de ports ?
En utilisant `docker inspect web`, on trouve :
- **Adresse IP** : `172.17.0.2` (dans la section `NetworkSettings`).
- **Mapping de ports** : `"PortBindings": {"80/tcp": [{"HostIp": "", "HostPort": "8080"}]}`, ce qui signifie que le port 8080 de l'hôte est redirigé vers le port 80 du conteneur.

### Q8. Quelle est la différence entre docker run et docker exec ?
- **`docker run`** : crée et démarre un **nouveau** conteneur à partir d'une image. C'est une nouvelle instance.
- **`docker exec`** : exécute une commande dans un conteneur **déjà en cours d'exécution**. Cela ne crée pas de nouveau conteneur, mais agit sur un conteneur existant (par exemple pour ouvrir un shell ou lancer une commande).

### Q9. La modification de l'étape 10 est-elle conservée ? Pourquoi ?
Non, la modification n'est pas conservée. Quand on a supprimé le conteneur (`docker rm web`), son système de fichiers (y compris le fichier `index.html` modifié) a été détruit. En recréant un nouveau conteneur à partir de l'image Nginx, on repart de l'image d'origine, avec la page par défaut "Welcome to nginx!". C'est pour cela qu'on utilise des volumes pour persister les données.

### Q10. Que se passe-t-il sans -it ? Pourquoi ?
Sans `-it`, le conteneur s'arrête immédiatement (statut `Exited (1)`). Le programme `hello.py` utilise `input()` pour poser des questions. Sans terminal (`-t`) et sans entrée standard (`-i`), le programme ne peut pas lire les réponses de l'utilisateur, ce qui provoque une erreur et l'arrêt du conteneur.

### Q11. Quelle est la différence entre une image et un conteneur ?
- **Une image** est un **modèle** (un gabarit) immuable. C'est un ensemble de couches (layers) qui contient le système de fichiers, les dépendances et le code de l'application. On peut la comparer à une classe en programmation.
- **Un conteneur** est une **instance en cours d'exécution** de cette image. On peut le comparer à un objet instancié à partir d'une classe. On peut lancer plusieurs conteneurs à partir de la même image.

---

## Exercice 2 — Les volumes

### Q1. Pourquoi le fichier a-t-il disparu ?
Le fichier a disparu car il a été créé dans le **système de fichiers du conteneur**. Quand on supprime le conteneur (`docker rm`), Docker détruit son système de fichiers. Les données ne sont pas persistantes à l'extérieur du conteneur. C'est pour cela qu'on a besoin de volumes.

### Q2. Le fichier est-il retrouvé ? Pourquoi ?
Oui, le fichier est retrouvé. Le volume `mes-donnees` est un **volume nommé**, géré par Docker et stocké sur l'hôte (en dehors du conteneur). Même si le conteneur est supprimé, le volume persiste et peut être monté dans un autre conteneur. C'est le principe de la persistance des données.

### Q3. Donnez un cas d'usage réel du partage d'un volume entre deux conteneurs.
Un cas d'usage courant est un serveur web (Nginx) et un conteneur de build (Node.js) qui partagent les fichiers statiques générés. Le conteneur de build compile les fichiers (HTML, CSS, JS) et les écrit dans le volume. Le serveur Nginx lit ce même volume pour servir les fichiers aux utilisateurs. Cela permet de mettre à jour le site sans redémarrer le serveur.

### Q4. La modification est-elle visible immédiatement ? Pourquoi ?
Oui, la modification est visible immédiatement. Un **bind mount** monte directement un dossier de l'hôte dans le conteneur. Toute modification effectuée sur l'hôte est instantanément reflétée dans le conteneur (et inversement), car c'est le même dossier physique. C'est très pratique pour le développement.

### Q5. Pourquoi cette commande échoue-t-elle ?
La commande échoue car le montage a été fait en **lecture seule** (`:ro`). L'option `:ro` (read-only) interdit au conteneur d'écrire dans le dossier. C'est une sécurité pour éviter que le conteneur ne modifie les fichiers de l'hôte. On obtient une erreur du type "Read-only file system".

### Q6. Complétez un tableau comparant volume nommé et bind mount.
| | Volume nommé | Bind mount |
|---|---|---|
| **Gestion** | Géré par Docker | Géré par l'utilisateur |
| **Emplacement** | Dans `/var/lib/docker/volumes/` | N'importe où sur l'hôte |
| **Cas d'usage** | Persistance des données, partage entre conteneurs | Développement (modification en direct), partage de fichiers de configuration |

### Q7. Les données sont-elles toujours là ? Expliquez.
Oui, les données sont toujours là. Elles sont stockées dans le volume `pgdata`, qui est un volume nommé. Quand on supprime le conteneur PostgreSQL (`docker rm -f pg`), le volume n'est pas supprimé. En recréant un nouveau conteneur avec le même volume, PostgreSQL retrouve ses données (la table `etudiants` avec Amine et Lina). C'est la preuve de la persistance.

### Q8. Où le volume pgdata est-il stocké sur l'hôte ?
Sur Linux, le volume est stocké dans `/var/lib/docker/volumes/pgdata/_data`. Sur Windows/Mac, il est stocké dans la machine virtuelle de Docker Desktop (généralement dans un dossier caché). La commande `docker volume inspect pgdata` permet de voir son emplacement exact.

---

## Exercice 3 — Les réseaux

### Q1. Quel est le rôle des réseaux bridge, host et none ?
- **bridge** : C'est le réseau par défaut. Les conteneurs peuvent communiquer entre eux via leur adresse IP, mais sont isolés de l'hôte. Ils peuvent accéder à internet via le NAT.
- **host** : Le conteneur utilise directement la pile réseau de l'hôte. Il n'y a pas d'isolation, le conteneur voit les mêmes interfaces réseau que l'hôte.
- **none** : Le conteneur n'a pas de réseau. Il est totalement isolé.

### Q2. Pourquoi le ping par nom échoue-t-il sur le réseau par défaut ?
Le réseau bridge par défaut ne fournit pas de **résolution DNS interne** entre les conteneurs. Les conteneurs peuvent se joindre par IP, mais pas par leur nom. C'est une limitation du réseau par défaut de Docker.

### Q3. Pourquoi le ping par nom fonctionne-t-il maintenant ?
Quand on crée un **réseau défini par l'utilisateur** (comme `tp-net`), Docker fournit un **DNS interne** qui permet aux conteneurs de se résoudre par leur nom. C'est une fonctionnalité essentielle pour la communication entre services.

### Q4. Pourquoi cela fonctionne-t-il alors qu'aucun port n'est publié ?
Parce que le client (`alpine`) et le serveur (`web`) sont sur le **même réseau Docker** (`tp-net`). Le client peut joindre le serveur par son nom (`web`) via le DNS interne, sans passer par l'hôte. C'est une communication interne au réseau Docker.

### Q5. La page est-elle accessible depuis l'hôte ? Pourquoi ?
Non, la page n'est pas accessible depuis l'hôte (localhost:8082 ne répond pas) car **aucun port n'est publié** (`-p`). Le conteneur n'est accessible que depuis le réseau Docker interne. Pour qu'il soit accessible depuis l'hôte, il faut publier un port.

### Q6. Quelle est la différence entre l'accès par nom de conteneur et l'accès par port publié ?
- **Accès par nom** : communication interne entre conteneurs sur le même réseau Docker. Cela ne nécessite pas de publier de port.
- **Accès par port publié** : accès depuis l'extérieur (l'hôte) vers le conteneur. Cela nécessite de publier un port (`-p 8082:80`).

### Q7. Quel est l'intérêt de l'isolation par réseaux dans une application réelle ?
L'isolation permet de **segmenter l'application** (frontend, backend, base de données). Par exemple, un conteneur compromis sur le réseau frontend ne peut pas atteindre directement la base de données sur le réseau backend. C'est le principe du **moindre privilège**. Cela limite les dégâts en cas d'attaque et améliore la sécurité globale.

---

## Exercice 4 — Docker Compose

### Q1. Pourquoi copie-t-on requirements.txt avant le code de l'application ?
On copie `requirements.txt` avant le code pour profiter du **cache de Docker**. Docker construit les images couche par couche. Si on copie d'abord `requirements.txt` et qu'on installe les dépendances, cette couche est mise en cache. Si ensuite on modifie le code (`app.py`), Docker ne réinstalle pas les dépendances (il utilise le cache), ce qui accélère considérablement le build.

### Q2. Le compteur est-il conservé après docker compose down puis up ?
Oui, le compteur est conservé. La commande `docker compose down` arrête et supprime les conteneurs, mais **ne supprime pas les volumes**. Le volume `redis-data` persiste, donc Redis retrouve son compteur au redémarrage.

### Q3. Et après docker compose down -v ? Pourquoi ?
Non, le compteur n'est pas conservé. L'option `-v` (volumes) supprime également les volumes. Le volume `redis-data` est détruit, donc Redis repart de zéro (le compteur affiche 1).

### Q4. Comment le service web trouve-t-il redis ?
Docker Compose crée automatiquement un **réseau par défaut** (généralement nommé `ex4_default`). Les services sur ce réseau peuvent se joindre par leur **nom de service** grâce au DNS interne. Donc `web` peut joindre `redis` en utilisant simplement le nom `redis`.

### Q5. Que se passerait-il avec docker compose up -d --scale web=2 ?
Cela créerait **2 conteneurs** pour le service `web`. Mais comme les deux tentent de publier le port `5000:5000` sur l'hôte, il y aurait un **conflit de port** : un seul conteneur pourrait démarrer. Pour faire du scale, il faudrait utiliser un load balancer (comme Nginx) qui distribue le trafic entre les instances, ou ne pas publier de port fixe.

---

## Exercice 5 — Projet de synthèse

### Q1. Pourquoi seul proxy publie-t-il un port pour l'API ?
Pour des raisons de **sécurité**. L'API n'est pas exposée directement à l'extérieur. Tout le trafic passe par le proxy (Nginx), qui peut faire office de pare-feu, de load balancer, ou gérer le SSL. L'API reste isolée sur le réseau interne, ce qui la protège des attaques directes.

### Q2. Pourquoi depends_on seul ne garantit-il pas que la base est prête ? Que change condition: service_healthy ?
`depends_on` seul attend que le conteneur `db` soit **démarré**, mais pas qu'il soit **prêt** à accepter des connexions. PostgreSQL peut mettre plusieurs secondes à démarrer. Avec `condition: service_healthy`, Docker attend que le **healthcheck** (`pg_isready`) réussisse, ce qui garantit que la base est opérationnelle avant de lancer l'API. Cela évite les erreurs de connexion au démarrage.

### Q3. Les tâches survivent-elles à down ? à down -v ? Pourquoi les deux tâches initiales réapparaissent-elles après down -v ?
- **Après `down`** : Oui, les tâches survivent car le volume `pgdata` persiste.
- **Après `down -v`** : Non, les tâches ne survivent pas car le volume est supprimé.
- **Pourquoi les tâches initiales réapparaissent** : Le script `init.sql` est monté dans `/docker-entrypoint-initdb.d/`. À chaque création d'une nouvelle base (volume vide), PostgreSQL exécute automatiquement ce script, qui recrée la table et insère les deux tâches initiales.

### Q4. Quels résultats obtenez-vous aux trois ping de l'étape 6 et pourquoi ?
- `ping api` depuis le réseau `frontend` : ✅ **réussit** car l'API est connectée au réseau `frontend`.
- `ping db` depuis le réseau `frontend` : ❌ **échoue** car la base de données n'est connectée qu'au réseau `backend`.
- `ping proxy` depuis le réseau `backend` : ❌ **échoue** car le proxy n'est connecté qu'au réseau `frontend`.
C'est l'**isolation des réseaux** : chaque service ne peut communiquer qu'avec les services du même réseau.

### Q5. Dans Adminer, quel nom de serveur faut-il saisir pour joindre la base ? Pourquoi pas localhost ?
Il faut saisir **`db`**. On ne peut pas utiliser `localhost` car Adminer est dans un **conteneur séparé**. `localhost` ferait référence au conteneur Adminer lui-même, pas à la base de données. Grâce au DNS interne de Docker Compose, le nom `db` résout vers le conteneur PostgreSQL.

### Q6. Que se passe-t-il pendant la panne de l'étape 8, et au redémarrage de db ?
- **Pendant la panne** : L'API ne peut pas se connecter à la base. Elle renvoie une erreur **503** (Service Unavailable) car la fonction `get_connection` échoue après plusieurs tentatives.
- **Au redémarrage** : L'API retrouve la connexion et les requêtes fonctionnent à nouveau. Grâce au `restart: unless-stopped` et aux tentatives de reconnexion, le service se rétablit automatiquement.

### Q7. Pourquoi stocker les identifiants dans .env plutôt que dans le fichier Compose ? Que faut-il faire de ce fichier avec Git ?
On stocke les identifiants dans `.env` pour des raisons de **sécurité**. Le fichier Compose est souvent versionné sur Git, et si les identifiants sont dedans, ils sont visibles par tous. Le fichier `.env` doit être ajouté au **`.gitignore`** pour ne pas être publié sur GitHub. C'est une bonne pratique de sécurité.

---
*Note : En raison d'un problème réseau (timeout lors du téléchargement des dépendances Python), le healthcheck de la base de données a été retiré du docker-compose pour permettre le démarrage. L'API gère elle-même les tentatives de reconnexion.*
