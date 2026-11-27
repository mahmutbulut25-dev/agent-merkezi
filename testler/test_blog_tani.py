import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "araclar"))
from blog_tani import robots_coz  # noqa: E402


def test_tum_botlar_acik():
    r = robots_coz("User-agent: *\nDisallow: /search\nSitemap: https://x.blogspot.com/sitemap.xml\n")
    assert r["engellenen_botlar"] == []
    assert r["site_haritalari"] == ["https://x.blogspot.com/sitemap.xml"]


def test_yapay_zeka_botu_engelli():
    r = robots_coz("User-agent: GPTBot\nDisallow: /\n\nUser-agent: *\nAllow: /\n")
    assert "gptbot" in r["engellenen_botlar"]
    assert "googlebot" not in r["engellenen_botlar"]


def test_herkes_engelli():
    r = robots_coz("User-agent: *\nDisallow: /\n")
    assert "bingbot" in r["engellenen_botlar"]
