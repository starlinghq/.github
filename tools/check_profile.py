"""Offline by default. Run from the repository root with Python 3.10+."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ORG = 'https://github.com/starlinghq/'
RAW = 'https://raw.githubusercontent.com/starlinghq/'
HOSTS = {'github.com', 'camo.githubusercontent.com', 'api.github.com', 'raw.githubusercontent.com',
         'www.nuget.org', 'api.nuget.org', 'img.shields.io', 'huggingface.co',
         'starling.rocks', 'www.contributor-covenant.org', 'www.mozilla.org'}


class Inventory(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.links = set()
        self.banners = []
        self.feed(source)
        self.links.update(re.findall(r'\]\(<?([^\s)>]+)', source))
        self.links.update(re.findall(r'^\[[^\]]+\]:\s*([^\s]+)', source, re.M))
        self.links.update(re.findall(r'(?<!["(])https?://[^\s<>"\]]+', source))
        self.links = {x.rstrip('.,') for x in self.links}

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        for key in ('href', 'src', 'srcset'):
            if data.get(key):
                self.links.update(v.strip().split()[0] for v in data[key].split(',') if v.strip())
        if tag == 'source' or 'banner-' in data.get('src', ''):
            self.banners.append((tag, data.get('media'), data.get('srcset') or data.get('src')))


def inventory(root):
    root = root.resolve()
    errors, urls = [], set()
    for name in ['README.md', 'profile/README.md', 'CODE_OF_CONDUCT.md']:
        path = root / name
        doc = Inventory(path.read_text(encoding='utf8'))
        for link in sorted(doc.links):
            target = urlsplit(link)
            if target.scheme or target.netloc:
                if target.scheme != 'https' or target.netloc not in HOSTS:
                    errors.append('unreviewed destination ' + link)
                else:
                    urls.add(link)
            elif target.path:
                base = root if link.startswith('/') else path.parent
                local = (base / unquote(target.path).lstrip('/')).resolve()
                if not local.is_relative_to(root) or not local.exists():
                    errors.append(f'{name}: missing or outside repository {link}')
        if name == 'profile/README.md':
            prefix = RAW + '.github/main/profile/banner-'
            if doc.banners != [('source', '(prefers-color-scheme: dark)', prefix+'dark.svg'),
                               ('img', None, prefix+'light.svg')]:
                errors.append('wrong banner theme or path')
    for theme in ('light', 'dark'):
        file = root / 'profile' / f'banner-{theme}.svg'
        try:
            svg = ET.parse(file).getroot()
            if svg.tag != '{http://www.w3.org/2000/svg}svg' or svg.get('viewBox') != '0 0 1280 400':
                errors.append(f'invalid {theme} banner')
        except (OSError, ET.ParseError) as exc:
            errors.append(f'{theme} banner: {exc}')
    return urls, errors


class PublicOnly(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urlsplit(newurl).netloc not in HOSTS or urlsplit(newurl).scheme != 'https':
            raise ValueError('unreviewed redirect ' + newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url):
    if urlsplit(url).netloc not in HOSTS or urlsplit(url).scheme != 'https':
        raise ValueError('unreviewed URL')
    for attempt in range(3):
        try:
            request = Request(url, headers={'User-Agent': 'StarlingHQ-profile-check/1.0'})
            with build_opener(PublicOnly).open(request, timeout=12) as response:
                return response.url, response.read(8_000_000)
        except (URLError, TimeoutError, OSError) as exc:
            if attempt == 2 or isinstance(exc, HTTPError) and exc.code < 500 and exc.code not in (408, 429):
                raise
            time.sleep(1 + attempt)


def probe(item):
    url, marker = item
    try:
        final, data = fetch(url)
        fragment = unquote(urlsplit(url).fragment)
        if urlsplit(final).path == '/login':
            return 'AUTH ' + url
        if fragment and not any(f'id="{p}{fragment}"'.encode() in data for p in ('', 'user-content-')):
            raise ValueError('missing heading')
        if not data or marker and marker.encode() not in data:
            raise ValueError('missing ' + marker)
        if url.startswith('https://img.shields.io') and re.search(b'invalid|not found|inaccessible', data, re.I):
            raise ValueError('badge error')
        return 'OK ' + url + (' -> ' + final if final != url else '')
    except Exception as exc:
        return f'FAIL {url} {exc}'


def maturity(catalog):
    return {row.split(']')[0][3:]: row.split('|')[3].strip()
            for row in catalog.splitlines() if row.startswith('| [')}


def verify_scope(lock, catalog, records):
    errors = []
    if maturity(catalog) != lock['profiles']:
        errors.append('profile IDs or maturities differ from tagged catalog')
    for package, claims in lock['capabilities'].items():
        blocks = re.split(r'ProfileId = "([^"]+)"', records[package])
        by_id = dict(zip(blocks[1::2], blocks[2::2]))
        for key, expected in claims.items():
            body = by_id.get(key, '')
            level = lock['profiles'][key].capitalize()
            if 'Maturity = ProfileMaturity.' + level + ',' not in body:
                errors.append('maturity mismatch ' + key)
            for field, value in expected.items():
                if not re.search(r'\["' + re.escape(field) + r'"\] = Status\.' + re.escape(value) + r'\b', body):
                    errors.append(f'{key}: expected {field}={value}')
    return errors


def offline(root, lock):
    links, errors = inventory(root)
    for url in sorted(links.symmetric_difference(lock['links'])):
        errors.append('link differs from inventory ' + url)
    source = (root / 'profile/README.md').read_text(encoding='utf8')
    if sha256(source.encode()).hexdigest() != lock['review_sha256']:
        errors.append('profile changed: review exact copy, packages and claim scope')
    for package in re.findall(r'\bStarlings\.[A-Za-z0-9.]+', source):
        if package.rstrip('.') not in {'Starlings.Models', *lock['packages']}:
            errors.append('unverified package ' + package)
    if 'Every repo ships' in source:
        errors.append('scope llms.txt to repositories with verified files')
    return links, errors


def live(links, lock):
    from html import unescape
    targets = dict.fromkeys(links, '')
    targets.update(lock['sources'])
    for package, version in lock['packages'].items():
        targets[f'https://api.nuget.org/v3-flatcontainer/{package.lower()}/index.json'] = f'"{version}"'
    errors = []
    with ThreadPoolExecutor(5) as pool:
        for result in pool.map(probe, sorted(targets.items())):
            if result.startswith('FAIL https://img.shields.io/') and '403' in result:
                print('BLOCKED direct, checking GitHub proxy:', result)
            elif result.startswith('FAIL') or (result.startswith('AUTH') and '/issues/new' not in result):
                errors.append(result)
            else:
                print(result)

    def supplemental(url):
        try:
            return fetch(url)[1].decode()
        except Exception as exc:
            errors.append(f'FAIL {url} {exc}')
            return None

    markup = supplemental(ORG.rstrip('/'))
    if markup is not None:
        images = re.findall(r'<img [^>]*src="(https://camo.githubusercontent\.com/[^"]+)"[^>]*data-canonical-src="([^"]+)"', markup)
        proxy = {unescape(url): src for src, url in images}
        for url, title in lock['badges'].items():
            if url not in proxy:
                errors.append('missing rendered badge ' + url)
                continue
            badge = supplemental(proxy[url])
            if badge is None:
                continue
            if f'<title>{title}</title>' not in badge:
                errors.append('rendered badge mismatch ' + url)
            else:
                print('OK rendered badge', title)

    base = RAW + 'starling/' + lock['tag'] + '/'
    catalog = supplemental(base + 'docs/catalog/README.md')
    records = {pkg: supplemental(base + 'ai-dotnet/src/' + pkg + '/ProfileCapabilities.g.cs')
               for pkg in lock['capabilities']}
    if catalog is not None and None not in records.values():
        errors.extend(verify_scope(lock, catalog, records))
    return errors


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live', action='store_true')
    args = parser.parse_args()
    lock = json.loads((ROOT / 'tools/profile.json').read_text())
    links, errors = offline(ROOT, lock)
    for url in sorted(links):
        print('LINK', url)
    if args.live and not errors:
        try:
            errors += live(links, lock)
        except Exception as exc:
            errors.append('incomplete public verification: ' + str(exc))
    for error in errors:
        print('ERROR', error)
    print('live' if args.live else 'offline', len(links), 'destinations,', len(errors), 'errors')
    raise SystemExit(bool(errors))
