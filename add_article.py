# -*- coding: utf-8 -*-
"""Publish one article to the static site.

Writes <slug>.html from the article dict using the site's own template
(build.py helpers), inserts a card at the top of the guides grid in
guides.html, and inserts a sitemap entry in sitemap.xml.

Usage:  python3 add_article.py <slug>
The dict is read from ARTICLES in content.py.
"""
import html
import re
import sys

import build as B
from content import ARTICLES


def find(slug):
    for a in ARTICLES:
        if a['slug'] == slug:
            return a
    raise SystemExit('no article with slug %r in content.py' % slug)


def image_of(d):
    return d.get('imgfile', d['img'] + '.jpg')


def guide_card(d):
    img = image_of(d)
    cls = ' class="diagram"' if img.endswith('.svg') else ''
    return ('<a class="card svc" href="%s.html"><img src="img/%s"%s alt="" width="1000" '
            'height="667" loading="lazy"><h3>%s</h3><p>%s</p><span>Read more &rarr;</span></a>'
            % (d['slug'], img, cls, html.escape(d['title']), html.escape(d['desc'])))


def add_guide_card(d):
    path = 'guides.html'
    s = open(path, encoding='utf-8').read()
    card = guide_card(d)
    pattern = re.compile(r'<a class="card svc" href="%s\.html">.*?</a>' % re.escape(d['slug']), re.S)
    if pattern.search(s):
        s = pattern.sub(lambda m: card, s, count=1)
        open(path, 'w', encoding='utf-8').write(s)
        return 'guides card updated'
    marker = '<div class="grid3 sec">'
    i = s.index(marker) + len(marker)
    s = s[:i] + card + s[i:]
    open(path, 'w', encoding='utf-8').write(s)
    return 'guides card added'


def add_sitemap(d):
    path = 'sitemap.xml'
    s = open(path, encoding='utf-8').read()
    if '%s.html</loc>' % d['slug'] in s:
        return 'sitemap entry already present'
    entry = ('<url><loc>%s/%s.html</loc><lastmod>%s</lastmod><priority>0.8</priority></url>'
             % (B.DOMAIN, d['slug'], d.get('date', B.TODAY)))
    marker = '<url><loc>https://sanantoniosewerrepair.com/</loc>'
    i = s.index(marker)
    s = s[:i] + entry + s[i:]
    open(path, 'w', encoding='utf-8').write(s)
    return 'sitemap entry added'


def main():
    slug = sys.argv[1]
    d = find(slug)
    B.contentpage('a', d, ARTICLES)
    print('wrote %s.html' % slug)
    print(add_guide_card(d))
    print(add_sitemap(d))


if __name__ == '__main__':
    main()
