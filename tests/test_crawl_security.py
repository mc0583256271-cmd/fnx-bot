"""הסורק: רק כתובות https של אתר הפניקס, ו-XML של ה-sitemap נקרא בצורה בטוחה (defusedxml)."""
import pytest
from defusedxml import EntitiesForbidden

from ingest import crawl


@pytest.mark.parametrize("url", [
    "https://www.fnx.co.il/car-insurance/claims/",
    "https://www.fnx.co.il/claims-customer-service/forms/",
])
def test_site_pages_are_crawled(url):
    assert crawl.is_relevant(url)


@pytest.mark.parametrize("url", [
    "http://www.fnx.co.il/car-insurance/claims/",           # בלי הצפנה
    "https://evil.example/car-insurance/claims/",           # אתר אחר עם נתיב זהה
    "https://www.fnx.co.il.evil.example/car-insurance/",    # דומיין שמתחיל כמו האתר
    "https://evil.example/?u=https://www.fnx.co.il/car-insurance/",
    "file:///etc/passwd",
    "https://169.254.169.254/car-insurance/",               # כתובת פנימית בענן
])
def test_other_hosts_and_schemes_are_never_crawled(url):
    assert not crawl.is_relevant(url)


def test_sitemap_with_entity_expansion_is_rejected():
    bomb = b"""<?xml version="1.0"?>
<!DOCTYPE lolz [<!ENTITY lol "lol"><!ENTITY lol2 "&lol;&lol;&lol;&lol;&lol;&lol;&lol;&lol;">]>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>&lol2;</loc></url></urlset>"""
    with pytest.raises(EntitiesForbidden):
        crawl.ElementTree.fromstring(bomb)


def test_normal_sitemap_is_parsed():
    xml = b"""<?xml version="1.0"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
<url><loc>https://www.fnx.co.il/car-insurance/</loc><lastmod>2026-11-01T10:00:00</lastmod></url></urlset>"""
    root = crawl.ElementTree.fromstring(xml)
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    assert root.findtext("sm:url/sm:loc", namespaces=ns) == "https://www.fnx.co.il/car-insurance/"
