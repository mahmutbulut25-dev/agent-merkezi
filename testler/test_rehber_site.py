import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "araclar"))
import rehber_site as rs
import urun_listesi as ul

FEED = b"""<?xml version="1.0"?><rss xmlns:g="http://base.google.com/ns/1.0"><channel>
<item><g:id>A1</g:id><title>Cutie pizza 32 cm</title><description>Cutie din carton ondulat.</description>
<g:price>45.00 RON</g:price><link>https://ambalajshop.ro/p/cutie-pizza?v=1</link><g:image_link>https://x.ro/a.jpg</g:image_link>
<g:availability>in stock</g:availability><g:product_type>Cutii pizza</g:product_type><g:brand>AmbalajShop</g:brand>
<g:size>32 cm</g:size></item>
<item><g:id>A2</g:id><title>Cutie pizza 40 cm</title><description>Cutie din carton ondulat.</description>
<g:price>55,50 RON</g:price><link>https://ambalajshop.ro/p/cutie-pizza?v=2</link><g:image_link>https://x.ro/b.jpg</g:image_link>
<g:availability>in stock</g:availability><g:product_type>Cutii pizza</g:product_type><g:size>40 cm</g:size></item>
<item><g:id>B1</g:id><title>Pahar carton</title><description>Pahar.</description>
<g:link>https://ambalajshop.ro/p/pahar</g:link><link>https://ambalajshop.ro/p/pahar</link><g:image_link>https://x.ro/c.jpg</g:image_link>
<g:availability>in stock</g:availability><g:product_type>Pahare</g:product_type></item>
</channel></rss>"""


def test_rehber_ai_ve_chatgpt(tmp_path, monkeypatch):
    monkeypatch.setattr(ul, "feed_indir", lambda url: ul.feed_cozumle(FEED))
    monkeypatch.setattr(rs, "blog_yazilari", lambda m: [])
    s = rs.olustur("ambalajshop", tmp_path / "ambalajshop")
    d = tmp_path / "ambalajshop"
    robots = (d / "robots.txt").read_text()
    assert "User-agent: OAI-SearchBot" in robots and "User-agent: ClaudeBot" in robots and "Sitemap:" in robots
    kat = next(p for p in d.iterdir() if p.is_dir() and (p / "index.md").exists())
    h = (kat / "index.html").read_text()
    assert "<main><article>" in h and 'type="text/markdown"' in h
    satirlar = [json.loads(x) for x in (d / "chatgpt-feed.jsonl").read_text().splitlines()]
    # fiyatsız ürün (B1) atlanır, uydurma fiyat yok
    assert {r["item_id"] for r in satirlar} == {"A1", "A2"} and s["chatgpt_feed"] == 2
    a2 = next(r for r in satirlar if r["item_id"] == "A2")
    assert a2["price"] == "55.50 RON" and a2["target_countries"] == ["RO"] and a2["availability"] == "in_stock"
    assert a2["listing_has_variations"] is True and a2["variant_dict"] == {"Dimensiune": "40 cm"}
    assert a2["brand"] == "AmbalajShop.ro" and a2["seller_name"] == "AmbalajShop.ro"
