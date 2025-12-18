import instaloader
import json
import time
import re

# --- PODEŠAVANJA ---
TARGET_PROFILE = "poreklo_reci" # <--- ZAMENI SA TVOJIM PROFILOM
JSON_FILENAME = "recnik.json"

def clean_caption(caption):
    """
    Pokušava da očisti tekst:
    1. Prva linija je obično REČ.
    2. Ostatak je definicija.
    3. Briše hashtagove na kraju.
    """
    if not caption:
        return {"word": "Nepoznato", "definition": ""}
    
    # Razdvajanje na linije
    lines = [line.strip() for line in caption.split('\n') if line.strip()]
    
    if not lines:
        return {"word": "Nepoznato", "definition": ""}

    # Pretpostavka: Prva linija je Reč
    word = lines[0]
    
    # Ostatak je definicija (spajamo ostale linije, osim onih koje počinju sa #)
    definition_lines = [l for l in lines[1:] if not l.startswith('#')]
    definition = " ".join(definition_lines)

    # Dodatno čišćenje reči od tačaka ili dvotačaka ako ih ima
    word = word.replace(":", "").replace(".", "").upper()

    return {"word": word, "definition": definition}

# --- GLAVNI DEO ---
L = instaloader.Instaloader(
    download_pictures=False,
    download_videos=False,
    download_video_thumbnails=False,
    download_geotags=False,
    download_comments=False,
    save_metadata=False,
    compress_json=False
)

# Opciono: Login
# L.login("tvoj_username", "tvoja_sifra")

print(f"--- Skupljam reči sa: {TARGET_PROFILE} ---")

words_collection = []

try:
    profile = instaloader.Profile.from_username(L.context, TARGET_PROFILE)
    
    count = 0
    for post in profile.get_posts():
        # Preskačemo postove bez teksta
        if not post.caption:
            continue

        # Parsiranje teksta
        parsed = clean_caption(post.caption)
        
        entry = {
            "id": post.shortcode,
            "word": parsed['word'],
            "definition": parsed['definition'],
            "original_caption": post.caption, # Čuvamo i original za svaki slučaj
            "date": str(post.date_local.date()),
            "likes": post.likes,
            "url": f"https://www.instagram.com/p/{post.shortcode}/" # Link ka originalnom postu
        }
        
        words_collection.append(entry)
        count += 1
        print(f"[{count}] Obrađeno: {parsed['word']}")
        
        # Mala pauza je i dalje potrebna, ali manja jer ne skidamo fajlove
        if count % 10 == 0:
            print("Pravim malu pauzu...")
            time.sleep(2) 

except Exception as e:
    print(f"Greška: {e}")

# Sortiranje: Najnovije reči prve (ili po lajkovima ako promeniš key)
words_collection.sort(key=lambda x: x['date'], reverse=True)

# Čuvanje
with open(JSON_FILENAME, 'w', encoding='utf-8') as f:
    json.dump(words_collection, f, ensure_ascii=False, indent=2)

print(f"--- GOTOVO! Skupljeno {len(words_collection)} reči u '{JSON_FILENAME}' ---")