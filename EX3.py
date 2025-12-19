# Exercice 3 - BatchProcessor
import csv
from datetime import datetime
from contextlib import ExitStack

class BatchProcessor:
    """Traite un fichier CSV ligne par ligne avec journalisation"""
    
    def __init__(self, csv_file, log_file="journal.log"):
        self.csv_file = csv_file
        self.log_file = log_file
        self.log_handle = None
        self.csv_handle = None
    
    def __enter__(self):
        """Ouvre les fichiers CSV et log"""
        # Ouvrir le fichier de log en mode append
        self.log_handle = open(self.log_file, "a", encoding="utf-8")
        self._log(f"Début du traitement batch: {self.csv_file}")
        
        # Ouvrir le fichier CSV
        self.csv_handle = open(self.csv_file, "r", encoding="utf-8")
        reader = csv.reader(self.csv_handle)
        
        return reader
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Ferme les fichiers et journalise la fin"""
        # Fermer les fichiers
        if self.csv_handle:
            self.csv_handle.close()
        
        if self.log_handle:
            if exc_type:
                self._log(f"ERREUR: {exc_type.__name__} - {exc_val}")
                self._log("Traitement interrompu avec erreur")
            else:
                self._log("Traitement terminé avec succès")
            
            self.log_handle.close()
        
        # Ne pas supprimer l'exception si elle existe
        return False
    
    def _log(self, message):
        """Écrit un message dans le log avec timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        if self.log_handle:
            self.log_handle.write(log_entry)
            self.log_handle.flush()
        
        # Afficher aussi dans la console
        print(f"LOG: {message}")


# Programme principal
if __name__ == "__main__":
    print("=== EXERCICE 3 - BatchProcessor ===\n")
    
    # Créer un fichier CSV de test
    test_data = [
        ["id", "nom", "action"],
        ["1", "Alice", "UPDATE table1 SET status='actif'"],
        ["2", "Bob", "INSERT INTO logs VALUES ('test')"],
        ["3", "Charlie", "DELETE FROM temp WHERE id=5"],
        ["4", "Diana", "SELECT * FROM users"],
    ]
    
    # Écrire le fichier CSV
    with open("operations.csv", "w", newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(test_data)
    
    print("1. Test normal :")
    try:
        with BatchProcessor("operations.csv") as reader:
            # Sauter l'en-tête
            next(reader)
            
            # Traiter chaque ligne
            for row_num, row in enumerate(reader, 1):
                print(f"  Traitement ligne {row_num}: {row}")
                # Simuler un traitement
                # (ici juste une attente simulée)
                processed = f"{row[1]} -> {row[2]}"
                print(f"    Résultat: {processed}")
    
    except FileNotFoundError:
        print("  ERREUR: Fichier non trouvé")
    
    print("\n2. Test avec erreur :")
    try:
        with BatchProcessor("fichier_inexistant.csv") as reader:
            print("  Ceci ne devrait pas s'afficher")
    
    except FileNotFoundError as e:
        print(f"  ERREUR attendue: {e}")
    
    print("\n3. Vérification du journal :")
    try:
        with open("journal.log", "r", encoding="utf-8") as f:
            print("Contenu du journal.log:")
            for line in f:
                print(f"  {line.strip()}")
    except FileNotFoundError:
        print("  Aucun journal trouvé")
    
    # Nettoyage
    import os
    for file in ["operations.csv", "journal.log"]:
        if os.path.exists(file):
            os.remove(file)
            print(f"\n Fichier {file} supprimé")