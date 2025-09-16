from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import csv
import time

service = Service("/Users/marcuskraft/Library/Mobile Documents/com~apple~CloudDocs/Arbeit/Weiterbildung/Ressourcen/repos/ValeOfEternityScraper/chromedriver")")  # anpassen
options = Options()
# dein normales Chrome-Profil
options.add_argument("user-data-dir=/Users/marcuskraft/Library/Application Support/Google/Chrome")
# optional: falls du ein bestimmtes Profil hast, z.B. "Profile 1"
# options.add_argument("profile-directory=Default")

driver = webdriver.Chrome(service=service, options=options)

# Pfad zum ChromeDriver (angepasst an deinen Ordner)
service = Service("/Users/marcuskraft/Library/Mobile Documents/com~apple~CloudDocs/Arbeit/Weiterbildung/Ressourcen/repos/ValeOfEternityScraper/chromedriver")
driver = webdriver.Chrome(service=service)

# URL der Spielübersicht
url = "https://boardgamearena.com/gamereview?table=724924045"
driver.get(url)

# Kurze Pause, damit die Seite vollständig geladen wird
time.sleep(5)

# Zugaktionen extrahieren
zug_aktionen_tags = driver.find_elements(By.CSS_SELECTOR, "div.gamelogreview")
zug_aktionen = [zug.text for zug in zug_aktionen_tags]

driver.quit()

# Spieler rotieren (angenommen 4 Spieler)
spieler_anzahl = 4
spielzüge = []

for i, aktion in enumerate(zug_aktionen):
    zug_nr = f"Zug {i+1}"
    spieler = f"Spieler {(i % spieler_anzahl) + 1}"
    spielzüge.append((zug_nr, spieler, aktion))

# CSV-Datei schreiben
csv_datei = "vale_of_eternity_spielzüge.csv"
with open(csv_datei, mode="w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["Zugnummer", "Spieler", "Aktion"])  # Kopfzeile
    for zug_nr, spieler, aktion in spielzüge:
        writer.writerow([zug_nr, spieler, aktion])

print(f"Fertig! {len(spielzüge)} Spielzüge wurden in '{csv_datei}' gespeichert.")
