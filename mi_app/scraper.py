import os
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept-Language': 'es-BO,es;q=0.9',
}
TIMEOUT = 15


def _precio_a_numero(precio):
    if not precio or precio == 'Ver tienda':
        return None
    s = precio.replace('Bs.', '').replace('Bs', '').replace(',', '.').strip()
    try:
        return float(s) if s else None
    except ValueError:
        return None


def _contiene_termino(nombre, termino):
    return termino.lower().strip() in nombre.lower()


# ── ArduNel ──────────────────────────────────────────────────────────────────

def buscar_ardunel(termino, max_pages=5):
    resultados = []
    page = 1
    while page <= max_pages:
        url = (
            f'https://ventas.ardunel.com.bo/busqueda'
            f'?controller=search&s={quote_plus(termino)}&page={page}'
        )
        try:
            resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, 'html.parser')
            articles = soup.select('article.product-miniature')
            if not articles:
                break
            encontrados_en_pagina = 0
            for article in articles:
                link = article.select_one('h3.product-title a')
                if not link:
                    link = article.select_one('h3 a')
                if not link:
                    continue
                nombre = link.get_text(strip=True)
                if not nombre:
                    continue
                if not _contiene_termino(nombre, termino):
                    continue
                prod_url = link.get('href', '')
                img_tag = article.select_one('img')
                imagen = ''
                if img_tag:
                    imagen = img_tag.get('data-src') or img_tag.get('src') or ''
                precio_tag = (
                    article.select_one('span.price')
                    or article.select_one('.price')
                )
                precio_raw = precio_tag.get_text(strip=True) if precio_tag else 'Ver tienda'
                precio = re.sub(r'\s+', ' ', precio_raw).strip()
                resultados.append({
                    'nombre': nombre,
                    'url': prod_url,
                    'precio': precio,
                    'precio_num': _precio_a_numero(precio),
                    'imagen': imagen,
                })
                encontrados_en_pagina += 1
            if encontrados_en_pagina == 0 and len(articles) < 12:
                break
            page += 1
        except Exception:
            break
    return resultados


# ── EPY Electrónica ──────────────────────────────────────────────────────────

def _crear_sesion_epy():
    session = requests.Session()
    session.headers.update(HEADERS)
    return session


def _login_epy(session):
    username = 'c.a.alessandro2004@gmail.com'
    password = '21prueba-consulta'
    try:
        r = session.get('https://epyelectronica.com/mi-cuenta/', timeout=TIMEOUT)
        soup = BeautifulSoup(r.text, 'html.parser')
        nonce = soup.select_one('input#woocommerce-login-nonce')
        if not nonce:
            return False
        r2 = session.post('https://epyelectronica.com/mi-cuenta/', data={
            'username': username,
            'password': password,
            'rememberme': 'forever',
            'woocommerce-login-nonce': nonce.get('value', ''),
            '_wp_http_referer': '/mi-cuenta/',
            'login': 'Acceso',
        }, timeout=TIMEOUT, allow_redirects=True)
        soup2 = BeautifulSoup(r2.text, 'html.parser')
        body = soup2.body
        if body and 'user-logged-in' in body.get('class', []):
            return True
        ck = session.cookies.get_dict()
        return any(k.startswith('wordpress_logged_in') for k in ck.keys())
    except Exception:
        return False


def buscar_epy(termino, max_pages=5):
    resultados = []
    session = _crear_sesion_epy()
    logged_in = _login_epy(session)
    page = 1
    while page <= max_pages:
        base = 'https://epyelectronica.com'
        if page > 1:
            url = f'{base}/page/{page}/?post_type=product&s={quote_plus(termino)}'
        else:
            url = f'{base}/?post_type=product&s={quote_plus(termino)}'
        try:
            resp = session.get(url, timeout=TIMEOUT)
            if resp.status_code != 200:
                if page == 1:
                    break
                return resultados
            soup = BeautifulSoup(resp.text, 'html.parser')
            if 'Database Error' in soup.title.string if soup.title else '':
                break
            products = soup.select('div.product-small')
            if not products:
                break
            for prod in products:
                link = prod.select_one('.name a, .woocommerce-loop-product__title a')
                if not link:
                    continue
                nombre = link.get_text(strip=True)
                if not _contiene_termino(nombre, termino):
                    continue
                prod_url = link.get('href', '')
                img_tag = prod.select_one('img')
                imagen = ''
                if img_tag:
                    imagen = img_tag.get('data-src') or img_tag.get('src') or ''
                precio = 'Ver tienda'
                if logged_in:
                    precio_tag = (
                        prod.select_one('.price-wrapper .price')
                        or prod.select_one('.price')
                    )
                    if precio_tag:
                        raw = precio_tag.get_text(strip=True)
                        if raw:
                            raw = raw.replace('\xa0', ' ')
                            precio = re.sub(r'\s+', ' ', raw).strip()
                resultados.append({
                    'nombre': nombre,
                    'url': prod_url,
                    'precio': precio,
                    'precio_num': _precio_a_numero(precio),
                    'imagen': imagen,
                })
            page += 1
        except Exception:
            break
    return resultados


# ── Sawers ───────────────────────────────────────────────────────────────────

def _login_sawers(session):
    try:
        resp = session.post('https://tienda.sawers.com.bo/login',
            data={'email': 'proyecto@gmail.com', 'password': 'proyecto1'},
            timeout=TIMEOUT, allow_redirects=True)
        return 'mi-cuenta' in resp.url or 'account' in resp.url
    except Exception:
        return False


def buscar_sawers(termino, max_pages=5):
    resultados = []
    session = requests.Session()
    session.headers.update(HEADERS)
    if not _login_sawers(session):
        return resultados
    page = 1
    while page <= max_pages:
        url = f'https://tienda.sawers.com.bo/buscar?search={quote_plus(termino)}&page={page}'
        try:
            resp = session.get(url, headers=HEADERS, timeout=TIMEOUT)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, 'html.parser')
            divs = soup.select('div.product-layout')
            if not divs:
                break
            for div in divs:
                link = div.select_one('.caption .name a')
                if not link:
                    continue
                nombre = link.get_text(strip=True)
                if not _contiene_termino(nombre, termino):
                    continue
                prod_url = link.get('href', '')
                img_tag = div.select_one('img')
                imagen = ''
                if img_tag:
                    imagen = img_tag.get('data-src') or img_tag.get('src') or ''
                precio_tag = div.select_one('.price') or div.select_one('.price-new')
                precio_raw = precio_tag.get_text(strip=True) if precio_tag else 'Ver tienda'
                precio = re.sub(r'\s+', ' ', precio_raw).strip()
                resultados.append({
                    'nombre': nombre,
                    'url': prod_url,
                    'precio': precio,
                    'precio_num': _precio_a_numero(precio),
                    'imagen': imagen,
                })
            page += 1
        except Exception:
            break
    return resultados


# ── Unificada ────────────────────────────────────────────────────────────────

def buscar_en_todas(termino):
    return {
        'ardunel': buscar_ardunel(termino),
        'epy': buscar_epy(termino),
        'sawers': buscar_sawers(termino),
    }
