import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
}
TIMEOUT = 15
MAX_PAGES = 5


def _contiene_termino(nombre, termino):
    return termino.lower().strip() in nombre.lower()


def _buscar_ardunel(termino, max_pages=MAX_PAGES):
    resultados = []
    query_encoded = quote_plus(termino)
    for page in range(1, max_pages + 1):
        try:
            url = f'https://ventas.ardunel.com.bo/busqueda?controller=search&s={query_encoded}&page={page}'
            r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
            if r.status_code != 200:
                break
            soup = BeautifulSoup(r.text, 'html.parser')
            articles = soup.select('article.product-miniature')
            if not articles:
                break
            for article in articles:
                link = article.select_one('h3.product-title a')
                if link:
                    nombre = link.get_text(strip=True)
                    if _contiene_termino(nombre, termino):
                        resultados.append({
                            'nombre': nombre,
                            'url': link.get('href', '')
                        })
        except Exception:
            break
    return resultados


def _buscar_epy(termino, max_pages=MAX_PAGES):
    resultados = []
    query_encoded = quote_plus(termino)
    for page in range(1, max_pages + 1):
        try:
            if page == 1:
                url = f'https://epyelectronica.com/?post_type=product&s={query_encoded}'
            else:
                url = f'https://epyelectronica.com/page/{page}/?post_type=product&s={query_encoded}'
            r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
            if r.status_code != 200:
                break
            soup = BeautifulSoup(r.text, 'html.parser')
            prods = soup.select('div.product-small')
            if not prods:
                break
            for prod in prods:
                link = prod.select_one('.name a')
                if link:
                    nombre = link.get_text(strip=True)
                    if _contiene_termino(nombre, termino):
                        resultados.append({
                            'nombre': nombre,
                            'url': link.get('href', '')
                        })
        except Exception:
            break
    return resultados


def _buscar_sawers(termino, max_pages=MAX_PAGES):
    resultados = []
    query_encoded = quote_plus(termino)
    for page in range(1, max_pages + 1):
        try:
            url = f'https://tienda.sawers.com.bo/buscar?search={query_encoded}&page={page}'
            r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
            if r.status_code != 200:
                break
            soup = BeautifulSoup(r.text, 'html.parser')
            divs = soup.select('div.product-layout')
            if not divs:
                break
            for div in divs:
                link = div.select_one('.caption .name a')
                if link:
                    nombre = link.get_text(strip=True)
                    if _contiene_termino(nombre, termino):
                        resultados.append({
                            'nombre': nombre,
                            'url': link.get('href', '')
                        })
        except Exception:
            break
    return resultados


def buscar_en_todas(termino):
    return {
        'ardunel': _buscar_ardunel(termino),
        'epy': _buscar_epy(termino),
        'sawers': _buscar_sawers(termino),
    }
