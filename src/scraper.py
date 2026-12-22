from bs4 import BeautifulSoup
import requests


# Standard headers to fetch a website
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36"
}


def fetch_website_contents(url: str, max_chars: int = 6_000) -> str:
    """
    Return the title and main content of a webpage or documentation page,
    stripping navigation/sidebars, preserving <pre> code blocks, and
    truncating cleanly at line/word boundaries.
    """
    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else "No title found"

    # Python/Sphinx docs put actual article prose inside div.body[role="main"]
    main_content = (
        soup.select_one('div.body[role="main"]')
        or soup.find("article")
        or soup.find("main")
        or soup.find(attrs={"role": "main"})
        or soup.body
    )

    if main_content:
        for irrelevant in main_content(["script", "style", "img", "input", "nav", "aside", "header", "footer"]):
            irrelevant.decompose()

        for nav_block in main_content.select(".sphinxsidebar, .related, .headerlink, #table-of-contents, .toc, .contents"):
            nav_block.decompose()

        for pre in main_content.find_all("pre"):
            # Default separator="" keeps inline <span> tokens on the same line
            # while preserving real newlines and indentation inside <pre>
            code = pre.get_text().strip("\n")
            if code.strip():
                pre.replace_with(f"\n```\n{code}\n```\n")
            else:
                pre.decompose()

        text = main_content.get_text(separator="\n", strip=True)
    else:
        text = ""

    if not text.strip():
        return ""

    full_text = f"{title}\n\n{text}"
    if len(full_text) <= max_chars:
        return full_text

    truncated = full_text[:max_chars]
    if full_text[max_chars].isspace():
        return truncated.rstrip()

    clean = truncated.rsplit("\n", 1)[0].rstrip()
    if len(clean) < int(max_chars * 0.8):
        clean = truncated.rsplit(" ", 1)[0].rstrip()

    return clean


def fetch_website_links(url):
    """
    Return the links on the webiste at the given url
    I realize this is inefficient as we're parsing twice! This is to keep the code in the lab simple.
    Feel free to use a class and optimize it!
    """
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.content, "html.parser")
    links = [link.get("href") for link in soup.find_all("a")]
    return [link for link in links if link]
