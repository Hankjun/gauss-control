"""Connect related Gauss Control pages with direct, localized HTML links."""
import argparse
from collections import defaultdict
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit

ORIGIN = 'https://www.gauss-control.net'
LANGUAGES = ('', '/zh', '/es')
COPY = {
    '': ('Related pages', 'Browse Gauss Control news', 'Article in English'),
    '/zh': ('相关内容', '查看高思新闻', '英文文章'),
    '/es': ('Contenido relacionado', 'Ver noticias de Gauss Control', 'Artículo en inglés'),
}
NEWS_DENOMINATION = {
    '': 'Find company updates and project deliveries in the Gauss Control news archive.',
    '/zh': '在高思新闻存档中查阅公司动态与项目交付。',
    '/es': 'Consulte las novedades de la empresa y las entregas de proyectos en el archivo de noticias en inglés.',
}
LINK = re.compile(r'<a\b(?P<before>[^>]*?\bhref=")(?P<href>[^"]*)(?P<after>"[^>]*>)(?P<body>.*?)</a>', re.I | re.S)
RELATED = re.compile(r'<section class="section prose site-related-links"[^>]*>.*?</section>', re.S)
FAMILIES = {
    'processes/carburizing': ('knowledge/carbon-potential-control', 'knowledge/library/gas-carburizing-principle', 'knowledge/library/carbon-potential-calculation-methods'),
    'processes/nitriding': ('knowledge/nitriding-potential', 'knowledge/library/gas-nitriding-kn', 'knowledge/library/hydrogen-probe-kn-measurement'),
    'processes/nitrocarburizing': ('knowledge/library/ferritic-nitrocarburizing', 'knowledge/library/compound-layer-diffusion-zone', 'products/nitromate-h2'),
    'processes/annealing': ('knowledge/library/wire-tube-annealing-atmosphere', 'knowledge/library/heat-treatment-atmosphere-types'),
    'processes/hardening': ('knowledge/library/heat-treatment-defects', 'knowledge/library/bearing-heat-treatment', 'knowledge/selecting-a-control-system'),
    'products/carbmate-18': ('knowledge/carbon-potential-control', 'knowledge/library/case-depth-prediction-simulation', 'knowledge/library/carburizing-simulation-software'),
    'products/nitromate-18': ('knowledge/nitriding-potential', 'knowledge/library/gas-nitriding-kn'),
    'products/nitromate-h2': ('knowledge/library/hydrogen-probe-kn-measurement', 'knowledge/library/hydrogen-probe-thermal-conductivity', 'products/videos'),
    'products/endomate': ('knowledge/library/endothermic-gas-principle', 'knowledge/library/rx-generator-structure', 'knowledge/library/rx-generator-sizing'),
    'products/faa-b': ('knowledge/library/three-gas-analyzer-ndir', 'knowledge/library/portable-vs-fixed-analyzer', 'knowledge/library/analyzer-calibration'),
    'products/gs2025-scada': ('knowledge/library/heat-treatment-data-traceability', 'knowledge/library/equipment-monitoring-alarms'),
}
NEWS = {
    'B9wE7PxW': ('applications/wire-tube', 'products/endomate'),
    'B8LnjEVB': ('applications/automotive', 'knowledge/library/cqi-9-overview'),
    'b7ZRY4PW': ('applications/automotive', 'knowledge/library/cqi-9-overview'),
    'Bddy87pB': ('processes/nitriding', 'products/nitromate-18'),
    'WqLn911N': ('processes/nitriding', 'products/nitromate-18'),
    'BG64jakb': ('products/endomate',),
    'WkLe5LRb': ('products/endomate',),
    'BAwvl1OW': ('products/endomate', 'knowledge/library/dual-endo-generator'),
    'bydE1K4W': ('products/endomate', 'knowledge/library/endothermic-gas-principle'),
    'Bxy0RV2N': ('products/endomate', 'knowledge/library/endothermic-gas-principle'),
    'WedD8d3N': ('knowledge/library/heat-treatment-mes',),
    'BOkp7njB': ('knowledge/library/heat-treatment-mes',),
    'BXZVVkMW': ('knowledge/library/heat-treatment-mes',),
    'b0XmKvRb': ('knowledge/library/heat-treatment-mes',),
    'byRmQamB': ('about',),
    'bL4Gjdyb': ('about',),
}
MUBEA_CASE = '/knowledge/news/B9wE7PxW/'
OUTBOUND_REPLACEMENTS = {
    'https://www.aichelin.com/en/products/plants/components/cold-pressed-components':
        'https://www.aichelin.com/en/systems-and-components/',
    'https://www.aichelin.com/en': 'https://www.aichelin.com/en/',
    'https://developers.google.com/search/docs/appearance/ai-features':
        'https://developers.google.com/search/docs/fundamentals/ai-optimization-guide',
    'https://link.zhihu.com/?target=https%3A//www.evget.com/solution/mes':
        'https://www.evget.com/solution/mes',
    'https://link.zhihu.com/?target=https%3A//www.evget.com/solution/aps-plus':
        'https://www.evget.com/solution/aps-plus',
}
NEWS_LABEL = {'': 'Read the project case study', '/zh': '阅读项目案例', '/es': 'Leer el caso de proyecto'}

def locale(route):
    for prefix in LANGUAGES[1:]:
        if route.startswith(prefix + '/'):
            return prefix
    return ''


def internal_route(source, href):
    url = urlsplit(urljoin(ORIGIN + source, unescape(href)))
    if url.netloc == 'www.gauss-control.net' and url.scheme in {'http', 'https'}:
        path = url.path or '/'
        return path if path.endswith('/') else path + '/'
    return None


class MainContent(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.title = []
        self.hrefs = []
        self.in_main = False
        self.in_heading = False
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        if tag == 'main':
            self.in_main = True
        if self.in_main and tag == 'h1':
            self.in_heading = True
        if self.in_main and tag == 'a':
            href = dict(attrs).get('href')
            if href:
                self.hrefs.append(href)

    def handle_endtag(self, tag):
        if tag == 'main':
            self.in_main = False
        if tag == 'h1':
            self.in_heading = False

    def handle_data(self, data):
        if self.in_heading:
            self.title.append(data)


def rewrite_navigation(route, text, present):
    prefix = locale(route)
    news_archive = prefix + '/knowledge/news/'
    if news_archive not in present:
        news_archive = '/knowledge/news/'
    footer = text.find('<footer')
    if footer != -1 and prefix != '/es':
        def footer_link(match):
            if internal_route(route, match['href']) != prefix + '/news/':
                return match[0]
            return match[0].replace(match['href'], news_archive, 1)
        text = text[:footer] + LINK.sub(footer_link, text[footer:])
    if route == prefix + '/news/':
        text = re.sub(
            r'(<section class="page-intro">.*?<h1>.*?</h1><p>).*?(</p></section>)',
            lambda m: m[1] + escape(NEWS_DENOMINATION[prefix]) + m[2], text, count=1, flags=re.S,
        )

    def body_link(match):
        href = unescape(match['href'])
        if route == prefix + '/news/' and href == 'https://www.gauss-control.com/_home':
            lang = ' hreflang="en"' if prefix == '/es' else ''
            return f'<a class="text-link" href="{news_archive}"{lang}>{escape(COPY[prefix][1])}</a>'
        if route.startswith(prefix + '/applications/') and href == 'https://www.gauss-control.com/_article-detail/B9wE7PxW':
            target = MUBEA_CASE
            if target in present:
                hint = f' ({COPY[prefix][2]})' if prefix else ''
                return f'<a class="text-link" href="{target}" hreflang="en">{escape(NEWS_LABEL[prefix] + hint)}</a>'
        if href.startswith('https://www.gauss-control.comhttps://') and re.fullmatch(r'\s*(?:<br\s*/?>\s*)*', match['body']):
            # These orphaned editor links contain line breaks only.
            return match['body']
        if href in OUTBOUND_REPLACEMENTS:
            return match[0].replace(match['href'], escape(OUTBOUND_REPLACEMENTS[href], quote=True), 1)
        if prefix == '/es' and route.startswith('/es/applications/'):
            current = internal_route(route, href)
            if current and current.startswith('/knowledge/library/') and '/es' + current in present:
                target = '/es' + current
                title = present[target]
                return f'<a href="{target}">{escape(title)} <span aria-hidden="true">↗</span></a>'
        return match[0]

    return LINK.sub(body_link, text)


def task(root):
    paths = {
        '/' + file.relative_to(root).as_posix()[:-len('index.html')]: file
        for file in sorted(root.rglob('index.html')) if '.git' not in file.parts
    }
    pages = {route: RELATED.sub('', file.read_text()) for route, file in paths.items()}
    titles = {}
    for route, html in pages.items():
        name = ' '.join(' '.join(MainContent(html).title).split())
        if name:
            titles[route] = name

    nav = {route: rewrite_navigation(route, html, titles) for route, html in pages.items()}
    main_links = {
        route: {internal_route(route, href) for href in MainContent(html).hrefs}
        for route, html in nav.items()
    }
    related = defaultdict(set)

    def connect(left, right):
        if left in titles and right in titles and left != right:
            related[left].add(right)
            related[right].add(left)

    for prefix in LANGUAGES:
        for left, options in FAMILIES.items():
            for right in options:
                connect(f'{prefix}/{left}/', f'{prefix}/{right}/')
        for stamp, targets in NEWS.items():
            for target in targets:
                connect(f'{prefix}/knowledge/news/{stamp}/', f'{prefix}/{target}/')

    for route, targets in main_links.items():
        prefix = locale(route)
        base = route[len(prefix):]
        if not (base.startswith(('/processes/', '/applications/')) and base.count('/') == 3):
            continue
        for target in targets:
            if target and target.startswith(tuple(prefix + p for p in ('/products/', '/knowledge/library/', '/processes/'))) and target.count('/') > prefix.count('/') + 2:
                connect(route, target)

    additions = 0
    for route, text in nav.items():
        prefix = locale(route)
        missing = sorted(related[route] - main_links[route])
        if missing:
            links = ''.join(f'<li><a href="{target}">{escape(titles[target])}</a></li>' for target in missing)
            block = (
                '<section class="section prose site-related-links" aria-labelledby="site-related-title">'
                f'<h2 id="site-related-title">{COPY[prefix][0]}</h2><ul>{links}</ul></section>'
            )
            cta = re.search(r'<section class="cta\b[^"]*"[^>]*>(?:(?!</main>).)*?</section>\s*</main>', text, flags=re.S)
            index = cta.start() if cta else text.index('</main>')
            text = text[:index] + block + text[index:]
            additions += len(missing)
        if paths[route].read_text() != text:
            paths[route].write_text(text)
    print(f'{len(titles)} public pages reviewed, {additions} related links generated.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    task(parser.parse_args().root)
