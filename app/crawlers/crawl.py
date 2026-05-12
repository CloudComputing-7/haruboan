from datetime import date, timedelta

from app.crawlers.kisa import crawl

issue = crawl(since=date.today() - timedelta(days=1))
print(issue)
