import streamlit as st
import requests
from bs4 import BeautifulSoup

def seo_audit(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        html = response.text
        soup = BeautifulSoup(html, "html.parser")

        report = {}

        # ✅ Title
        title = soup.title.string if soup.title else None
        if not title or len(title.strip()) == 0:
            report["Title"] = "❌ Missing - Suggested: 'Add a clear keyword-rich title'"
        else:
            report["Title"] = f"✅ Found: {title}"

        # ✅ Meta Description
        meta_desc = soup.find("meta", attrs={"name": "description"})
        if not meta_desc or not meta_desc.get("content"):
            report["Meta Description"] = "❌ Missing - Suggested: 'Write a meta description under 160 chars'"
        else:
            report["Meta Description"] = f"✅ Found: {meta_desc['content']}"

        # ✅ Alt text
        images = soup.find_all("img")
        missing_alts = [img.get('src') for img in images if not img.get("alt")]
        if missing_alts:
            report["Alt Text"] = f"❌ {len(missing_alts)} images missing alt text. Examples: {missing_alts[:3]}"
        else:
            report["Alt Text"] = "✅ All images have alt text"

        # ✅ Broken Links
        links = soup.find_all("a", href=True)
        broken_links = []
        for link in links[:10]:
            href = link['href']
            if href.startswith("http"):
                try:
                    r = requests.head(href, timeout=5)
                    if r.status_code == 404:
                        broken_links.append(href)
                except:
                    broken_links.append(href)

        if broken_links:
            report["Broken Links"] = f"❌ Found {len(broken_links)} broken links. Examples: {broken_links[:3]}"
        else:
            report["Broken Links"] = "✅ No broken links detected (sampled)"

        return report

    except Exception as e:
        return {"Error": str(e)}

# --- Streamlit UI ---
st.title("🔍 SEO Audit Tool")
st.write("Enter a website URL to check its SEO essentials:")

url = st.text_input("Website URL", "https://example.com")

if st.button("Run Audit"):
    with st.spinner("Analyzing..."):
        result = seo_audit(url)
    st.subheader("📋 SEO Audit Report")
    for key, value in result.items():
        st.write(f"**{key}:** {value}")
