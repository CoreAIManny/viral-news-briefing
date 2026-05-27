# Viral News Briefing

**6am daily cron: Firecrawl scrapes viral news, Claude generates contrarian LinkedIn angles.**

## The Problem

Manually scanning news feeds, Twitter/X, and industry sites for content angles is time-consuming and reactive. By the time you find something worth posting about, the window for a hot take has closed. Content creators need a system that surfaces viral stories *before* their first coffee.

## How It Works

1. **Firecrawl** scrapes trending and viral content across AI, UK care sector, solopreneur, and SMB news -- 17 targeted search queries covering multiple categories
2. Results are deduplicated by URL and consolidated into a single feed
3. **Claude** (Anthropic) analyses the feed for contrarian angles, ranking items by virality potential, debate-worthiness, and authority-jacking opportunity
4. A structured markdown briefing is output with hook lines, format recommendations, and source links -- ready to draft posts from

The briefing lands in your output folder by 6am. Open it, pick your angle, write the post.

## Tech Stack

- **Python 3** -- single-file script, no framework overhead
- **Firecrawl API** -- web search and scraping
- **Claude API** (Anthropic) -- contrarian angle generation and ranking
- **cron** -- daily scheduling

## Setup

### 1. Clone and install

```bash
git clone https://github.com/CoreAIManny/viral-news-briefing.git
cd viral-news-briefing
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env with your API keys
```

Required keys:
- `FIRECRAWL_API_KEY` -- get one at [firecrawl.dev](https://firecrawl.dev)
- `ANTHROPIC_API_KEY` -- get one at [console.anthropic.com](https://console.anthropic.com)
- `OUTPUT_DIR` -- where briefings are saved (defaults to `./output`)

### 3. Run manually

```bash
python3 viral_news_briefing.py
```

Or use the wrapper script:

```bash
chmod +x run_briefing.sh
./run_briefing.sh
```

### 4. Schedule with cron

Open your crontab:

```bash
crontab -e
```

Add a line to run at 6am daily:

```cron
0 6 * * * /path/to/viral-news-briefing/run_briefing.sh
```

Briefings are saved as `briefing-YYYY-MM-DD.md` with a `latest.md` symlink always pointing to the most recent output.

## Output

Each briefing includes:
- **Top Pick** -- the single best contrarian opportunity of the day
- **5-10 ranked items** with virality ratings (HIGH / MEDIUM / LOW)
- **Hook lines** ready to use as LinkedIn post openers
- **Format recommendations** (authority-jack, debunk, UK-divide, implementation story, framework/data)
- **Source URLs** for crediting and reacting

## License

Apache 2.0 -- see [LICENSE](LICENSE).
