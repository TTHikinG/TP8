# Exercice 2 - Gestionnaires de contexte avancés
from datetime import datetime
from contextlib import ExitStack, contextmanager
import time
import random

print("=" * 70)
print("EXERCICE 2 - GESTIONNAIRES DE CONTEXTE AVANCÉS")
print("=" * 70)


class ConnectionManager:
    """Gestionnaire de connexion simulée à un service"""
    
    def __init__(self, service_name, host="localhost", port=8080):
        self.service_name = service_name
        self.host = host
        self.port = port
        self.connected = False
        self.connection_id = None
    
    def __enter__(self):
        """Établit une connexion simulée"""
        self.connection_id = random.randint(1000, 9999)
        self.connected = True
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] CONNEXION ÉTABLIE → {self.service_name}")
        print(f"    Host: {self.host}:{self.port}")
        print(f"    ID de connexion: {self.connection_id}")
        return self
    
    def send(self, data):
        """Simule l'envoi de données"""
        if not self.connected:
            raise ConnectionError("Non connecté au service")
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] ENVOI → {self.service_name}: {data}")
        return f"ACK_{self.connection_id}"
    
    def receive(self):
        """Simule la réception de données"""
        if not self.connected:
            raise ConnectionError("Non connecté au service")
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        data = f"Données depuis {self.service_name} (ID: {self.connection_id})"
        print(f"[{timestamp}] RÉCEPTION ← {self.service_name}: {data}")
        return data
    
    def __exit__(self, exc_type, exc_value, traceback):
        """Ferme la connexion proprement"""
        self.connected = False
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        if exc_type:
            print(f"[{timestamp}] DÉCONNEXION AVEC ERREUR → {self.service_name}")
            print(f"    Type d'erreur: {exc_type.__name__}")
            print(f"    Message: {exc_value}")
            print(f"    ID de connexion: {self.connection_id}")
        else:
            print(f"[{timestamp}] DÉCONNEXION NORMALE → {self.service_name}")
            print(f"    ID de connexion: {self.connection_id}")
        
        # Retourner False pour propager l'exception si elle existe
        return False


print("\n" + "=" * 70)
print("PARTIE 1 : Classe ConnectionManager")
print("=" * 70)

print("\nTest 1.1: Connexion simple")
with ConnectionManager("Base de données MySQL") as db:
    response = db.send("SELECT * FROM users")
    print(f"    Réponse: {response}")
    data = db.receive()
    print(f"    Données reçues: {data}")

print("\nTest 1.2: Connexion avec paramètres")
with ConnectionManager("API REST", host="api.example.com", port=443) as api:
    api.send("GET /users")
    api.receive()
    time.sleep(0.1)  # Simule un délai


print("\n" + "=" * 70)
print("PARTIE 2 : Composition avec ExitStack et fichiers logs")
print("=" * 70)


class Logger:
    """Classe pour la journalisation avancée"""
    
    def __init__(self, filename="log.txt"):
        self.filename = filename
        self.file = None
    
    def __enter__(self):
        self.file = open(self.filename, "a", encoding="utf-8")
        self.log("SYSTEM", "Logger initialisé")
        return self
    
    def log(self, level, message):
        """Enregistre un message avec timestamp et niveau"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        log_entry = f"[{timestamp}] [{level}] {message}\n"
        
        if self.file and not self.file.closed:
            self.file.write(log_entry)
            self.file.flush()
        
        # Affiche aussi sur la console
        print(f"LOG [{level}] {message}")
    
    def __exit__(self, exc_type, exc_value, traceback):
        if self.file:
            if exc_type:
                self.log("ERROR", f"Fermeture avec erreur: {exc_type.__name__} - {exc_value}")
            else:
                self.log("INFO", "Logger fermé normalement")
            self.file.close()


print("\nTest 2.1: Multiple ressources avec ExitStack")
print("-" * 40)

with ExitStack() as stack:
    # Ouvrir plusieurs ressources
    logger = stack.enter_context(Logger("operations.log"))
    db_conn = stack.enter_context(ConnectionManager("Database Prod"))
    api_conn = stack.enter_context(ConnectionManager("External API"))
    
    logger.log("INFO", f"Début des opérations avec {db_conn.service_name} et {api_conn.service_name}")
    
    # Simuler des opérations
    db_response = db_conn.send("BEGIN TRANSACTION")
    logger.log("DB", f"Transaction démarrée: {db_response}")
    
    api_response = api_conn.send("GET /data")
    logger.log("API", f"Données récupérées: {api_response}")
    
    db_conn.send("COMMIT")
    logger.log("INFO", "Transaction complétée avec succès")

print("\nContenu du fichier log:")
with open("operations.log", "r", encoding="utf-8") as f:
    for line in f:
        print(f"  {line.strip()}")

print("\nTest 2.2: Gestion de plusieurs fichiers logs")
print("-" * 40)

log_files = ["app.log", "security.log", "performance.log"]

with ExitStack() as stack:
    logs = {}
    
    # Ouvrir tous les fichiers de log
    for log_file in log_files:
        logs[log_file] = stack.enter_context(Logger(log_file))
    
    # Simuler différentes opérations
    conn = stack.enter_context(ConnectionManager("Auth Service"))
    
    logs["app.log"].log("INFO", "Application démarrée")
    logs["security.log"].log("AUTH", "Tentative de connexion utilisateur")
    logs["performance.log"].log("PERF", "Temps de réponse: 150ms")
    
    conn.send("verify_token")
    logs["security.log"].log("AUTH", "Token vérifié avec succès")


print("\n" + "=" * 70)
print("PARTIE 3 : Ajout d'une simulation d'erreur")
print("=" * 70)

print("\nTest 3.1: Erreur simple avec gestion propre")
print("-" * 40)

try:
    with ConnectionManager("Service Critique") as service:
        print("    Envoi de données...")
        service.send("Données importantes")
        
        # Simuler une erreur
        raise ValueError("Erreur simulée: données corrompues")
        
        # Ce code ne sera pas exécuté
        service.send("Autres données")
        
except ValueError as e:
    print(f"\n✓ Exception attrapée à l'extérieur: {e}")

print("\nTest 3.2: Erreur avec multiple ressources (ExitStack)")
print("-" * 40)

try:
    with ExitStack() as stack:
        logger = stack.enter_context(Logger("error_test.log"))
        db = stack.enter_context(ConnectionManager("Database"))
        cache = stack.enter_context(ConnectionManager("Cache Server"))
        
        logger.log("INFO", "Début du traitement")
        
        db.send("SELECT important_data")
        logger.log("DB", "Données récupérées")
        
        cache.send("SET key value")
        logger.log("CACHE", "Cache mis à jour")
        
        # Provoquer une erreur intentionnelle
        raise RuntimeError("Simulation: panne réseau soudaine")
        
        # Ce code ne sera pas exécuté
        db.send("COMMIT")
        
except RuntimeError as e:
    print(f"\n✓ Exception propagée et attrapée: {e}")

# Vérifier que les ressources ont été fermées
print("\nVérification des ressources:")
print(f"  Fichier error_test.log existe: {Path('error_test.log').exists()}")
with open("error_test.log", "r", encoding="utf-8") as f:
    lines = f.readlines()
    print(f"  Nombre d'entrées dans le log: {len(lines)}")
    print(f"  Dernière entrée: {lines[-1].strip() if lines else 'Aucune'}")

print("\nTest 3.3: Différents types d'erreurs")
print("-" * 40)

error_types = [
    ("ConnectionError", "Connexion perdue"),
    ("ValueError", "Données invalides"),
    ("RuntimeError", "Timeout expiré"),
    ("KeyError", "Clé non trouvée"),
]

for error_name, error_msg in error_types:
    print(f"\nSimulation: {error_name}")
    try:
        with ConnectionManager(f"Service {error_name}") as svc:
            svc.send("Test opération")
            # Créer l'exception dynamiquement
            exception_class = globals().get(error_name, RuntimeError)
            raise exception_class(error_msg)
    except Exception as e:
        print(f"  ✓ {type(e).__name__} attrapée: {e}")


print("\n" + "=" * 70)
print("EXTENSIONS AVANCÉES")
print("=" * 70)


class TimedConnectionManager(ConnectionManager):
    """ConnectionManager avec mesure du temps"""
    
    def __enter__(self):
        self.start_time = time.time()
        super().__enter__()
        return self
    
    def __exit__(self, exc_type, exc_value, traceback):
        self.end_time = time.time()
        duration = self.end_time - self.start_time
        result = super().__exit__(exc_type, exc_value, traceback)
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] DURÉE → {self.service_name}: {duration:.3f} secondes")
        return result


print("\nExtension 1: ConnectionManager avec timing")
print("-" * 40)

with TimedConnectionManager("Service Chronométré") as timed_service:
    timed_service.send("Opération 1")
    time.sleep(0.5)  # Simule un traitement long
    timed_service.receive()


@contextmanager
def audited_connection(service_name, audit_log="audit.log"):
    """Contexte avec audit complet"""
    start_time = datetime.now()
    connection_id = random.randint(10000, 99999)
    
    with open(audit_log, "a", encoding="utf-8") as audit_file:
        audit_file.write(f"[{start_time}] CONNECTION_START: {service_name} (ID: {connection_id})\n")
        
        try:
            with ConnectionManager(service_name) as conn:
                conn.connection_id = connection_id  # Override l'ID
                yield conn
                
        except Exception as e:
            audit_file.write(f"[{datetime.now()}] CONNECTION_ERROR: {service_name} - {type(e).__name__}: {e}\n")
            raise
        finally:
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            audit_file.write(f"[{end_time}] CONNECTION_END: {service_name} (Durée: {duration:.3f}s)\n")


print("\nExtension 2: Contexte avec audit")
print("-" * 40)

with audited_connection("Service Audité") as audited_service:
    audited_service.send("Données auditées")
    audited_service.receive()

print("\nContenu du fichier d'audit:")
with open("audit.log", "r", encoding="utf-8") as f:
    for line in f:
        print(f"  {line.strip()}")


class ResourcePool:
    """Pool de ressources géré avec ExitStack"""
    
    def __init__(self):
        self.resources = {}
        self.stack = ExitStack()
    
    def add_connection(self, name, service_name, **kwargs):
        """Ajoute une connexion au pool"""
        conn = ConnectionManager(service_name, **kwargs)
        self.resources[name] = self.stack.enter_context(conn)
        return self.resources[name]
    
    def add_logger(self, name, filename):
        """Ajoute un logger au pool"""
        logger = Logger(filename)
        self.resources[name] = self.stack.enter_context(logger)
        return self.resources[name]
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        self.stack.__exit__(*args)
    
    def __getitem__(self, name):
        return self.resources[name]


print("\nExtension 3: Pool de ressources")
print("-" * 40)

with ResourcePool() as pool:
    db = pool.add_connection("database", "PostgreSQL DB", port=5432)
    cache = pool.add_connection("cache", "Redis Cache", port=6379)
    logger = pool.add_logger("main_log", "pool.log")
    
    logger.log("INFO", "Pool de ressources initialisé")
    
    db.send("BEGIN")
    cache.send("GET session:1234")
    
    logger.log("TRANSACTION", "Opérations en cours")
    
    # Toutes les ressources sont accessibles via le pool
    print(f"\nRessources dans le pool: {list(pool.resources.keys())}")
    print(f"Base de données: {pool['database'].service_name}")
    print(f"Cache: {pool['cache'].service_name}")


print("\n" + "=" * 70)
print("SCÉNARIO COMPLET : Système de traitement de données")
print("=" * 70)


class DataProcessingSystem:
    """Système complet de traitement de données"""
    
    def __init__(self, process_name):
        self.process_name = process_name
        self.results = []
    
    def __enter__(self):
        print(f"\n Début du traitement: {self.process_name}")
        return self
    
    def process(self):
        """Exécute le traitement complet"""
        with ExitStack() as stack:
            # Initialiser toutes les ressources
            main_log = stack.enter_context(Logger(f"{self.process_name}.log"))
            error_log = stack.enter_context(Logger(f"{self.process_name}_errors.log"))
            db = stack.enter_context(ConnectionManager("Database"))
            api = stack.enter_context(ConnectionManager("External API"))
            
            main_log.log("INFO", f"Début du processus: {self.process_name}")
            
            try:
                # Étape 1: Récupérer les données
                main_log.log("STEP", "Étape 1: Récupération des données")
                db_data = db.send("SELECT * FROM raw_data")
                main_log.log("DB", f"Données récupérées: {db_data}")
                
                # Étape 2: Traitement
                main_log.log("STEP", "Étape 2: Traitement des données")
                api_response = api.send("POST /process")
                main_log.log("API", f"Réponse API: {api_response}")
                
                # Étape 3: Sauvegarde
                main_log.log("STEP", "Étape 3: Sauvegarde des résultats")
                db.send("INSERT INTO results VALUES processed_data")
                
                # Simuler un résultat
                self.results.append(f"Résultat du traitement {self.process_name}")
                main_log.log("SUCCESS", "Traitement terminé avec succès")
                
            except Exception as e:
                error_log.log("ERROR", f"Échec du traitement: {type(e).__name__}: {e}")
                main_log.log("FAILURE", f"Traitement échoué: {e}")
                raise
    
    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type:
            print(f" Traitement {self.process_name} échoué: {exc_type.__name__}")
        else:
            print(f" Traitement {self.process_name} réussi")
            print(f"   Résultats: {self.results}")
        
        print(f" Logs générés: {self.process_name}.log, {self.process_name}_errors.log")
        return False


print("\nScénario: Traitement de données avec gestion d'erreur")
print("-" * 40)

# Test avec succès
print("\n1. Exécution normale:")
with DataProcessingSystem("ImportUtilisateurs") as system:
    system.process()

print("\n2. Exécution avec erreur:")
try:
    with DataProcessingSystem("ExportDonnées") as system:
        system.process()
        # Simuler une erreur
        raise ConnectionError("Connexion API perdue pendant l'export")
except ConnectionError as e:
    print(f"✓ Erreur gérée: {e}")

print("\n" + "=" * 70)
print("BILAN ET BONNES PRATIQUES")
print("=" * 70)

print("""
 CE QUE NOUS AVONS APPRIS:

1. Composition avec ExitStack:
   - Gérer plusieurs ressources de types différents
   - Toutes fermées proprement, même en cas d'erreur
   - Ordonnancement automatique des fermetures

2. Gestion robuste des erreurs:
   - Les ressources sont TOUJOURS libérées
   - Les exceptions sont propagées correctement
   - Possibilité de journaliser les erreurs

3. Design patterns utiles:
   - Resource Pool: regrouper des ressources liées
   - Audit Trail: tracer toutes les opérations
   - Timed Operations: mesurer les performances

4. Bonnes pratiques:
    Toujours utiliser 'with' pour les ressources
    Implémenter __exit__ pour le nettoyage
    Journaliser les ouvertures/fermetures
    Tester avec différents types d'erreurs
    Composer avec ExitStack pour complexité
""")

print("\n" + "=" * 70)
print("NETTOYAGE")
print("=" * 70)

# Liste des fichiers créés pendant l'exercice
files_to_clean = [
    "operations.log",
    "app.log", 
    "security.log", 
    "performance.log",
    "error_test.log",
    "audit.log",
    "pool.log",
    "ImportUtilisateurs.log",
    "ImportUtilisateurs_errors.log",
    "ExportDonnées.log",
    "ExportDonnées_errors.log"
]

import os
from pathlib import Path

cleaned_count = 0
for filename in files_to_clean:
    if os.path.exists(filename):
        os.remove(filename)
        cleaned_count += 1
        print(f" Supprimé: {filename}")

print(f"\nTotal fichiers nettoyés: {cleaned_count}")
print(" Exercice 2 terminé avec succès!")