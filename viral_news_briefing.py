#!/usr/bin/env python3
"""
Daily Viral News Briefing Generator for LinkedIn Contrarian Posts
Runs at 6am daily. Searches for viral AI, care agency, and solopreneur news.
Generates contrarian angle suggestions based on proven post patterns.
"""

import os
import json
import datetime
from pathlib import Path

# Suppress SSL warnings
import warnings
warnings.filterwarnings("ignore")

from dotenv import load_dotenv
load_dotenv()

from firecrawl import FirecrawlApp
import anthropic

OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR", "./output"))

SEARCH_QUERIES = [
    # AI viral news
    "viral AI news this week",
    "AI agents replacing jobs controversy",
    "AI startups funding news trending",
    "Sam Altman OpenAI latest news",
    "Alex Hormozi AI business automation",
    "Claude Anthropic Google Gemini latest",
    # Care agencies UK
    "UK care agency CQC news",
    "social care UK staffing crisis AI",
    "care home technology automation UK",
    # Solopreneur / SMB
    "solopreneur AI tools viral",
    "small business automation AI trending",
    "one person business million revenue AI",
    # Platform-specific viral
    "AI trending Twitter X today",
    "AI YouTube viral video this week",
    "AI Instagram reel viral business",
    # UK specific
    "UK AI economy small business",
    "UK trades business technology",
]

CONTRARIAN_SYSTEM_PROMPT = """You are a LinkedIn content strategist helping generate contrarian post angles from viral news.

PROVEN winning post patterns (from analytics):
1. **Authority-jacking**: Take a big name's viral take (McKinsey, Mark Cuban, Gartner, CNBC) and add a contrarian lens. 23.5K impressions.
2. **"Guy on Twitter claims..."** format: Debunk or reality-check viral AI claims. 19.7K impressions.
3. **UK vs US divide**: "Two AI economies" angle — what works in Silicon Valley vs what UK SMBs actually need. 14K impressions.
4. **Practical implementation stories**: Real results from real businesses.
5. **Save-worthy insight density**: Best posts get 30+ saves because they contain frameworks/data people bookmark.

Target audience: Founders, CEOs, Managing Directors. Mostly 2-10 employee companies. IT consulting, financial services, business consulting.

Your job: For each viral news item, generate 1-2 contrarian angle suggestions that could be used for a LinkedIn post. The angle should:
- Challenge the mainstream narrative
- Tie back to UK SMBs, care agencies, or solopreneurs specifically
- Be opinionated and slightly provocative (but not offensive)
- Include a hook line that could be used as the first line of a post
- Reference the source so the author can credit/react to it

Format each item as markdown with clear structure."""


def search_viral_news():
    """Search for viral news across all categories."""
    app = FirecrawlApp(api_key=os.environ.get("FIRECRAWL_API_KEY"))
    all_results = []

    for query in SEARCH_QUERIES:
        try:
            results = app.search(query, limit=3, tbs="qdr:d")  # qdr:d = past day
            if results and hasattr(results, "web") and results.web:
                for item in results.web:
                    all_results.append({
                        "title": getattr(item, "title", ""),
                        "url": getattr(item, "url", ""),
                        "description": getattr(item, "description", "")[:300],
                        "query": query,
                    })
            if results and hasattr(results, "news") and results.news:
                for item in results.news:
                    all_results.append({
                        "title": getattr(item, "title", ""),
                        "url": getattr(item, "url", ""),
                        "description": getattr(item, "description", "")[:300],
                        "query": query,
                    })
        except Exception as e:
            print(f"  Warning: Search failed for '{query}': {e}")
            continue

    # Deduplicate by URL
    seen_urls = set()
    unique_results = []
    for r in all_results:
        if r["url"] and r["url"] not in seen_urls:
            seen_urls.add(r["url"])
            unique_results.append(r)

    return unique_results


def generate_briefing(news_items):
    """Use Anthropic API to filter, rank, and generate contrarian angles."""
    client = anthropic.Anthropic()

    news_text = "\n\n".join([
        f"**{i+1}. {item['title']}**\nURL: {item['url']}\nCategory: {item['query']}\nSummary: {item['description']}"
        for i, item in enumerate(news_items)
    ])

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4000,
        system=CONTRARIAN_SYSTEM_PROMPT,
        messages=[{
            "role": "user",
            "content": f"""Here are {len(news_items)} news items I found today.

Your tasks:
1. Pick the TOP 5-10 most viral/contrarian-worthy items. Prioritise by:
   - Engagement potential (would this spark debate on LinkedIn?)
   - Relevance to the target audience (UK SMBs, care agencies, solopreneurs)
   - Authority-jacking potential (big names, big reports, big claims)
   - Recency and freshness

2. For each selected item, provide:
   - The news headline and source URL
   - Why it's worth posting about (1 line)
   - 1-2 contrarian angle suggestions with hook lines
   - Which proven format it best fits (authority-jack, debunk, UK-divide, implementation story, or framework/data)

3. Rate each item's virality potential: HIGH / MEDIUM / LOW

Format as clean markdown. Start with a "TOP PICK" — the single best opportunity today.

Here are the news items:

{news_text}"""
        }]
    )

    return response.content[0].text


def main():
    today = datetime.date.today().strftime("%Y-%m-%d")
    day_name = datetime.date.today().strftime("%A")
    print(f"=== Viral News Briefing: {day_name} {today} ===\n")

    # Ensure output directory exists
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Step 1: Search
    print("Searching for viral news...")
    news_items = search_viral_news()
    print(f"Found {len(news_items)} unique items.\n")

    if not news_items:
        print("No news items found. Check API keys and connectivity.")
        return

    # Step 2: Generate briefing with contrarian angles
    print("Generating contrarian angles...")
    briefing = generate_briefing(news_items)

    # Step 3: Save to file
    filename = f"briefing-{today}.md"
    filepath = OUTPUT_DIR / filename

    with open(filepath, "w") as f:
        f.write(f"# Daily Viral News Briefing — {day_name} {today}\n\n")
        f.write(f"*Generated at {datetime.datetime.now().strftime('%H:%M')} | {len(news_items)} sources scanned*\n\n")
        f.write("---\n\n")
        f.write(briefing)
        f.write("\n\n---\n\n")
        f.write("*Use these angles to draft contrarian LinkedIn posts. Best posting times: 7:00-8:30 AM or 7:00 PM.*\n")

    print(f"\nBriefing saved: {filepath}")

    # Also save a symlink to latest
    latest = OUTPUT_DIR / "latest.md"
    if latest.exists() or latest.is_symlink():
        latest.unlink()
    latest.symlink_to(filepath)
    print(f"Latest link updated: {latest}")


if __name__ == "__main__":
    main()
