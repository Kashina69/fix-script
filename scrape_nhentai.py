import requests
from bs4 import BeautifulSoup

def is_english(caption):
    # Detect "English" and absence of "Chinese" or "Japanese"
    text = caption.lower()
    return "english" in text and not ("chinese" in text or "japanese" in text)

def collect_english_dojin_links():
    base_url = "https://nhentai.net/search/?q=danimaru&page={}&sort=popular"
    found_links = set()
    page = 1
    total_pages = None

    while True:
        url = base_url.format(page)
        resp = requests.get(url)
        if resp.status_code != 200:
            break
        soup = BeautifulSoup(resp.text, "html.parser")
        # On first page, determine total number of pages
        if total_pages is None:
            pagination = soup.select("section.pagination a.page")
            if not pagination:
                total_pages = 1
            else:
                page_numbers = [int(a.text) for a in pagination if a.text.isdigit()]
                total_pages = max(page_numbers) if page_numbers else 1

        for gallery in soup.select('div.gallery'):
            a_tag = gallery.select_one('a.cover')
            caption = gallery.select_one('div.caption')
            if a_tag and caption and is_english(caption.text):
                link = "https://nhentai.net" + a_tag['href']
                found_links.add(link)

        if page >= total_pages:
            break
        page += 1

    with open("danimaru.txt", "w", encoding="utf-8") as f:
        for link in sorted(found_links):
            f.write(link+"\n")

if __name__ == "__main__":
    collect_english_dojin_links()


# // JS to run in browser console to remove all galleries mentioning "chinese"
# document.querySelectorAll('.gallery').forEach(div => {
#   if(div.textContent.toLowerCase().includes('chinese')) {
#     div.remove();
#   }
# });
