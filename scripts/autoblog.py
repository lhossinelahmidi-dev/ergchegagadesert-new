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
FR_BLOG_HTML_FILE = os.path.join(BASE_DIR, "fr", "blog.html")
SITEMAP_FILE = os.path.join(BASE_DIR, "sitemap.xml")
LLMS_FULL_FILE = os.path.join(BASE_DIR, "llms-full.txt")

SITE_URL = "https://ergchegagadesert.com"
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
GH_TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN", "")

IMAGE_CATEGORIES = {
    "camel": [
        "images/erg-chegaga-update-04.jpeg",
        "images/erg-chegaga-update-05.jpeg",
        "images/erg-chegaga-update-17.jpeg",
        "images/erg-chegaga-update-29.jpeg",
        "images/trek-caravan-dunes.jpg",
        "images/hero-caravan-sunset.jpg",
        "images/activity-camel.jpg",
        "images/hero-caravan.jpg",
    ],
    "camp": [
        "images/erg-chegaga-update-26.jpeg",
        "images/erg-chegaga-update-25.jpeg",
        "images/erg-chegaga-update-06.jpeg",
        "images/erg-chegaga-update-17.jpeg",
        "images/erg-chegaga-update-04.jpeg",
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
        "images/erg-chegaga-update-16.jpeg",
        "images/erg-chegaga-update-15.jpeg",
        "images/erg-chegaga-update-11.jpeg",
        "images/erg-chegaga-update-10.jpeg",
        "images/erg-chegaga-update-02.jpeg",
        "images/activity-4x4.jpg",
        "images/tour-lake-iriqui.jpg",
        "images/tour-foum-zguid.jpg",
        "images/tour-jbel-bani.jpg",
    ],
    "stars": [
        "images/erg-chegaga-update-06.jpeg",
        "images/erg-chegaga-update-07.jpeg",
        "images/stargazing-night.jpg",
        "images/hero-milkyway.jpg",
        "images/hero-stars.jpg",
        "images/slider-milkyway-night.jpg",
        "images/camp-night.jpg",
    ],
    "sandboard": [
        "images/erg-chegaga-update-21.jpeg",
        "images/erg-chegaga-update-23.jpeg",
        "images/sandboarding-dunes.jpg",
        "images/activity-sandboard.jpg",
    ],
    "culture": [
        "images/erg-chegaga-update-06.jpeg",
        "images/erg-chegaga-update-19.jpeg",
        "images/erg-chegaga-update-28.jpeg",
        "images/erg-chegaga-update-13.jpeg",
        "images/blog-tea.jpg",
        "images/activity-campfire.jpg",
        "images/trek-campfire-night.jpg",
        "images/slider-tajine-feast.jpg",
    ],
    "marrakech": [
        "images/erg-chegaga-update-09.jpeg",
        "images/erg-chegaga-update-15.jpeg",
        "images/tour-ait-ben-haddou-clean.jpg",
        "images/tour-ouarzazate.jpg",
        "images/kasbah-om-hanch.jpg",
        "images/tour-agadir.jpg",
    ],
    "yoga": [
        "images/erg-chegaga-update-08.jpeg",
        "images/erg-chegaga-update-22.jpeg",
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
        "images/hero-home-1.jpeg",
        "images/hero-home-2.jpeg",
        "images/hero-home-3.jpeg",
    ] + [f"images/erg-chegaga-update-{i:02d}.jpeg" for i in range(1, 92)],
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
    # Prioritize user's newly uploaded photos (erg-chegaga-update-* or new images/)
    fresh_candidates = [img for img in candidates if "erg-chegaga-update-" in img and img not in used_images[-12:]]
    if fresh_candidates:
        chosen = random.choice(fresh_candidates)
    else:
        available = [img for img in candidates if img not in used_images[-10:]] or candidates
        chosen = random.choice(available)
    used_images.append(chosen)
    save_used_images(used_images)
    return chosen


def select_video_block(topic):
    """Optionally embeds a real Erg Chegaga MP4 video inside relevant blog articles."""
    images_dir = os.path.join(BASE_DIR, "images")
    if not os.path.isdir(images_dir):
        return ""
    videos = sorted(
        f"images/{f}" for f in os.listdir(images_dir)
        if f.lower().endswith(".mp4")
    )
    if not videos:
        return ""
    # Include video on adventure/camp/safari/camel/culture topics (~50% of posts)
    t = topic.lower()
    if not any(k in t for k in ["camp", "4x4", "safari", "camel", "dune", "sandboard", "trek", "star", "christmas"]):
        return ""
    chosen_video = random.choice(videos)
    return (
        f'\n<div style="margin:22px 0;border-radius:14px;overflow:hidden;border:1px solid rgba(244,196,101,0.28);background:#0c0a09;">'
        f'<video controls playsinline preload="metadata" style="width:100%;max-height:420px;display:block;">'
        f'<source src="{chosen_video}" type="video/mp4">'
        f'</video></div>\n'
    )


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


def parse_json_response(raw):
    raw = raw.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw).strip()
    try:
        return json.loads(raw, strict=False)
    except Exception:
        m = re.search(r"\{.*\}", raw, re.DOTALL)
        if m:
            return json.loads(m.group(0), strict=False)
        raise


def generate_article(topic):
    system_prompt = (
        "You are an expert Saharan nomad guide and senior bilingual (English + French) SEO + AEO + GEO strategist for "
        "'Erg Chegaga Desert Tours' (https://ergchegagadesert.com), based in Foum Zguid & M'hamid, Morocco.\n\n"
        "Strict Bilingual SEO + AEO + GEO Requirements:\n"
        "1. Write a rich, authentic SEO article (~850-1050 words) in BOTH ENGLISH and FRENCH.\n"
        "   - Even if the topic mentions 'Maroc desert', the English version MUST be 100% natural English (using 'Morocco desert', 'Moroccan desert', 'Erg Chegaga', 'Foum Zguid').\n"
        "   - The French version MUST be 100% natural French (using 'désert Maroc', 'Maroc désert', 'Erg Chegaga', 'Foum Zguid').\n"
        "2. HIGH SEO: Include internal links inside the body to <a href=\"tours.html\">...</a>, <a href=\"camp.html\">...</a>, <a href=\"activities.html\">...</a>, or <a href=\"trekking.html\">...</a>.\n"
        "3. AEO + GEO: Include a 40-55 word 'quickAnswer' and 3 concise FAQs in BOTH languages, plus concrete facts (300m dunes, 40km sand sea, Bortle Class 1 skies, 4x4 access, solar eco-tents).\n"
        "4. NEVER invent fixed prices in EUR/USD/MAD. State pricing is customized on request via WhatsApp (+212 699 374 176).\n"
        "5. Format 'content' and 'content_fr' as clean HTML using <p>, <h3>, <ul>, <li>, <strong>, and one <div class=\"modal-pull-quote\">...</div>.\n"
        "6. Return ONLY valid JSON (no markdown fences) with exact keys:\n"
        "{\n"
        "  \"title\": \"English SEO title\",\n"
        "  \"category\": \"Travel Guide | Berber Culture | Packing & Tips | Adventure\",\n"
        "  \"readTime\": \"e.g. 6 min read\",\n"
        "  \"snippet\": \"English Google Meta Description (140-165 chars)\",\n"
        "  \"quickAnswer\": \"English 40-55 word AEO summary\",\n"
        "  \"faqs\": [{\"q\": \"Q1?\", \"a\": \"A1.\"}, {\"q\": \"Q2?\", \"a\": \"A2.\"}, {\"q\": \"Q3?\", \"a\": \"A3.\"}],\n"
        "  \"content\": \"English HTML body\",\n"
        "  \"title_fr\": \"Titre SEO en français\",\n"
        "  \"category_fr\": \"Guide de Voyage | Culture Berbère | Conseils | Aventure\",\n"
        "  \"readTime_fr\": \"ex: 6 min de lecture\",\n"
        "  \"snippet_fr\": \"Meta description Google en français (140-165 caractères)\",\n"
        "  \"quickAnswer_fr\": \"Résumé direct AEO de 40-55 mots en français\",\n"
        "  \"faqs_fr\": [{\"q\": \"Question 1 ?\", \"a\": \"Réponse 1.\"}, {\"q\": \"Question 2 ?\", \"a\": \"Réponse 2.\"}, {\"q\": \"Question 3 ?\", \"a\": \"Réponse 3.\"}],\n"
        "  \"content_fr\": \"Contenu HTML complet en français\"\n"
        "}"
    )
    user_prompt = f"Write a complete bilingual (English + French) SEO + AEO + GEO blog article on: '{topic}'."

    # 1. Google Gemini API (Free Tier - auto-discovers active models too)
    if GEMINI_API_KEY:
        gem_models = ["gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-3.0-flash", "gemini-2.5-flash"]
        try:
            m_res = requests.get(
                f"https://generativelanguage.googleapis.com/v1beta/models?key={GEMINI_API_KEY}",
                timeout=20,
            )
            if m_res.status_code == 200:
                discovered = [
                    m["name"].replace("models/", "")
                    for m in m_res.json().get("models", [])
                    if "generateContent" in m.get("supportedGenerationMethods", [])
                    and "gemini" in m.get("name", "").lower()
                    and "embedding" not in m.get("name", "").lower()
                ]
                for dm in discovered:
                    if dm not in gem_models:
                        gem_models.insert(0, dm) if "flash" in dm else gem_models.append(dm)
        except Exception as e:
            print(f"Gemini model discovery note: {e}")

        for gem_model in gem_models[:6]:
            try:
                resp = requests.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{gem_model}:generateContent?key={GEMINI_API_KEY}",
                    headers={"Content-Type": "application/json"},
                    json={
                        "contents": [{"parts": [{"text": system_prompt + "\n\n" + user_prompt}]}],
                        "generationConfig": {
                            "temperature": 0.65,
                            "responseMimeType": "application/json",
                        },
                    },
                    timeout=90,
                )
                if resp.status_code == 200:
                    raw = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                    print(f"Generated with Gemini ({gem_model})")
                    return parse_json_response(raw)
                print(f"Gemini ({gem_model}) HTTP {resp.status_code}: {resp.text[:180]}")
            except Exception as e:
                print(f"Gemini ({gem_model}) error: {e}")

    # 2. Groq API (Free Tier - auto-discovers active models)
    if GROQ_API_KEY:
        groq_models = []
        try:
            gm_res = requests.get(
                "https://api.groq.com/openai/v1/models",
                headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
                timeout=20,
            )
            if gm_res.status_code == 200:
                groq_models = [
                    m["id"]
                    for m in gm_res.json().get("data", [])
                    if not any(x in m["id"].lower() for x in ["whisper", "guard", "tts", "playai"])
                ]
        except Exception as e:
            print(f"Groq model discovery note: {e}")

        for groq_model in groq_models[:5]:
            try:
                resp = requests.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {GROQ_API_KEY}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": groq_model,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                        "temperature": 0.65,
                        "response_format": {"type": "json_object"},
                    },
                    timeout=90,
                )
                if resp.status_code == 200:
                    raw = resp.json()["choices"][0]["message"]["content"]
                    print(f"Generated with Groq ({groq_model})")
                    return parse_json_response(raw)
                print(f"Groq ({groq_model}) HTTP {resp.status_code}: {resp.text[:180]}")
            except Exception as e:
                print(f"Groq ({groq_model}) error: {e}")

    # 3. GitHub Models API

    if GH_TOKEN:
        gh_endpoints = [
            ("https://models.github.ai/inference/chat/completions", "openai/gpt-4o-mini"),
            ("https://models.github.ai/inference/chat/completions", "openai/gpt-4.1-mini"),
            ("https://models.github.ai/inference/chat/completions", "openai/gpt-4o"),
            ("https://models.inference.ai.azure.com/chat/completions", "gpt-4o-mini"),
        ]
        for url, model in gh_endpoints:
            try:
                resp = requests.post(
                    url,
                    headers={
                        "Authorization": f"Bearer {GH_TOKEN}",
                        "Accept": "application/vnd.github+json",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": model,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt},
                        ],
                        "temperature": 0.65,
                        "response_format": {"type": "json_object"},
                    },
                    timeout=90,
                )
                if resp.status_code == 200:
                    raw = resp.json()["choices"][0]["message"]["content"]
                    print(f"Generated with GitHub Models ({model})")
                    return parse_json_response(raw)
                print(f"GitHub Models ({model}) HTTP {resp.status_code}: {resp.text[:180]}")
            except Exception as e:
                print(f"GitHub Models ({model}) error: {e}")

    for model in ["openai-fast", "openai"]:
        try:
            resp = requests.post(
                "https://text.pollinations.ai/openai",
                headers={"Content-Type": "application/json"},
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": 0.65,
                },
                timeout=90,
            )
            if resp.status_code == 200:
                raw = resp.json()["choices"][0]["message"]["content"]
                print(f"Generated with Pollinations AI ({model})")
                return parse_json_response(raw)
            print(f"Pollinations ({model}) HTTP {resp.status_code}: {resp.text[:180]}")
        except Exception as e:
            print(f"Pollinations ({model}) error: {e}")

    return None


def update_blog_schema(blog_html, title, snippet, image, iso_date):
    """Injects/updates BlogPosting schema inside blog.html for SEO & GEO."""
    post_schema = {
        "@type": "BlogPosting",
        "headline": title,
        "description": snippet,
        "image": f"{SITE_URL}/{image}",
        "datePublished": iso_date,
        "dateModified": iso_date,
        "author": {"@type": "Person", "name": "Hassan Al-Sahraoui"},
        "publisher": {
            "@type": "Organization",
            "name": "Erg Chegaga Desert Tours",
            "logo": {"@type": "ImageObject", "url": f"{SITE_URL}/images/logo-gold.png"},
        },
        "mainEntityOfPage": f"{SITE_URL}/blog.html",
    }

    marker_start = '<script type="application/ld+json" id="autoblog-posts-schema">'
    if marker_start in blog_html:
        pattern = re.compile(
            r'(<script type="application/ld\+json" id="autoblog-posts-schema">\s*)(.*?)(\s*</script>)',
            re.DOTALL,
        )
        m = pattern.search(blog_html)
        if m:
            try:
                data = json.loads(m.group(2))
                posts = data.get("@graph", [])
                posts.insert(0, post_schema)
                data["@graph"] = posts[:25]
                new_block = m.group(1) + json.dumps(data, indent=2, ensure_ascii=False) + m.group(3)
                return blog_html[:m.start()] + new_block + blog_html[m.end():]
            except Exception:
                pass

    graph_block = (
        f'\n  {marker_start}\n'
        + json.dumps({"@context": "https://schema.org", "@graph": [post_schema]}, indent=2, ensure_ascii=False)
        + "\n  </script>"
    )
    return blog_html.replace("</head>", graph_block + "\n</head>", 1)


def already_published_today(iso_date):
    if not os.path.exists(USED_TOPICS_FILE):
        return False
    with open(USED_TOPICS_FILE, "r", encoding="utf-8") as f:
        return f"[{iso_date}]" in f.read()


def main():
    now_utc = datetime.now(timezone.utc)
    today_iso = now_utc.strftime("%Y-%m-%d")
    event_name = os.environ.get("GITHUB_EVENT_NAME", "workflow_dispatch")

    # Enforce strict 1 post/day and randomize posting hour on scheduled runs
    if event_name == "schedule":
        if already_published_today(today_iso):
            print(f"Article already published today ({today_iso}). Skipping.")
            exit(0)
        # Before the last daily slot (20:xx UTC), publish with ~35% probability for natural random timing
        if now_utc.hour < 20 and random.random() > 0.35:
            print(f"Random daily timing: deferring to a later hour today ({now_utc.hour:02d}:xx UTC).")
            exit(0)

    if not os.path.exists(TOPICS_FILE):
        print("topics.txt not found.")
        exit(1)

    with open(TOPICS_FILE, "r", encoding="utf-8") as f:
        topics = [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]

    if not topics:
        print("No remaining topics in topics.txt.")
        exit(0)

    selected_topic = topics[0]
    print(f"Publishing next SEO+AEO+GEO topic: {selected_topic}")

    article_data = generate_article(selected_topic)
    if not article_data or not article_data.get("content"):
        print("Failed to generate article.")
        exit(1)

    title = article_data.get("title", selected_topic).strip()
    category = article_data.get("category", "Travel Guide").strip()
    read_time = article_data.get("readTime", "6 min read").strip()
    snippet = article_data.get("snippet", "").strip()
    quick_answer = article_data.get("quickAnswer", "").strip()
    faqs = article_data.get("faqs", [])
    content = article_data.get("content", "").strip()
    image = select_best_image(selected_topic)
    filter_cat = map_filter_category(category)

    now = datetime.now(timezone.utc)
    full_date = now.strftime("%B %d, %Y").replace(" 0", " ")
    short_date = now.strftime("%b %d, %Y").replace(" 0", " ")
    iso_date = now.strftime("%Y-%m-%d")

    # Assemble AEO Quick Answer + Body + FAQ Block
    aeo_block = ""
    if quick_answer:
        aeo_block = (
            f'<div class="modal-pull-quote"><strong>Quick Answer:</strong> '
            f'{escape_html(quick_answer)}</div>\n'
        )

    faq_block = ""
    if isinstance(faqs, list) and faqs:
        items = ""
        for item in faqs[:3]:
            q = escape_html(str(item.get("q", "")).strip())
            a = escape_html(str(item.get("a", "")).strip())
            if q and a:
                items += f"<li><strong>{q}</strong><br>{a}</li>\n"
        if items:
            faq_block = f"\n<h3>Frequently Asked Questions</h3>\n<ul>\n{items}</ul>"

    full_body = aeo_block + content + select_video_block(selected_topic) + faq_block

    # French version assembly
    title_fr = article_data.get("title_fr", title).strip()
    category_fr = article_data.get("category_fr", category).strip()
    read_time_fr = article_data.get("readTime_fr", read_time).strip()
    snippet_fr = article_data.get("snippet_fr", snippet).strip()
    quick_answer_fr = article_data.get("quickAnswer_fr", quick_answer).strip()
    faqs_fr = article_data.get("faqs_fr", faqs)
    content_fr = article_data.get("content_fr", content).strip()

    aeo_block_fr = (
        f'<div class="modal-pull-quote"><strong>Réponse Rapide :</strong> '
        f'{escape_html(quick_answer_fr)}</div>\n'
        if quick_answer_fr else ""
    )
    faq_block_fr = ""
    if isinstance(faqs_fr, list) and faqs_fr:
        items_fr = ""
        for item in faqs_fr[:3]:
            q = escape_html(str(item.get("q", "")).strip())
            a = escape_html(str(item.get("a", "")).strip())
            if q and a:
                items_fr += f"<li><strong>{q}</strong><br>{a}</li>\n"
        if items_fr:
            faq_block_fr = f"\n<h3>Questions Fréquentes</h3>\n<ul>\n{items_fr}</ul>"

    full_body_fr = aeo_block_fr + content_fr + select_video_block(selected_topic) + faq_block_fr

    # 1. Inject into script.js articlesData & articlesDataFr
    with open(SCRIPT_JS_FILE, "r", encoding="utf-8") as f:
        script_js = f.read()

    existing_ids = [int(m) for m in re.findall(r'^\s*"(\d+)":\s*\{', script_js, re.MULTILINE)]
    next_id = str(max(existing_ids) + 1) if existing_ids else "10"

    safe_content = full_body.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${")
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

    safe_content_fr = full_body_fr.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${")
    js_entry_fr = (
        f'        "{next_id}": {{\n'
        f'            title: {json.dumps(title_fr, ensure_ascii=False)},\n'
        f'            category: {json.dumps(category_fr, ensure_ascii=False)},\n'
        f'            date: {json.dumps(full_date, ensure_ascii=False)},\n'
        f'            readTime: {json.dumps(read_time_fr, ensure_ascii=False)},\n'
        f'            image: {json.dumps(image, ensure_ascii=False)},\n'
        f'            author: "Hassan Al-Sahraoui (Guide du Désert)",\n'
        f'            content: `\n{safe_content_fr}\n            `\n'
        f'        }},\n'
    )
    fr_marker = "    const articlesDataFr = {"
    if fr_marker in script_js:
        script_js = script_js.replace(fr_marker, fr_marker + "\n" + js_entry_fr, 1)

    with open(SCRIPT_JS_FILE, "w", encoding="utf-8") as f:
        f.write(script_js)

    # 2. Inject card & BlogPosting schema into blog.html AND fr/blog.html
    def inject_blog_card(html_path, card_img, t, cat, rt, snip, read_label):
        with open(html_path, "r", encoding="utf-8") as f:
            bhtml = f.read()
        grid_marker = '<div class="blog-grid-full">'
        if grid_marker not in bhtml:
            return
        card_html = (
            f'\n            <!-- Auto-Blog Article {next_id} -->\n'
            f'            <article class="blog-card reveal" data-category="{filter_cat}">\n'
            f'              <div class="blog-image">\n'
            f'                <img src="{card_img}" alt="{escape_html(t)}" loading="lazy">\n'
            f'                <div class="blog-category">{escape_html(cat)}</div>\n'
            f'              </div>\n'
            f'              <div class="blog-content">\n'
            f'                <div class="blog-meta">\n'
            f'                  <span><i class="fas fa-calendar-alt"></i> {short_date}</span>\n'
            f'                  <span><i class="fas fa-clock"></i> {escape_html(rt)}</span>\n'
            f'                </div>\n'
            f'                <h3 class="blog-title">{escape_html(t)}</h3>\n'
            f'                <p class="blog-excerpt">{escape_html(snip)}</p>\n'
            f'                <button class="blog-read-more open-article-btn" data-article="{next_id}">{read_label} <i class="fas fa-arrow-right"></i></button>\n'
            f'              </div>\n'
            f'            </article>\n'
        )
        bhtml = bhtml.replace(grid_marker, grid_marker + card_html, 1)
        bhtml = update_blog_schema(bhtml, t, snip, image, iso_date)
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(bhtml)

    inject_blog_card(BLOG_HTML_FILE, image, title, category, read_time, snippet, "Read More")
    if os.path.exists(FR_BLOG_HTML_FILE):
        inject_blog_card(FR_BLOG_HTML_FILE, f"../{image}", title_fr, category_fr, read_time_fr, snippet_fr, "Lire la suite")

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

    # 4. Append latest article to llms-full.txt for GEO AI citation
    if os.path.exists(LLMS_FULL_FILE):
        with open(LLMS_FULL_FILE, "a", encoding="utf-8") as f:
            f.write(f"\n- [{iso_date}] **{title}** ({SITE_URL}/blog.html): {quick_answer or snippet}\n")

    # 5. Move topic from topics.txt to used_topics.txt
    remaining = topics[1:]
    with open(TOPICS_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(remaining) + ("\n" if remaining else ""))

    with open(USED_TOPICS_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{iso_date}] #{next_id} - {selected_topic}\n")

    print(f"Successfully published SEO+AEO+GEO Article #{next_id}: {title}")


if __name__ == "__main__":
    main()
