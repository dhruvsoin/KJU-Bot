import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time

# Base URL of the university website
base_url = "https://www.kristujayanti.edu.in/"

# Set to keep track of visited links
visited = set()

def is_internal(link):
    parsed_link = urlparse(link)
    parsed_base = urlparse(base_url)
    # Same domain, or relative link, but not just an anchor
    return (parsed_link.netloc == '' or parsed_link.netloc == parsed_base.netloc) and not link.startswith('#')

def normalize_link(link):
    # Remove URL fragments and query strings for consistency
    parsed = urlparse(link)
    return parsed.scheme + "://" + parsed.netloc + parsed.path

def crawl(url):
    try:
        norm_url = normalize_link(url)
        if norm_url in visited:
            return

        visited.add(norm_url)
        print(f"🔍 Visiting: {norm_url}")

        response = requests.get(norm_url, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        for a_tag in soup.find_all("a", href=True):
            href = a_tag["href"]
            full_link = urljoin(norm_url, href)
            # Ignore non-HTML file extensions
            if is_internal(full_link) and not any(full_link.lower().endswith(ext) for ext in ['.pdf', '.jpg', '.png', '.doc', '.mp4', '.zip', '.rar']):
                norm_full_link = normalize_link(full_link)
                if norm_full_link not in visited:
                    crawl(norm_full_link)

        time.sleep(0.3)  # Polite delay

    except requests.exceptions.RequestException as e:
        print(f"⚠️ Request error visiting {url}: {e}")
    except Exception as e:
        print(f"⚠️ Error visiting {url}: {e}")

# Start crawling from the homepage
crawl(base_url)

# Save results at the end
with open("internal_links.txt", "w", encoding="utf-8") as f:
    for link in sorted(visited):
        f.write(link + "\n")

print(f"\n✅ Done! Saved {len(visited)} internal links to 'internal_links.txt'")
