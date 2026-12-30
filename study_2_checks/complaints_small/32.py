import os, sys, pytest
import scrapy; print(scrapy.__file__)
co = os.environ["CO"]
sys.exit(pytest.main(["-q", "-p", "no:cacheprovider", "--rootdir", co, co + "/tests/test_spider_sitemap.py", "-k", "robots_parsed_signal", "-rfE"]))
