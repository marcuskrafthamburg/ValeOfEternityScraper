from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import csv
import time
import random
import json
import pandas as pd
from datetime import datetime
import os

class BGAGameScraper:
    def __init__(self, chromedriver_path, user_data_dir=None):
        self.chromedriver_path = chromedriver_path
        self.user_data_dir = user_data_dir
        self.driver = None
        self.scraped_data = []
        self.failed_tables = []
        
    def setup_driver(self, headless=False):
        """WebDriver konfigurieren"""
        service = Service(self.chromedriver_path)
        options = Options()
        
        # Chrome-Optionen für Stabilität
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--remote-debugging-port=9222")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-plugins")
        options.add_argument("--disable-images")
        options.add_argument("--disable-javascript")  # Für bessere Performance
        
        # Temporäres User-Data-Directory verwenden
        import tempfile
        temp_user_data = tempfile.mkdtemp()
        options.add_argument(f"--user-data-dir={temp_user_data}")
        
        if headless:
            options.add_argument("--headless")
            
        self.driver = webdriver.Chrome(service=service, options=options)
        return self.driver
    
    def scrape_single_table(self, table_id, max_retries=3):
        """Einzelne Table-ID scrapen"""
        url = f"https://boardgamearena.com/gamereview?table={table_id}"
        
        for attempt in range(max_retries):
            try:
                # Session-Check: Browser noch aktiv?
                if not self.driver or not self._is_session_valid():
                    print(f"Session ungültig, neue WebDriver-Session wird erstellt...")
                    self.cleanup()
                    self.setup_driver(headless=True)
                
                print(f"Scraping Table {table_id} (Versuch {attempt + 1})")
                
                self.driver.get(url)
                
                # Kurze Pause zum Laden
                time.sleep(random.uniform(2, 4))
                
                # ZUERST: Spieltitel prüfen
                game_title = self.extract_game_title()
                if not self.is_vale_of_eternity(game_title):
                    print(f"⚠ Table {table_id}: Falsches Spiel - '{game_title}' (nicht Vale of Eternity)")
                    return False
                
                print(f"✓ Table {table_id}: Vale of Eternity bestätigt")
                
                # Warten auf Spiellog-Elemente
                wait = WebDriverWait(self.driver, 10)
                wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div.gamelogreview")))
                
                # Game Info extrahieren
                game_info = self.extract_game_info()
                game_info['confirmed_title'] = game_title
                
                # Spielzüge extrahieren
                moves = self.extract_moves()
                
                if moves:
                    table_data = {
                        'table_id': table_id,
                        'url': url,
                        'timestamp': datetime.now().isoformat(),
                        'game_info': game_info,
                        'moves': moves,
                        'total_moves': len(moves)
                    }
                    
                    self.scraped_data.append(table_data)
                    print(f"✓ Table {table_id}: {len(moves)} Züge erfasst")
                    return True
                else:
                    print(f"⚠ Table {table_id}: Keine Züge gefunden")
                    
            except TimeoutException:
                print(f"⚠ Table {table_id}: Timeout (Versuch {attempt + 1})")
                if attempt < max_retries - 1:
                    time.sleep(random.uniform(5, 10))
                    
            except Exception as e:
                print(f"❌ Table {table_id}: Fehler - {e}")
                if "invalid session id" in str(e).lower():
                    print("Session abgelaufen, starte neue Session...")
                    self.cleanup()
                    self.setup_driver(headless=True)
                    if attempt < max_retries - 1:
                        continue
                break
                
        self.failed_tables.append(table_id)
        return False
    
    def extract_game_title(self) -> str:
        """Extrahiert den Spieltitel von der BGA Game Review Seite"""
        try:
            # BGA Game Review Titel: "Spielwiederholung The Vale of Eternity #735334477"
            review_title_element = self.driver.find_element(By.CSS_SELECTOR, "#reviewtitle")
            full_title = review_title_element.text.strip()
            
            # Extrahiere Spielname aus "Spielwiederholung SPIELNAME #ID"
            if "Spielwiederholung" in full_title:
                # Entferne "Spielwiederholung " am Anfang und " #ID" am Ende
                game_name = full_title.replace("Spielwiederholung ", "")
                if " #" in game_name:
                    game_name = game_name.split(" #")[0]
                return game_name.strip()
            
            return full_title
            
        except Exception as e:
            print(f"Fehler beim Titel-Extrahieren: {e}")
            return "Unknown"
    
    def is_vale_of_eternity(self, title: str) -> bool:
        """Prüft ob es sich um ein Vale of Eternity Spiel handelt"""
        if not title:
            return False
            
        title_lower = title.lower()
        vale_keywords = [
            "vale of eternity",
            "vale of eterniy",  # Häufiger Tippfehler
            "valeofeternity", 
            "the vale of eternity"
        ]
        
        return any(keyword in title_lower for keyword in vale_keywords)
    
    def _is_session_valid(self):
        """Prüft ob WebDriver-Session noch gültig ist"""
        try:
            self.driver.current_url
            return True
        except:
            return False
    
    def extract_game_info(self):
        """Spiel-Metadaten extrahieren"""
        game_info = {}
        
        try:
            # Spieltitel
            title_element = self.driver.find_element(By.CSS_SELECTOR, "h1, .game_title, [class*='title']")
            game_info['game_title'] = title_element.text.strip()
        except:
            game_info['game_title'] = "Unknown"
            
        try:
            # Spieler extrahieren
            player_elements = self.driver.find_elements(By.CSS_SELECTOR, "[class*='player'], .playername")
            game_info['players'] = [p.text.strip() for p in player_elements if p.text.strip()]
        except:
            game_info['players'] = []
            
        try:
            # Spieldauer
            duration_element = self.driver.find_element(By.CSS_SELECTOR, "[class*='duration'], [class*='time']")
            game_info['duration'] = duration_element.text.strip()
        except:
            game_info['duration'] = "Unknown"
            
        return game_info
    
    def extract_moves(self):
        """Spielzüge extrahieren und strukturieren"""
        try:
            move_elements = self.driver.find_elements(By.CSS_SELECTOR, "div.gamelogreview")
            moves = []
            
            for i, element in enumerate(move_elements):
                move_text = element.text.strip()
                if move_text:
                    move_data = {
                        'move_number': i + 1,
                        'raw_text': move_text,
                        'player_turn': (i % 4) + 1,  # Annahme: 4 Spieler
                        # Hier können Sie weitere Parsing-Logik hinzufügen
                        'parsed_action': self.parse_move_action(move_text)
                    }
                    moves.append(move_data)
                    
            return moves
            
        except Exception as e:
            print(f"Fehler beim Extrahieren der Züge: {e}")
            return []
    
    def parse_move_action(self, move_text):
        """Zug-Text in strukturierte Daten umwandeln"""
        # Hier können Sie spielspezifische Parsing-Logik implementieren
        parsed = {
            'action_type': 'unknown',
            'resources': [],
            'cards': [],
            'points': None
        }
        
        # Beispiel-Parsing (anpassen an Ihr Spiel):
        if 'plays' in move_text.lower():
            parsed['action_type'] = 'card_play'
        elif 'takes' in move_text.lower():
            parsed['action_type'] = 'resource_take'
        elif 'builds' in move_text.lower():
            parsed['action_type'] = 'build'
            
        return parsed
    
    def scrape_table_range(self, start_id, end_id, save_interval=50):
        """Bereich von Table-IDs scrapen"""
        if not self.driver:
            self.setup_driver()
            
        print(f"Starte Scraping von Table {start_id} bis {end_id}")
        
        for table_id in range(start_id, end_id + 1):
            self.scrape_single_table(table_id)
            
            # Regelmäßig speichern
            if len(self.scraped_data) % save_interval == 0 and len(self.scraped_data) > 0:
                self.save_intermediate_data()
                
            # Pause zwischen Requests
            time.sleep(random.uniform(3, 8))
            
        print(f"Scraping abgeschlossen: {len(self.scraped_data)} Spiele erfasst")
        
    def scrape_random_tables(self, count, id_range=(700000000, 750000000)):
        """Zufällige Table-IDs scrapen"""
        if not self.driver:
            self.setup_driver()
            
        print(f"Scrape {count} zufällige Tables aus Bereich {id_range}")
        
        scraped_count = 0
        attempts = 0
        max_attempts = count * 3  # Mehr Versuche als benötigt
        
        while scraped_count < count and attempts < max_attempts:
            table_id = random.randint(id_range[0], id_range[1])
            
            if table_id not in [data['table_id'] for data in self.scraped_data]:
                if self.scrape_single_table(table_id):
                    scraped_count += 1
                    
            attempts += 1
            time.sleep(random.uniform(2, 6))
            
        print(f"Zufälliges Scraping abgeschlossen: {scraped_count}/{count} Spiele erfasst")
        """Scrapt clustered um bekannte funktionierende IDs"""
        if not self.driver:
            self.setup_driver()
            
        total_attempts = 0
        for base_id in known_ids:
            print(f"Scraping um bekannte ID {base_id} (±{radius})")
            
            # 10 zufällige IDs um jede bekannte ID
            for _ in range(10):
                random_offset = random.randint(-radius, radius)
                table_id = base_id + random_offset
                
                if table_id > 0:  # Keine negativen IDs
                    self.scrape_single_table(table_id)
                    total_attempts += 1
                    
                    # Kleine Pause zwischen Requests
                    time.sleep(random.uniform(2, 5))
                    
        print(f"Clustered Scraping abgeschlossen: {total_attempts} Versuche um {len(known_ids)} bekannte IDs")
    
    def save_intermediate_data(self):
        """Zwischenspeicherung"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"bga_dataset_backup_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.scraped_data, f, ensure_ascii=False, indent=2)
            
        print(f"Zwischenspeicherung: {filename}")
    
    def export_dataset(self, format='json'):
        """Dataset exportieren"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if format == 'json':
            filename = f"bga_dataset_{timestamp}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.scraped_data, f, ensure_ascii=False, indent=2)
                
        elif format == 'csv':
            # Flache CSV für Moves
            filename = f"bga_moves_{timestamp}.csv"
            moves_data = []
            
            for game in self.scraped_data:
                for move in game['moves']:
                    move_row = {
                        'table_id': game['table_id'],
                        'game_title': game['game_info']['game_title'],
                        'move_number': move['move_number'],
                        'player_turn': move['player_turn'],
                        'raw_text': move['raw_text'],
                        'action_type': move['parsed_action']['action_type']
                    }
                    moves_data.append(move_row)
                    
            df = pd.DataFrame(moves_data)
            df.to_csv(filename, index=False, encoding='utf-8')
            
        print(f"Dataset exportiert: {filename}")
        print(f"Statistiken:")
        print(f"- Spiele: {len(self.scraped_data)}")
        print(f"- Züge gesamt: {sum(len(game['moves']) for game in self.scraped_data)}")
        print(f"- Fehlgeschlagene Tables: {len(self.failed_tables)}")
        
        return filename
    
    def cleanup(self):
        """Resources freigeben"""
        if self.driver:
            self.driver.quit()

# Hauptausführung
if __name__ == "__main__":
    # Konfiguration
    CHROMEDRIVER_PATH = "/Users/marcuskraft/Library/Mobile Documents/com~apple~CloudDocs/Arbeit/Weiterbildung/Ressourcen/repos/ValeOfEternityScraper/chromedriver"
    USER_DATA_DIR = "/Users/marcuskraft/Library/Application Support/Google/Chrome"
    
    # Scraper initialisieren (MIT Chrome-Profil für BGA-Login)
    scraper = BGAGameScraper(CHROMEDRIVER_PATH, USER_DATA_DIR)
    
    try:
        # Option 1: Bestimmten Bereich scrapen
        # scraper.scrape_table_range(724924045, 724924100)
        
        # Nacht-Lauf: Gezieltes Scraping um bekannte Vale of Eternity IDs
        scraper.setup_driver(headless=True)  # Unsichtbar für Nacht-Betrieb
        
        # Bekannte funktionierende Vale IDs
        known_vale_ids = [735334477, 733763331, 730913870, 728432065, 
                          728148578, 732886395, 724924045, 722608003,
                          726772540, 723509009, 721864985, 718443641, 718838439]
        
        print("=== NACHT-SCRAPING GESTARTET ===")
        print("Strategie: Systematisch um bekannte Vale of Eternity IDs")
        
        total_found = 0
        for base_id in known_vale_ids:
            print(f"\nScraping um ID {base_id}...")
            # 20 IDs vor und nach jeder bekannten ID
            for offset in range(-20, 21):
                table_id = base_id + offset
                if table_id > 0:
                    if scraper.scrape_single_table(table_id):
                        total_found += 1
                    time.sleep(random.uniform(3, 7))  # Längere Pausen für Stabilität
                    
            # Zwischenspeicherung nach jeder bekannten ID
            if total_found > 0:
                scraper.save_intermediate_data()
                print(f"Zwischenergebnis: {total_found} Vale-Spiele gefunden")
        
        print(f"\n=== NACHT-SCRAPING BEENDET ===")
        print(f"Gesamt gefunden: {total_found} Vale of Eternity Spiele")
        
        # Dataset exportieren
        scraper.export_dataset(format='json')
        scraper.export_dataset(format='csv')
        
    finally:
        scraper.cleanup()