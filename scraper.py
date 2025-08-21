import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

BASE_URL = "https://www.bbc.com/news"
URL = BASE_URL

response = requests.get(URL)
soup = BeautifulSoup(response.text, "html.parser")

# Grab candidate article links
articles = soup.find_all("a", class_="sc-8a623a54-0 hMvGwj")

links = []
for article in articles:
    link = article.get("href", "")
    if link.startswith("/"):
        link = "https://www.bbc.com" + link
    if "bbc.com/news/articles" in link:
        links.append(link)

print("Found", len(links), "article links.")

# Scrape each article page
data = []

for link in set(links):
    try:
        art_resp = requests.get(link)
        art_soup = BeautifulSoup(art_resp.text, "html.parser")

        # Headline
        headline = art_soup.find("h1").get_text(strip=True) if art_soup.find("h1") else None

        author = "BBC News"  # default fallback
        roles = []           # store roles separately

        # Find contributor container
        contributors = art_soup.find("div", {"data-testid": "byline-new-contributors"})

        if contributors:
            authors = []
            for block in contributors.find_all("div", recursive=False):
                name_span = block.find("span", class_="sc-801dd632-7 lasLGY")
                role_span = block.find("div", class_="sc-801dd632-8 hwLppI")

                if name_span:
                    name = name_span.get_text(strip=True)
                    role = role_span.get_text(strip=True) if role_span else ""

                    authors.append(name)
                    roles.append(role)

            if authors:
                author = ", ".join(authors)
                roles = ", ".join(roles)
            else:
                roles = "BBC News"   # fallback if no roles found



        # Publication date
        date_tag = art_soup.find("time")
        pub_date = date_tag.get("datetime") if date_tag else None

        # Article text
        paragraphs = art_soup.find_all("p")
        article_text = " ".join(p.get_text(strip=True) for p in paragraphs)

        data.append({
            "headline": headline,
            "url": link,
            "author": author,
            "date": pub_date,
            "text": article_text
        })

        print("Scraped:", headline)

        time.sleep(1)  # polite scraping
    except Exception as e:
        print("Failed on:", link, "| Error:", e)

# Save results
df = pd.DataFrame(data)
df.to_csv("bbc_articles.csv", index=False, encoding="utf-8")

print("Saved", len(df), "articles to bbc_articles.csv")
