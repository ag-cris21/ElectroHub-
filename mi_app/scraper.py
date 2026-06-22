import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
}
TIMEOUT = 15
MAX_PAGES = 5


def _contiene_termino(nombre, termino):
    nombre = nombre.lower().strip()
    termino = termino.lower().strip()
    tokens = termino.split()
    if len(tokens) == 1:
        return termino in nombre
    for token in tokens:
        if token not in nombre:
            return False
    return True


def _parsear_precio_bs(texto):
    texto = texto.replace('.', '').replace(',', '.').strip()
    m = re.search(r'(\d+\.?\d*)', texto)
    if m:
        return float(m.group(1))
    return 0.0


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
                link = article.select_one('h3.product-title a') or article.select_one('h3 a')
                if link:
                    nombre = link.get_text(strip=True)
                    if _contiene_termino(nombre, termino):
                        img_tag = article.select_one('img')
                        imagen = img_tag.get('data-src') or img_tag.get('src') or '' if img_tag else ''
                        precio_el = article.select_one('span.price')
                        precio_texto = precio_el.get_text(strip=True) if precio_el else ''
                        precio_num = _parsear_precio_bs(precio_texto)
                        resultados.append({
                            'nombre': nombre,
                            'url': link.get('href', ''),
                            'imagen': imagen,
                            'precio': precio_texto,
                            'precio_num': precio_num,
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
                        img_tag = prod.select_one('img')
                        imagen = img_tag.get('data-src') or img_tag.get('src') or '' if img_tag else ''
                        resultados.append({
                            'nombre': nombre,
                            'url': link.get('href', ''),
                            'imagen': imagen,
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
                        img_tag = div.select_one('img')
                        imagen = img_tag.get('data-src') or img_tag.get('src') or '' if img_tag else ''
                        resultados.append({
                            'nombre': nombre,
                            'url': link.get('href', ''),
                            'imagen': imagen,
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
