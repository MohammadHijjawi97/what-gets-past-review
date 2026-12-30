import scrapy.utils.sitemap as m; print(m.__file__)
for x in [b'<urlset><url><loc>http://a/1</loc></url>&k;<url>&k;<loc>http://a/2</loc></url></urlset>',
          b'<urlset>&k;<url><loc>http://a/3</loc>&k;<lastmod>x</lastmod></url></urlset>',
          b'<sitemapindex><sitemap>&k;<loc>http://a/4</loc></sitemap></sitemapindex>']:
    try:
        s = m.Sitemap(x); print(s.type, list(s))
    except Exception as e: print(type(e).__name__, e)
