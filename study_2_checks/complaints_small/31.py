import os, asyncio
from unittest import mock
co = os.environ["CO"]
os.system(f"grep -rn _signal_only_netlocs {co}/scrapy | head")
try:
    import scrapy.spiders.sitemap as m; print(m.__file__)
    from scrapy.utils.test import get_crawler
    class S(m.SitemapSpider):
        name = "s"; sitemap_urls = ["http://www.example.com/sitemap.xml", "http://www.example.com/robots.txt"]
    cr = get_crawler(S, settings_dict={"ROBOTSTXT_OBEY": True}); s = S.from_crawler(cr); cr.engine = mock.MagicMock()
    async def go(): return [r.url async for r in s.start()]
    print("start:", asyncio.run(go()), s._signal_only_origins)
    class P:
        def sitemaps(self): return ["http://www.example.com/s2.xml"]
    from scrapy.http import Request, Response
    s._robots_parsed(P(), Request("http://www.example.com/robots.txt"), Response("http://www.example.com/robots.txt"))
    print("crawled:", [c.args[0].url for c in cr.engine.crawl.call_args_list])
except Exception as e: print(type(e).__name__, e)
