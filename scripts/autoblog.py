import os
import re
import json
import random
from datetime import datetime, timezone
import requests

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOPICS_FILE = os.path.join(BASE_DIR, "topics.txt")
USED_TOPICS_FILE = os.path.join(BASE_DIR, "used_topics.txt")
USED_IMAGES_FILE = os.path.join(BASE_DIR, "used_images.json")
SCRIPT_JS_FILE = os.path.join(BASE_DIR, "script.js")
BLOG_HTML_FILE = os.path.join(BASE_DIR, "blog.html")
SITEMAP_FILE = os.path.join(BASE_DIR, "sitemap.xml")

GH_TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN", "")

IMAGE_CATEGORIES = {
    "camel": [
        "images/trek-caravan-dunes.jpg",
        "images/hero-caravan-sunset.jpg",
        "images/activity-camel.jpg",
        "images/hero-caravan.jpg",
    ],
    "camp": [
        "images/camp-luxury.jpg",
        "images/camp-panoramic.jpg",
        "images/camp-tents.jpg",
        "images/camp-breakfast.jpg",
        "images/hero-camp-feast.jpg",
        "images/slider-milkyway-camp.jpg",
        "images/trek-tent-night.jpg",
    ],
    "quad": [
        "images/activity-quad.jpg",
    ],
    "safari": [
        "images/activity-4x4.jpg",
        "images/tour-lake-iriqui.jpg",
        "images/tour-foum-zguid.jpg",
        "images/tour-jbel-bani.jpg",
    ],
    "stars": [
        "images/stargazing-night.jpg",
        "images/hero-milkyway.jpg",
        "images/hero-stars.jpg",
        "images/slider-milkyway-night.jpg",
        "images/camp-night.jpg",
    ],
    "sandboard": [
        "images/sandboarding-dunes.jpg",
        "images/activity-sandboard.jpg",
    ],
    "culture": [
        "images/blog-tea.jpg",
        "images/activity-campfire.jpg",
        "images/trek-campfire-night.jpg",
        "images/slider-tajine-feast.jpg",
    ],
    "marrakech": [
        "images/tour-ait-ben-haddou-clean.jpg",
        "images/tour-ouarzazate.jpg",
        "images/kasbah-om-hanch.jpg",
        "images/tour-agadir.jpg",
    ],
    "yoga": [
        "images/activity-yoga.jpg",
        "images/yoga-meditation.jpg",
        "images/yoga-sunset-carpets.jpg",
    ],
    "general": [
        "images/hero-dunes.jpg",
        "images/gallery-dunes.jpg",
        "images/about-chegaga.jpg",
        "images/blog-sunrise.jpg",
        "images/blog-packing.jpg",
        "images/slider-desert-jump.jpg",
    ],
}


def load_used_images():
    if os.path.exists(USED_IMAGES_FILE):
        try:
            with open(USED_IMAGES_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []


def save_used_images(used):
    with open(USED_IMAGES_FILE, "w", encoding="utf-8") as f:
        json.dump(used[-30:], f, indent=2, ensure_ascii=False)


def select_best_image(topic):
    t = topic.lower()
    cat = "general"
    if any(k in t for k in ["camel", "caravan", "trek"]):
        cat = "camel"
    elif any(k in t for k in ["camp", "bivouac", "tent", "honeymoon", "night", "solar"]):
        cat = "camp"
    elif "quad" in t:
        cat = "quad"
    elif any(k in t for k in ["4x4", "safari", "iriki", "dakar", "foum zguid"]):
        cat = "safari"
    elif any(k in t for k in ["star", "milky way", "night sky", "christmas", "new year"]):
        cat = "stars"
    elif "sandboard" in t:
        cat = "sandboard"
    elif any(k in t for k in ["tea", "nomad", "bread", "music", "campfire", "hospitality"]):
        cat = "culture"
    elif any(k in t for k in ["marrakech", "ouarzazate", "ait ben haddou", "kasbah"]):
        cat = "marrakech"
    elif any(k in t for k in ["yoga", "mindfulness"]):
        cat = "yoga"

    candidates = [
        img for img in IMAGE_CATEGORIES.get(cat, IMAGE_CATEGORIES["general"])
        if os.path.exists(os.path.join(BASE_DIR, img))
    ]
    if not candidates:
        candidates = IMAGE_CATEGORIES["general"]

    used_images = load_used_images()
    available = [img for img in candidates if img not in used_images[-10:]] or candidates
    chosen = random.choice(available)
    used_images.append(chosen)
    save_used_images(used_images)
    return chosen


def map_filter_category(tag):
    t = tag.lower()
    if any(k in t for k in ["culture", "nomad", "tradition", "tea", "history"]):
        return "culture"
    if any(k in t for k in ["pack", "tip", "wear", "checklist", "photo", "solo"]):
        return "tips"
    if any(k in t for k in ["adventure", "4x4", "quad", "sandboard", "trek", "safari", "star"]):
        return "adventure"
    return "guide"


def escape_html(text):
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def generate_article(topic):
    system_prompt = (
        "You are an expert Saharan nomad guide and senior SEO travel writer for 'Erg Chegaga Desert Tours' "
        "(https://ergchegagadesert.com), based in M'hamid El Ghizlane, Morocco.\n\n"
        "Requirements:\n"
        "1. Write an engaging, authentic, SEO-rich blog article of 800-1100 words STRICTLY IN ENGLISH.\n"
        "2. Highlight why Erg Chegaga (300m wild dunes, zero crowds, solar luxury camps, 4x4 access) offers "
        "a far more authentic Sahara experience than crowded tourist hubs.\n"
        "3. NEVER invent fixed prices in EUR/USD/MAD. Say pricing is customized on request via WhatsApp.\n"
        "4. Format the 'content' field as clean HTML using <p>, <h3>, <ul>, <li>, <strong>, and one "
        "<div class=\"modal-pull-quote\">...</div>.\n"
        "5. Return ONLY valid JSON (no markdown fences) with exact keys:\n"
        "{\n"
        "  \"title\": \"Compelling SEO article title\",\n"
        "  \"category\": \"Short label e.g. Travel Guide | Berber Culture | Packing & Tips | Adventure\",\n"
        "  \"readTime\": \"e.g. 5 min read\",\n"
        "  \"snippet\": \"2-sentence engaging excerpt (140-170 chars)\",\n"
        "  \"content\": \"Full HTML article body\"\n"
        "}"
    )
    user_prompt = f"Write a complete, detailed SEO blog article on: '{topic}'."

    if GH_TOKEN:
        for model in ["gpt-4o-mini", "gpt-4o"]:
            try:
                resp = requests.post(
                    "https://models.inference.ai.azure.com/chat/completions",
                    headers={
                        "Authorization": f"Bearer {GH_TOKEN}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": model,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                        "temperature": 0.7,
                        "response_format": {"type": "json_object"},
                    },
                    timeout=90,
                )
                if resp.status_code == 200:
                    raw = resp.json()["choices"][0]["message"]["content"].strip()
                    print(f"Generated with GitHub Models ({model})")
                    return json.loads(raw)
                print(f"GitHub Models ({model}) HTTP {resp.status_code}: {resp.text[:150]}")
            except Exception as e:
                print(f"GitHub Models ({model}) error: {e}")

    try:
        resp = requests.post(
            "https://text.pollinations.ai/openai",
            headers={"Content-Type": "application/json"},
            json={
                "model": "openai",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": 0.7,
                "jsonMode": True,
            },
            timeout=90,
        )
        if resp.status_code == 200:
            raw = resp.json()["choices"][0]["message"]["content"].strip()
            raw = re.sub(r"^```(?:json)?\s*", "", raw)
            raw = re.sub(r"\s*```$", "", raw).strip()
            print("Generated with Pollinations AI")
            return json.loads(raw)
    except Exception as e:
        print(f"Pollinations AI error: {e}")

    return None


def main():
    if not os.path.exists(TOPICS_FILE):
        print("topics.txt not found.")
        exit(1)

    with open(TOPICS_FILE, "r", encoding="utf-8") as f:
        topics = [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]

    if not topics:
        print("No remaining topics in topics.txt.")
        exit(0)

    selected_topic = topics[0]
    print(f"Publishing next SEO topic: {selected_topic}")

    article_data = generate_article(selected_topic)
    if not article_data or not article_data.get("content"):
        print("Failed to generate article.")
        exit(1)

    title = article_data.get("title", selected_topic).strip()
    category = article_data.get("category", "Travel Guide").strip()
    read_time = article_data.get("readTime", "5 min read").strip()
    snippet = article_data.get("snippet", "").strip()
    content = article_data.get("content", "").strip()
    image = select_best_image(selected_topic)
    filter_cat = map_filter_category(category)

    now = datetime.now(timezone.utc)
    full_date = now.strftime("%B %d, %Y").replace(" 0", " ")
    short_date = now.strftime("%b %d, %Y").replace(" 0", " ")
    iso_date = now.strftime("%Y-%m-%d")

    # 1. Inject into script.js articlesData
    with open(SCRIPT_JS_FILE, "r", encoding="utf-8") as f:
        script_js = f.read()

    existing_ids = [int(m) for m in re.findall(r'^\s*"(\d+)":\s*\{', script_js, re.MULTILINE)]
    next_id = str(max(existing_ids) + 1) if existing_ids else "10"

    safe_content = content.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${")
    js_entry = (
        f'        "{next_id}": {{\n'
        f'            title: {json.dumps(title, ensure_ascii=False)},\n'
        f'            category: {json.dumps(category, ensure_ascii=False)},\n'
        f'            date: {json.dumps(full_date, ensure_ascii=False)},\n'
        f'            readTime: {json.dumps(read_time, ensure_ascii=False)},\n'
        f'            image: {json.dumps(image, ensure_ascii=False)},\n'
        f'            author: "Hassan Al-Sahraoui (Lead Desert Guide)",\n'
        f'            content: `\n{safe_content}\n            `\n'
        f'        }},\n'
    )

    marker = "    const articlesData = {"
    if marker not in script_js:
        print("Could not find articlesData in script.js")
        exit(1)

    script_js = script_js.replace(marker, marker + "\n" + js_entry, 1)
    with open(SCRIPT_JS_FILE, "w", encoding="utf-8") as f:
        f.write(script_js)

    # 2. Inject card at top of blog-grid-full in blog.html
    with open(BLOG_HTML_FILE, "r", encoding="utf-8") as f:
        blog_html = f.read()

    grid_marker = '<div class="blog-grid-full">'
    if grid_marker not in blog_html:
        print("Could not find blog-grid-full in blog.html")
        exit(1)

    card_html = (
        f'\n            <!-- Auto-Blog Article {next_id} -->\n'
        f'            <article class="blog-card reveal" data-category="{filter_cat}">\n'
        f'              <div class="blog-image">\n'
        f'                <img src="{image}" alt="{escape_html(title)}" loading="lazy">\n'
        f'                <div class="blog-category">{escape_html(category)}</div>\n'
        f'              </div>\n'
        f'              <div class="blog-content">\n'
        f'                <div class="blog-meta">\n'
        f'                  <span><i class="fas fa-calendar-alt"></i> {short_date}</span>\n'
        f'                  <span><i class="fas fa-clock"></i> {escape_html(read_time)}</span>\n'
        f'                </div>\n'
        f'                <h3 class="blog-title">{escape_html(title)}</h3>\n'
        f'                <p class="blog-excerpt">{escape_html(snippet)}</p>\n'
        f'                <button class="blog-read-more open-article-btn" data-article="{next_id}">Read More <i class="fas fa-arrow-right"></i></button>\n'
        f'              </div>\n'
        f'            </article>\n'
    )

    blog_html = blog_html.replace(grid_marker, grid_marker + card_html, 1)
    with open(BLOG_HTML_FILE, "w", encoding="utf-8") as f:
        f.write(blog_html)

    # 3. Update sitemap.xml lastmod for blog.html
    if os.path.exists(SITEMAP_FILE):
        with open(SITEMAP_FILE, "r", encoding="utf-8") as f:
            sitemap = f.read()
        sitemap = re.sub(
            r"(<loc>https://[^<]+/blog\.html</loc>\s*<lastmod>)[^<]+(</lastmod>)",
            rf"\g<1>{iso_date}\g<2>",
            sitemap,
        )
        with open(SITEMAP_FILE, "w", encoding="utf-8") as f:
            f.write(sitemap)

    # 4. Move topic from topics.txt to used_topics.txt
    remaining = topics[1:]
    with open(TOPICS_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(remaining) + ("\n" if remaining else ""))

    with open(USED_TOPICS_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{iso_date}] #{next_id} - {selected_topic}\n")

    print(f"Successfully published Article #{next_id}: {title}")


if __name__ == "__main__":
    main()
