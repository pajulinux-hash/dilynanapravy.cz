import requests
from bs4 import BeautifulSoup
import json, time, os, re

BASE_URL = "https://vseproagro.cz"

# ZDROJOVE URL — kategorie z e-shopu vseproagro.cz tykajici se brzd a naprav
START_URLS = [
    # Hlavni kategorie
    BASE_URL + "/kategorie/brzdy/",
    BASE_URL + "/kategorie/napravy-a-naboje/",
    BASE_URL + "/kategorie/kola-a-disky/",
    BASE_URL + "/kategorie/perovani-a-podvozek/",
    BASE_URL + "/kategorie/vzduchove-brzdy/",
    BASE_URL + "/kategorie/adr-colaert/",
    BASE_URL + "/kategorie/bpw-fad-kezmarok/",
]

# Povolene cesty — jen URL obsahujici tyto prefiky budou nasledovany
POVOLENE_PATHS = [
    '/kategorie/brzdy/',
    '/kategorie/napravy-a-naboje/',
    '/kategorie/kola-a-disky/',
    '/kategorie/perovani-a-podvozek/',
    '/kategorie/vzduchove-brzdy/',
    '/kategorie/adr-colaert/',
    '/kategorie/bpw-fad-kezmarok/',
]

# ============================================================
# WHITELIST — kategorizace podle nazvu produktu
# Poradi je dulezite: prioritnejsi (specifictejsi) klice jsou prvni.
# ============================================================
PRODUCT_KEYWORDS = [
    # === PRIORITA 110 — nejspecifictejsi nove kategorie ===
    (110, 'kryt bubnu', 'kryt-bubnu'),
    (110, 'kryt brzdoveho bubnu', 'kryt-bubnu'),
    (110, 'kryt brzdového bubnu', 'kryt-bubnu'),
    (110, 'nyt pro obloz', 'nyty-obloz'),
    (110, 'nýt pro obloz', 'nyty-obloz'),
    (110, 'nyty pro obloz', 'nyty-obloz'),
    (110, 'nýty pro obloz', 'nyty-obloz'),
    (110, 'cep brzdove celisti', 'cep-brzdove-celisti'),
    (110, 'čep brzdové čelisti', 'cep-brzdove-celisti'),
    (110, 'cep celisti', 'cep-brzdove-celisti'),
    (110, 'čep čelisti', 'cep-brzdove-celisti'),
    (110, 'pruzina brzdov celisti', 'pruzina-celisti'),
    (110, 'pružina brzdové čelisti', 'pruzina-celisti'),
    (110, 'pruzina celisti', 'pruzina-celisti'),
    (110, 'pružina čelisti', 'pruzina-celisti'),
    (110, 'pruzina celist', 'pruzina-celisti'),
    (110, 'pružina čelist', 'pruzina-celisti'),
    (110, 'vicko naboje', 'vicko-naboje'),
    (110, 'víčko náboje', 'vicko-naboje'),
    (110, 'vlozka sroubu kola', 'vlozka-sroubu'),
    (110, 'vložka šroubu kola', 'vlozka-sroubu'),
    (110, 'krouzek stredici', 'krouzek-stredici'),
    (110, 'kroužek středicí', 'krouzek-stredici'),
    (110, 'krouzek stredic', 'krouzek-stredici'),
    (110, 'kroužek středic', 'krouzek-stredici'),
    (110, 'gufero', 'gufero-krouzek'),
    (110, 'gufero a krouzek', 'gufero-krouzek'),
    (110, 'gufero a kroužek', 'gufero-krouzek'),
    (110, 'lozisko naprav', 'lozisko-napravy'),
    (110, 'ložisko náprav', 'lozisko-napravy'),
    (110, 'lozisko nabo', 'lozisko-napravy'),
    (110, 'ložisko nábo', 'lozisko-napravy'),
    (110, 'podlozka perova', 'podlozka-perova'),
    (110, 'podložka pérová', 'podlozka-perova'),
    (110, 'podlozka pero', 'podlozka-perova'),
    (110, 'podložka péro', 'podlozka-perova'),
    (110, 'polonaprav', 'polonaprava'),
    (110, 'polonáprav', 'polonaprava'),
    (110, 'paka brzdoveho klice', 'paka-klice'),
    (110, 'páka brzdového klíče', 'paka-klice'),
    (110, 'paka brzdov klice', 'paka-klice'),
    (110, 'páka brzdov klíče', 'paka-klice'),

    # === PRIORITA 100 — specifictejsi ===
    (100, 'vahadl naprav', 'vahadlo-napravy'),
    (100, 'vahadlo naprav', 'vahadlo-napravy'),
    (100, 'cep vahadla', 'vahadlo-napravy'),
    (100, 'čep vahadla', 'vahadlo-napravy'),
    (100, 'cep kola vahadl', 'vahadlo-napravy'),
    (100, 'čep kola vahadl', 'vahadlo-napravy'),
    (100, 'vahadl', 'dily-vahadla'),
    (100, 'buben brzdy s naboj', 'buben-s-nabojem'),
    (100, 'buben brzdy s náboj', 'buben-s-nabojem'),
    (100, 'pero listov', 'pero-listove'),
    (100, 'pera listov', 'pero-listove'),
    (100, 'cep pera', 'cepy-pouzdra'),
    (100, 'čep pera', 'cepy-pouzdra'),
    (100, 'pouzdro pera', 'cepy-pouzdra'),
    (100, 'cep kola naprav', 'cep-kola'),
    (100, 'čep kola náprav', 'cep-kola'),
    (100, 'cep kola', 'cep-kola'),
    (100, 'čep kola', 'cep-kola'),
    (100, 'paka klice', 'paka-klice'),
    (100, 'páka klíče', 'paka-klice'),
    (100, 'trmen pera', 'trmen-pera'),
    (100, 'třmen pera', 'trmen-pera'),

    # === PRIORITA 80 — hlavni terminy ===
    # Brzdy
    (80, 'buben brzdy', 'buben-brzdy'),
    (80, 'buben s naboj', 'buben-s-nabojem'),
    (80, 'buben s náboj', 'buben-s-nabojem'),
    (80, 'brzdov obloz', 'brzdove-oblozeni'),
    (80, 'brzdové obloz', 'brzdove-oblozeni'),
    (80, 'oblozeni brzd', 'brzdove-oblozeni'),
    (80, 'obložení brzd', 'brzdove-oblozeni'),
    (80, 'obloženi brzd', 'brzdove-oblozeni'),
    (80, 'brzdov destic', 'brzdove-oblozeni'),
    (80, 'brzdové destič', 'brzdove-oblozeni'),
    (70, 'obloženi ', 'brzdove-oblozeni'),
    (70, 'obložení ', 'brzdove-oblozeni'),
    (70, 'oblozeni ', 'brzdove-oblozeni'),
    (80, 'celist brzdy', 'celist-brzdy'),
    (80, 'čelist brzdy', 'celist-brzdy'),
    (80, 'celist brzdov', 'celist-brzdy'),
    (80, 'čelist brzdov', 'celist-brzdy'),
    (80, 'klic brzdy', 'klic-brzdy'),
    (80, 'klíč brzdy', 'klic-brzdy'),
    (80, 'klic brzdov', 'klic-brzdy'),
    (80, 'klíč brzdov', 'klic-brzdy'),
    (80, 'klic rozperny', 'klic-brzdy'),
    (80, 'klíč rozpěrný', 'klic-brzdy'),
    (80, 'paka brzdov', 'paka-klice'),
    (80, 'páka brzdov', 'paka-klice'),
    (80, 'brzdovy valec', 'brzdovy-valec'),
    (80, 'brzdový válec', 'brzdovy-valec'),
    (80, 'valec brzdy', 'brzdovy-valec'),
    (80, 'válec brzdy', 'brzdovy-valec'),
    (80, 'valec brzdov', 'brzdovy-valec'),
    (80, 'válec brzdov', 'brzdovy-valec'),
    (80, 'membranovy valec', 'brzdovy-valec'),
    (80, 'membránový válec', 'brzdovy-valec'),
    (80, 'brzda rucni', 'brzda-rucni'),
    (80, 'brzda ruční', 'brzda-rucni'),
    (80, 'rucni brzda', 'brzda-rucni'),
    (80, 'ruční brzda', 'brzda-rucni'),
    (80, 'membrana valc', 'membrany-valcu'),
    (80, 'membrána válc', 'membrany-valcu'),
    (80, 'nahradni dily valc', 'nd-valcu'),
    (80, 'náhradní díly válc', 'nd-valcu'),
    (80, 'opravarsk sada valc', 'nd-valcu'),
    (80, 'opravárenská sada válc', 'nd-valcu'),

    # Kolo / naboj
    (80, 'naboj kola', 'naboj-kola'),
    (80, 'náboj kola', 'naboj-kola'),
    (80, 'disk kola', 'disk-kola'),
    (80, 'sroub kola', 'srouby-kola'),
    (80, 'šroub kola', 'srouby-kola'),
    (80, 'srouby kola', 'srouby-kola'),
    (80, 'šrouby kola', 'srouby-kola'),
    (80, 'matice diskov', 'srouby-kola'),
    (80, 'matice kola', 'srouby-kola'),
    (80, 'tesneni nabo', 'naboj-kola'),
    (80, 'těsnění nábo', 'naboj-kola'),

    # Napravy - fallback obecne
    (80, 'napravy', 'napravy-obecne'),
    (80, 'nápravy', 'napravy-obecne'),
    (80, 'naprava', 'napravy-obecne'),
    (80, 'náprava', 'napravy-obecne'),
    (80, 'rameno naprav', 'napravy-obecne'),
    (80, 'rameno náprav', 'napravy-obecne'),
    (80, 'trubka naprav', 'napravy-obecne'),
    (80, 'trubka náprav', 'napravy-obecne'),
    (80, 'priruba naprav', 'napravy-obecne'),
    (80, 'příruba náprav', 'napravy-obecne'),
    (80, 'viko ramene', 'napravy-obecne'),
    (80, 'víko ramene', 'napravy-obecne'),
    (80, 'cep riditeln', 'napravy-obecne'),
    (80, 'čep řiditeln', 'napravy-obecne'),
    (80, 'pouzdro riditeln', 'napravy-obecne'),
    (80, 'pouzdro řiditeln', 'napravy-obecne'),
    (80, 'pouzdro cepu riditeln', 'napravy-obecne'),
    (80, 'pouzdro čepu řiditeln', 'napravy-obecne'),
    (80, 'tlumic riditeln', 'napravy-obecne'),
    (80, 'tlumič řiditeln', 'napravy-obecne'),
    (80, 'koncovka spojov', 'napravy-obecne'),
    (80, 'sada ulozeni tlumic', 'napravy-obecne'),
    (80, 'sada uložení tlumič', 'napravy-obecne'),

    # Vzduchove brzdy
    (80, 'ventil brzd', 'ventily-brzd'),
    (80, 'brzdovy ventil', 'ventily-brzd'),
    (80, 'brzdový ventil', 'ventily-brzd'),
    (80, 'ventil prives', 'ventily-brzd'),
    (80, 'ventil přívěs', 'ventily-brzd'),
    (80, 'ventil ovlad', 'ventily-brzd'),
    (80, 'ventil ovlád', 'ventily-brzd'),
    (80, 'ventil odvodn', 'ventily-brzd'),
    (80, 'ventil modulator', 'ventily-brzd'),
    (80, 'ventil modulátor', 'ventily-brzd'),
    (80, 'ventil prepoust', 'ventily-brzd'),
    (80, 'ventil přepoušt', 'ventily-brzd'),
    (80, 'ventil dvoj', 'ventily-brzd'),
    (80, 'ventil trojcest', 'ventily-brzd'),
    (80, 'ventil tlac', 'ventily-brzd'),
    (80, 'ventil tlač', 'ventily-brzd'),
    (80, 'ventil jednos', 'ventily-brzd'),
    (80, 'ventil reduk', 'ventily-brzd'),
    (80, 'ventil zpetn', 'ventily-brzd'),
    (80, 'ventil zpětn', 'ventily-brzd'),
    (80, 'ventil vyfuk', 'ventily-brzd'),
    (80, 'ventil rele', 'ventily-brzd'),
    (80, 'ventil relé', 'ventily-brzd'),
    (80, 'wabco', 'ventily-brzd'),
    (80, 'knorr-bremse', 'ventily-brzd'),
    (80, 'haldex', 'ventily-brzd'),
    (80, 'vzduchoj', 'vzduchojemy'),
    (80, 'rozvadec vzduch', 'rozvadece'),
    (80, 'rozvaděč vzduch', 'rozvadece'),
    (80, 'rozvadec brzd', 'rozvadece'),
    (80, 'rozvaděč brzd', 'rozvadece'),
    (80, 'regulator brzd', 'ventily-brzd'),
    (80, 'regulátor brzd', 'ventily-brzd'),
    (80, 'spojkov hlavice', 'ventily-brzd'),
    (80, 'spojková hlavice', 'ventily-brzd'),
    (80, 'hadice brzd', 'nd-valcu'),
    (80, 'brzdov hadice', 'nd-valcu'),
    (80, 'brzdová hadice', 'nd-valcu'),
    (80, 'trubka brzd', 'nd-valcu'),
    (80, 'trubka vzduch', 'nd-valcu'),
    (80, 'spona brzd', 'nd-valcu'),
    (80, 'podlozka brzd', 'nd-valcu'),
    (80, 'podložka brzd', 'nd-valcu'),
    (80, 'ulozeni brzd', 'nd-valcu'),
    (80, 'uložení brzd', 'nd-valcu'),

    # Cep svisly / vicko horni atd.
    (80, 'cep svisl', 'cep-kola'),
    (80, 'čep svisl', 'cep-kola'),
    (80, 'svisly cep', 'cep-kola'),
    (80, 'svislý čep', 'cep-kola'),
    (80, 'vicko horni', 'cep-kola'),
    (80, 'víčko horní', 'cep-kola'),
    (80, 'vicko doln', 'cep-kola'),
    (80, 'víčko doln', 'cep-kola'),
    (80, 'krouzek pojistn', 'cepy-pouzdra'),
    (80, 'kroužek pojistn', 'cepy-pouzdra'),
    (80, 'krouzek navarn', 'cepy-pouzdra'),
    (80, 'kroužek navarn', 'cepy-pouzdra'),

    # Obecne pruziny
    (80, 'pruzina talirov', 'nd-valcu'),
    (80, 'pružina talířov', 'nd-valcu'),
    (80, 'pruzina pridavn', 'nd-valcu'),
    (80, 'pružina přídavn', 'nd-valcu'),
    (80, 'pruzina vratn', 'pruzina-celisti'),
    (80, 'pružina vratn', 'pruzina-celisti'),

    # === PRIORITA 60 — fallback zachytavace ===
    (60, 'brzd', 'brzdove-oblozeni'),
    (60, 'obloz', 'brzdove-oblozeni'),
    (60, 'valec', 'brzdovy-valec'),
    (60, 'buben', 'buben-brzdy'),
    (60, 'celist', 'celist-brzdy'),
    (60, 'čelist', 'celist-brzdy'),
    (60, 'naboj', 'naboj-kola'),
    (60, 'náboj', 'naboj-kola'),
    (60, 'lozisk', 'lozisko-napravy'),
    (60, 'ložisk', 'lozisko-napravy'),
    (60, 'pouzdro', 'cepy-pouzdra'),
    (60, 'cep', 'cep-kola'),
    (60, 'čep', 'cep-kola'),
    (60, 'pero', 'pero-listove'),
    (60, 'ventil', 'ventily-brzd'),
    (60, 'sroub', 'srouby-kola'),
    (60, 'šroub', 'srouby-kola'),
    (60, 'matice', 'srouby-kola'),
    (60, 'disk', 'disk-kola'),
]

# Blacklist — produkty mimo tema (nepatri do brzd ani naprav)
BLACKLIST_KEYWORDS = [
    # Tazne ustroji
    'tazna oj', 'tažná oj',
    'oje tazn', 'oje tažn',
    'oko tazne', 'oko tažné',
    'oko zavesn', 'oko závěsn',
    'tazne oko', 'tažné oko',
    'deska pod tazn', 'deska pod tažn',
    'ringfeder', 'jost kz',
    'cep kralovsk', 'čep královsk',

    # Hydraulika / zvedaky
    'zvedak', 'zvedák',
    'manzeta zvedak', 'manžeta zvedák',
    'manzeta hydraul', 'manžeta hydraul',
    'manzeta kozen', 'manžeta kožen',
    'ulozeni zvedak', 'uložení zvedák',
    'hydraul',

    # Prislusenstvi (bocnice, blatniky, ram)
    'bocnice', 'bočnice',
    'blatnik', 'blatník',
    'ram podvoz', 'rám podvoz',
    'ram horni', 'rám horní',
    'ram doln', 'rám dolní',
    'drzak rezerv', 'držák rezerv',
    'bedna', 'kanystr',
    'klin zaklad', 'klín zaklád',
    'nastav', 'nástav',

    # Znaceni / svetla / elektro
    'trojuhelnik', 'trojúhelník',
    'konektor', 'adapter', 'adaptér',
    'kabel propojov', 'zastrck', 'zástrčk',
    'svitiln', 'svítiln', 'majak', 'maják',
    'odrazk', 'odrážk', 'reflexn',
    'tabulka', 'stitek', 'štítek', 'samolepk',
    'nabijeck', 'nabíječk',
    'topen', 'vymenik', 'výměník',

    # Vyvevy
    'vyvev', 'vývěv', 'perrot', 'lopatk', 'dyza', 'dýza',
    'lamela vyvev', 'lamela vývěv',
    'tryska', 'sifon', 'sifón',

    # Jine
    'kardan', 'hridel kardan', 'hřídel kardan',
    'tocna', 'točna',
    'kohout', 'hadice propojov',
    'zabezpeceni nakladu', 'zabezpečení nákladu',
    'zaves sada', 'závěs sada',
    'hlavice spojov',
    'kapatk', 'kápátk',
    'katalog',

    # Generic spojovaci material bez kontextu kola/brzdy
    'sroub m ', 'šroub m ',
    'matice m16x', 'matice m20x', 'matice m24x', 'matice m30x',
]

def categorize_product(name, subtitle=''):
    text = (name + ' ' + subtitle).lower()
    for bl in BLACKLIST_KEYWORDS:
        if bl in text:
            return None
    best_priority = 0
    best_cat = None
    for priority, keyword, cat_id in PRODUCT_KEYWORDS:
        if keyword in text and priority > best_priority:
            best_priority = priority
            best_cat = cat_id
    return best_cat

def is_allowed_url(url):
    """Zkontroluje zda URL patri do povolenych kategorii."""
    for path in POVOLENE_PATHS:
        if path in url:
            return True
    return False

def detect_stock(text):
    """Detekce dostupnosti z textu produktove karty."""
    text_lower = text.lower()
    if 'skladem' in text_lower:
        return 'skladem'
    elif 'na dotaz' in text_lower:
        return 'na-dotaz'
    return 'na-dotaz'

def extract_fimas_code(text):
    """Extrahuje FIMAS kod z textu."""
    m = re.search(r'FIMAS\s+(\d[\d\s]*\d)', text)
    if m:
        return m.group(1).replace(' ', '')
    return ''

# Znacky pouzivane na vseproagro.cz jako labely na produktovych kartach
BRAND_LABELS = ['ADR', 'BPW', 'FIMAS', 'ZDT', 'FAD', 'Kežmarok', 'KEŽMAROK',
                'Colaert', 'COLAERT', 'WABCO', 'KNORR', 'HALDEX']

def clean_brand_prefix(name):
    """Odstrani znackovy label slepeny k nazvu produktu.
    Napr. 'ADRBrzdová čelist...' -> 'Brzdová čelist...'
    """
    for brand in BRAND_LABELS:
        if name.startswith(brand) and len(name) > len(brand):
            rest = name[len(brand):]
            # Pokud dalsi znak neni mezera, znacka se slepila s nazvem
            if rest[0] != ' ':
                return rest
    return name

print("=" * 60)
print("  ROBOT DILY NA NAPRAVY v7 (vseproagro.cz)")
print("=" * 60)

h = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
queue = START_URLS.copy()
visited = set()
products = {}
pages = 0
errors = 0
vyrazeno = 0
nekategorizovano = 0

while queue:
    url = queue.pop(0)
    if url in visited:
        continue
    visited.add(url)
    pages += 1
    short = url.replace(BASE_URL, '')[:60]
    print(f"[{pages:3d}] {short}")

    try:
        r = requests.get(url, headers=h, timeout=20)
        r.encoding = 'utf-8'
        if r.status_code != 200:
            print(f"      HTTP {r.status_code}")
            errors += 1
            continue

        soup = BeautifulSoup(r.text, 'html.parser')

        # --- 1) Hledame produktove odkazy /produkt/slug/ ---
        product_links = set()
        for a in soup.find_all('a', href=True):
            href = a['href']
            if '/produkt/' in href:
                full = href if href.startswith('http') else BASE_URL + href
                product_links.add(full)

        na_strance_ok = 0
        na_strance_vyrazeno = 0
        na_strance_nekat = 0

        if product_links:
            # Parsujeme produkty — hledame kontejnery kolem odkazu na produkt
            # Strategie: najdeme vsechny <a> s /produkt/ a jejich rodicovske elementy
            seen_on_page = set()

            for a in soup.find_all('a', href=True):
                href = a['href']
                if '/produkt/' not in href:
                    continue
                full_url = href if href.startswith('http') else BASE_URL + href
                # Normalizace URL
                full_url = full_url.rstrip('/')
                if full_url in seen_on_page or full_url in products:
                    continue

                # Ziskej text jen z <a> tagu, ne z okoli
                # Ale nejdriv zkus najit v <a> jen textovy obsah (bez img alt)
                raw_name = ''
                for child in a.children:
                    if hasattr(child, 'name'):
                        # Je to tag - preskoc img (alt text nechceme)
                        if child.name != 'img':
                            raw_name += child.get_text(strip=True)
                    else:
                        raw_name += str(child).strip()
                raw_name = raw_name.strip()
                if not raw_name:
                    raw_name = a.get_text(strip=True)

                if not raw_name or len(raw_name) < 3:
                    continue
                # Preskoc obrazkove linky
                if raw_name == 'Fotografii připravujeme':
                    continue

                # Odstran slepeny brand prefix
                name = clean_brand_prefix(raw_name)

                seen_on_page.add(full_url)

                # Najdi rodicovsky kontejner (li, div, article)
                container = a
                for _ in range(6):
                    parent = container.parent
                    if parent and parent.name in ('li', 'div', 'article', 'section'):
                        container = parent
                        # Zastavime se u dostatecne velkeho kontejneru
                        container_text = container.get_text(' ', strip=True)
                        if len(container_text) > 50 and ('Kč' in container_text or 'FIMAS' in container_text):
                            break
                    else:
                        break

                container_text = container.get_text(' ', strip=True)

                # Subtitle / kompatibilita — hledame "Pro:" text
                subtitle = ''
                pro_match = re.search(r'Pro:\s*(.+?)(?=FIMAS|Dostupnost|\d+[\s,]+\d+\s*Kč|$)', container_text)
                if pro_match:
                    subtitle = pro_match.group(1).strip()

                # FIMAS kod
                fimas_code = extract_fimas_code(container_text)
                if fimas_code:
                    subtitle = (subtitle + ' ' + fimas_code).strip() if subtitle else fimas_code

                # Kategorizace
                cat_id = categorize_product(name, subtitle)
                if cat_id is None:
                    na_strance_vyrazeno += 1
                    continue
                if cat_id == '':
                    na_strance_nekat += 1
                    continue

                # Obrazek
                img_url = ""
                imgs = container.find_all('img')
                for img in imgs:
                    src = img.get('src', '') or img.get('data-src', '')
                    if src and 'bez-fotky' not in src and not src.startswith('data:'):
                        img_url = src if src.startswith('http') else BASE_URL + src
                        break

                # Dostupnost
                stock = detect_stock(container_text)

                products[full_url] = {
                    "id": str(len(products) + 1),
                    "name": name,
                    "subtitle": subtitle,
                    "category": cat_id,
                    "stock": stock,
                    "image": img_url,
                    "url": full_url
                }
                na_strance_ok += 1

        vyrazeno += na_strance_vyrazeno
        nekategorizovano += na_strance_nekat

        if na_strance_ok > 0 or na_strance_vyrazeno > 0:
            status = f"      +{na_strance_ok} produktu"
            if na_strance_vyrazeno:
                status += f", -{na_strance_vyrazeno} vyrazeno"
            if na_strance_nekat:
                status += f", ?{na_strance_nekat} bez kategorie"
            print(status)

        # --- 2) Hledame odkazy na podkategorie ---
        for a in soup.find_all('a', href=True):
            hr = a['href']
            full = hr if hr.startswith('http') else BASE_URL + hr
            # Normalizace
            if not full.endswith('/'):
                full += '/'
            # Jen kategorie, ne produkty
            if '/kategorie/' in full and '/produkt/' not in full:
                if is_allowed_url(full) and full not in visited and full not in queue:
                    queue.append(full)

        # --- 3) Paginace — hledame ?page= nebo ?strana= ---
        for a in soup.find_all('a', href=True):
            hr = a['href']
            if 'page=' in hr or 'strana=' in hr:
                full = hr if hr.startswith('http') else BASE_URL + hr
                if is_allowed_url(full) and full not in visited and full not in queue:
                    queue.append(full)

        time.sleep(0.3)

    except Exception as e:
        print(f"      ERROR: {e}")
        errors += 1

# Renumber IDs
result = list(products.values())
for i, p in enumerate(result, 1):
    p['id'] = str(i)

stats = {}
stock_stats = {'skladem': 0, 'na-dotaz': 0}
for p in result:
    stats[p['category']] = stats.get(p['category'], 0) + 1
    stock_stats[p.get('stock', 'na-dotaz')] = stock_stats.get(p.get('stock', 'na-dotaz'), 0) + 1

s_foto = sum(1 for p in result if p.get('image'))

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data.json')
with open(path, 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=4)

print()
print("=" * 60)
print(f"  HOTOVO!")
print(f"  Produktu: {len(result)} (s fotkou: {s_foto})")
print(f"  Skladem: {stock_stats.get('skladem', 0)}, Na dotaz: {stock_stats.get('na-dotaz', 0)}")
print(f"  Vyrazeno (mimo tema): {vyrazeno}")
print(f"  Nekategorizovano: {nekategorizovano}")
print(f"  Stranek: {pages}, chyb: {errors}")
print(f"  Kategorii: {len(stats)}")
print("-" * 60)
for c, n in sorted(stats.items(), key=lambda x: -x[1]):
    print(f"  {c:30s} {n:4d}")
print("=" * 60)
