from SRC.tools.tools import web_search
from SRC.tools.tools import scrape_url

results = scrape_url.invoke({"url": "https://en.wikipedia.org/wiki/Website"})
print(results)
