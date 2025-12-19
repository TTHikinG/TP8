# Exercice 1 - Gestionnaires de contexte en Python
from pathlib import Path
from contextlib import contextmanager, ExitStack
import logging
from datetime import datetime

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

print("=" * 70)
print("PARTIE 1 : Gestion manuelle avec __enter__ et __exit__")
print("=" * 70)


class TempFileWriter:
    """Classe de gestionnaire de contexte pour fichiers temporaires"""
    
    def __init__(self, filename="temp.txt"):
        self.filepath = Path(filename)
        self.f = None
    
    def __enter__(self):
        """Ouvre le fichier et retourne l'objet fichier"""
        logger.info(f"Ouverture du fichier temporaire: {self.filepath}")
        self.f = self.filepath.open("w", encoding="utf-8")
        return self.f
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Ferme et supprime le fichier"""
        self.f.close()
        
        if self.filepath.exists():
            logger.info(f"Suppression du fichier temporaire: {self.filepath}")
            self.filepath.unlink()
        
        # Log en cas d'erreur
        if exc_type:
            logger.error(f"Exception dans le bloc with: {exc_type.__name__}: {exc_val}")
        
        # Ne pas propager l'exception (la retourner False si on veut qu'elle soit propagée)
        return False


# Test de la classe TempFileWriter
print("\nTest 1.1: Création et suppression d'un fichier temporaire")
with TempFileWriter() as f:
    f.write("Première ligne de contenu temporaire\n")
    f.write("Deuxième ligne de contenu temporaire\n")
    print(f"✓ Contenu écrit dans le fichier temporaire")

# Vérification que le fichier a été supprimé
temp_path = Path("temp.txt")
print(f"✓ Fichier existe après with: {temp_path.exists()}")

print("\nTest 1.2: Gestion des exceptions")
try:
    with TempFileWriter("test_exception.txt") as f:
        f.write("Contenu avant erreur\n")
        raise ValueError("Une erreur simulée!")
        f.write("Ceci ne sera pas écrit\n")
except ValueError as e:
    print(f"✓ Exception attrapée: {e}")

print(f"✓ Fichier existe après exception: {Path('test_exception.txt').exists()}")


print("\n" + "=" * 70)
print("PARTIE 2 : Utilisation de contextlib.contextmanager")
print("=" * 70)


@contextmanager
def temp_file(filename="temp_context.txt"):
    """Générateur décoré pour créer un fichier temporaire"""
    path = Path(filename)
    logger.info(f"[contextmanager] Ouverture de {path}")
    
    try:
        f = path.open("w", encoding="utf-8")
        yield f
    except Exception as e:
        logger.error(f"[contextmanager] Erreur: {e}")
        raise
    finally:
        f.close()
        if path.exists():
            logger.info(f"[contextmanager] Suppression de {path}")
            path.unlink()


# Test du context manager avec décorateur
print("\nTest 2.1: Utilisation basique")
with temp_file() as f:
    f.write("Test avec contextmanager\n")
    f.write("Autre contenu\n")
    print("✓ Contenu écrit avec contextmanager")

print(f"✓ Fichier existe après with: {Path('temp_context.txt').exists()}")

print("\nTest 2.2: Avec paramètre personnalisé")
with temp_file("mon_fichier.txt") as f:
    f.write("Fichier avec nom personnalisé\n")
    print("✓ Contenu écrit dans fichier personnalisé")

print(f"✓ Fichier personnalisé existe après: {Path('mon_fichier.txt').exists()}")


print("\n" + "=" * 70)
print("PARTIE 3 : Multiples ressources avec ExitStack")
print("=" * 70)


def creer_fichiers_multiples(filenames):
    """Crée plusieurs fichiers avec ExitStack"""
    with ExitStack() as stack:
        logger.info(f"Ouverture de {len(filenames)} fichiers avec ExitStack")
        
        # Ouvrir tous les fichiers
        files = [stack.enter_context(open(p, "w", encoding="utf-8")) for p in filenames]
        
        # Écrire dans chaque fichier
        for i, f in enumerate(files, 1):
            f.write(f"Contenu du fichier {i}\n")
            f.write(f"Créé le {datetime.now()}\n")
        
        print(f"✓ {len(files)} fichiers créés avec succès")
        
        return files  # Les fichiers seront fermés automatiquement à la sortie


# Test avec ExitStack
print("\nTest 3.1: Création de plusieurs fichiers")
paths = ["fichier_a.txt", "fichier_b.txt", "fichier_c.txt"]
creer_fichiers_multiples(paths)

# Vérifier que les fichiers existent et les lire
print("\nContenu des fichiers créés:")
for p in paths:
    if Path(p).exists():
        with open(p, "r", encoding="utf-8") as f:
            print(f"{p}: {f.read().strip()}")

# Nettoyer
for p in paths:
    Path(p).unlink()

print("\nTest 3.2: ExitStack avec gestion d'erreur")
try:
    with ExitStack() as stack:
        files = []
        for p in ["x.txt", "y.txt", "z.txt"]:
            f = stack.enter_context(open(p, "w", encoding="utf-8"))
            files.append(f)
            f.write(f"Contenu pour {p}\n")
        
        # Simuler une erreur
        raise RuntimeError("Erreur simulée au milieu des opérations!")
        
except RuntimeError as e:
    print(f"✓ Exception attrapée: {e}")

# Vérifier que les fichiers ont été fermés même avec l'erreur
print("✓ Fichiers fermés malgré l'erreur:", all(not Path(p).exists() for p in ["x.txt", "y.txt", "z.txt"]))


print("\n" + "=" * 70)
print("PARTIE 4 : Extensions avancées")
print("=" * 70)


class DatabaseConnection:
    """Classe simulée pour une connexion à une base de données"""
    
    def __init__(self, db_name):
        self.db_name = db_name
        self.connected = False
    
    def connect(self):
        logger.info(f"Connexion à la base de données: {self.db_name}")
        self.connected = True
        return self
    
    def execute(self, query):
        if not self.connected:
            raise ConnectionError("Non connecté à la base")
        logger.info(f"Exécution de la requête: {query}")
        return f"Résultat de: {query}"
    
    def disconnect(self):
        logger.info(f"Déconnexion de: {self.db_name}")
        self.connected = False


class DatabaseManager:
    """Gestionnaire de contexte pour base de données"""
    
    def __init__(self, db_name):
        self.db_name = db_name
        self.connection = None
    
    def __enter__(self):
        self.connection = DatabaseConnection(self.db_name).connect()
        return self.connection
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.connection:
            self.connection.disconnect()
        
        if exc_type:
            logger.warning(f"Erreur dans le bloc DB: {exc_type.__name__}")
            # On pourrait implémenter une logique de reprise ici
            if exc_type == ConnectionError:
                logger.info("Tentative de reconnexion...")
                # Logique de reprise
                return True  # Supprime l'exception
        
        return False


print("\nTest 4.1: Gestionnaire de contexte pour base de données")
with DatabaseManager("ma_base.db") as db:
    result = db.execute("SELECT * FROM users")
    print(f"✓ Résultat DB: {result}")
    # Simuler une erreur
    # raise ConnectionError("Connexion perdue")

print("\nTest 4.2: Multiple resources avec logging avancé")


@contextmanager
def managed_resource(resource_name):
    """Gestionnaire générique avec logging détaillé"""
    start_time = datetime.now()
    logger.info(f"[START] Ouverture de la ressource: {resource_name}")
    
    try:
        # Simuler l'ouverture d'une ressource
        resource = f"Ressource_{resource_name}"
        yield resource
    except Exception as e:
        logger.error(f"[ERROR] Erreur avec {resource_name}: {e}")
        raise
    finally:
        duration = (datetime.now() - start_time).total_seconds()
        logger.info(f"[END] Fermeture de {resource_name} (durée: {duration:.2f}s)")


with managed_resource("Fichier_Log") as res1, \
     managed_resource("Socket") as res2, \
     managed_resource("Cache") as res3:
    print(f"✓ Ressources ouvertes: {res1}, {res2}, {res3}")
    print("✓ Travail en cours avec les ressources...")

print("\n" + "=" * 70)
print("DÉMONSTRATION FINALE : Scénario complet")
print("=" * 70)


class TransactionManager:
    """Gestionnaire de transaction pour opérations atomiques"""
    
    def __init__(self, operations=None):
        self.operations = operations or []
        self.success = False
    
    def __enter__(self):
        logger.info("Début de la transaction")
        return self
    
    def add_operation(self, operation):
        self.operations.append(operation)
        logger.info(f"Opération ajoutée: {operation}")
    
    def commit(self):
        """Simule la validation de la transaction"""
        logger.info("Validation de la transaction...")
        for op in self.operations:
            logger.info(f"Exécution: {op}")
        self.success = True
        logger.info("Transaction validée avec succès")
    
    def rollback(self):
        """Simule l'annulation de la transaction"""
        logger.warning("Annulation de la transaction...")
        for op in reversed(self.operations):
            logger.info(f"Annulation: {op}")
        logger.info("Transaction annulée")
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            # Erreur détectée, on rollback
            self.rollback()
            logger.error(f"Transaction annulée due à: {exc_type.__name__}")
            # Ne pas propager l'exception
            return True
        elif self.success:
            logger.info("Transaction complétée avec succès")
        else:
            self.rollback()
        
        return False


print("\nScénario: Transaction avec plusieurs opérations")
try:
    with TransactionManager() as tx:
        tx.add_operation("Créer fichier config.ini")
        tx.add_operation("Écrire paramètres dans config.ini")
        tx.add_operation("Mettre à jour la base de données")
        
        # Simuler un succès
        tx.commit()
        
        # Pour tester le rollback, décommentez la ligne suivante:
        # raise RuntimeError("Erreur simulée après commit")
        
except Exception as e:
    print(f"Exception gérée: {e}")

print("\n" + "=" * 70)
print("RÉSUMÉ DES CONCEPTS")
print("=" * 70)

print("""
1. __enter__ et __exit__:
   - Permettent de créer des gestionnaires de contexte personnalisés
   - __exit__ gère le nettoyage même en cas d'exception

2. @contextmanager:
   - Alternative plus simple avec un décorateur
   - Utilise yield pour séparer setup et cleanup
   - Le code après yield s'exécute dans le finally

3. ExitStack:
   - Pour gérer un nombre dynamique de ressources
   - Toutes les ressources sont fermées même en cas d'erreur
   - Utile quand le nombre de ressources n'est pas connu à l'avance

4. Cas d'utilisation courants:
   - Gestion de fichiers
   - Connexions réseau/bases de données
   - Verrous (locks) pour le multithreading
   - Transactions
   - Temporisation (timers)
   - Changement temporaire de configuration

5. Bonnes pratiques:
   - Toujours implémenter la gestion d'erreurs
   - Logger les ouvertures/fermetures
   - Garantir la fermeture des ressources
   - Permettre la reprise sur erreur quand c'est approprié
""")

print("\n" + "=" * 70)
print("NETTOYAGE FINAL")
print("=" * 70)

# Nettoyer tous les fichiers créés
files_to_clean = [
    "temp.txt", "test_exception.txt", "temp_context.txt", 
    "mon_fichier.txt", "fichier_a.txt", "fichier_b.txt", 
    "fichier_c.txt", "x.txt", "y.txt", "z.txt"
]

cleaned = 0
for file in files_to_clean:
    path = Path(file)
    if path.exists():
        path.unlink()
        cleaned += 1

print(f"✓ {cleaned} fichiers temporaires nettoyés")
print("✓ Exercice terminé avec succès!")