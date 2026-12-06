# XML Sitemap Generator

A Python CLI tool that generates XML sitemaps — either by crawling a website or from a URL list. Outputs Google-compliant `sitemap.xml` ready for Search Console submission.

## Features

- Auto-crawl mode: discovers pages by following internal links
- File mode: generate from a list of URLs
- Configurable `changefreq` and `priority`
- Max page limit for large sites
- Standards-compliant XML output

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Crawl a site and generate sitemap
python sitemap_generator.py https://example.com

# Generate from a URL list
python sitemap_generator.py urls.txt

# Custom output and settings
python sitemap_generator.py https://example.com -o sitemap.xml -m 500 --changefreq daily --priority 0.9
```

## Example Output

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://example.com/</loc>
    <lastmod>2026-12-06</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.8</priority>
  </url>
</urlset>
```

## License

MIT
