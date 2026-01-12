# Web Scraping Guide

## Overview

The SQM Test Generation Pipeline now includes comprehensive web scraping capabilities, allowing you to extract data from websites and export it in various formats (JSON, CSV). This guide covers all available scraping methods and best practices.

## Architecture

### Components

1. **WebClient** - Extended with scraping methods (low-level)
2. **ScraperClient** - High-level scraping client with data export
3. **Data Export** - CSV and JSON serialization utilities

### Integration with Test Framework

The scraping functionality seamlessly integrates with the existing test automation framework, allowing you to combine testing and data extraction in a single workflow.

---

## WebClient Scraping Methods

The `WebClient` class has been extended with 11 new scraping methods:

### 1. Extract Single Text Element

```java
String text = webClient.extractText("h1");
```

Extracts text from a single element. Returns error message if element not found.

### 2. Extract Multiple Text Elements

```java
List<String> headings = webClient.extractAllText("h2");
```

Extracts text from all matching elements. Filters out empty strings.

### 3. Extract Attribute Value

```java
String href = webClient.extractAttribute("a.download", "href");
String src = webClient.extractAttribute("img.logo", "src");
```

Extracts any attribute from an element (href, src, class, data-*, etc.).

### 4. Extract All Links

```java
List<String> links = webClient.extractLinks("nav a");
```

Extracts href attributes from all matching anchor tags.

### 5. Extract All Images

```java
List<String> imageUrls = webClient.extractImages(".gallery img");
```

Extracts src attributes from all matching image tags.

### 6. Extract Table Data

```java
List<Map<String, String>> tableData = webClient.extractTable("#customers");
```

Extracts entire table into a list of row maps:
- Automatically detects headers (from `<thead>` or first row)
- Each row is a Map with column headers as keys
- Handles tables with/without explicit headers

**Example Output:**
```
[
  {"Company": "Alfreds", "Contact": "Maria", "Country": "Germany"},
  {"Company": "Centro", "Contact": "Francisco", "Country": "Mexico"},
  ...
]
```

### 7. Extract Structured Data

```java
Map<String, String> fields = new HashMap<>();
fields.put("title", "h3 a");
fields.put("price", ".price_color");
fields.put("availability", ".availability");

List<Map<String, String>> products = webClient.extractStructuredData(
    ".product_pod",  // Container selector
    fields           // Fields to extract
);
```

Powerful method for scraping structured content like product listings, blog posts, etc.

**Example Output:**
```
[
  {"title": "Product 1", "price": "$19.99", "availability": "In stock"},
  {"title": "Product 2", "price": "$29.99", "availability": "Out of stock"},
  ...
]
```

### 8. Extract Page Text

```java
String fullText = webClient.extractPageText();
```

Extracts all visible text from the entire page body.

### 9. Count Elements

```java
int linkCount = webClient.countElements("a");
int divCount = webClient.countElements("div.card");
```

Counts elements matching a selector (useful for pagination, validation).

---

## ScraperClient - High-Level API

The `ScraperClient` provides convenient methods with built-in data export:

### 1. Scrape to JSON

```java
ScraperClient scraper = new ScraperClient();

Map<String, String> fields = new HashMap<>();
fields.put("name", "h4 a");
fields.put("price", ".price");

String result = scraper.scrapeToJson(
    "https://demo.opencart.com/",
    ".product-thumb",
    fields,
    "target/scraped-data/products.json"
);

System.out.println(result); // "SCRAPED:20 items to target/scraped-data/products.json"
scraper.quit();
```

### 2. Scrape Table to CSV

```java
ScraperClient scraper = new ScraperClient();

String result = scraper.scrapeTableToCsv(
    "https://www.w3schools.com/html/html_tables.asp",
    "#customers",
    "target/scraped-data/table.csv"
);

System.out.println(result);
scraper.quit();
```

### 3. Scrape Links

```java
List<String> links = scraper.scrapeLinks(
    "https://example.com/",
    "nav a"
);
```

### 4. Scrape Images

```java
List<String> images = scraper.scrapeImages(
    "https://example.com/gallery",
    ".gallery img"
);
```

### 5. Scrape Text

```java
List<String> paragraphs = scraper.scrapeText(
    "https://example.com/blog",
    "article p"
);
```

### 6. Export to JSON (Manual)

```java
List<Map<String, String>> data = ...; // Your scraped data
String result = scraper.exportToJson(data, "output.json");
```

### 7. Export to CSV (Manual)

```java
List<Map<String, String>> data = ...; // Your scraped data
String result = scraper.exportToCsv(data, "output.csv");
```

---

## Complete Examples

### Example 1: Scrape E-commerce Products

```java
@Test
public void scrapeProducts() {
    ScraperClient scraper = new ScraperClient();
    try {
        Map<String, String> fields = new HashMap<>();
        fields.put("name", "h4 a");
        fields.put("price", ".price");
        fields.put("image", "img");

        String result = scraper.scrapeToJson(
            "https://demo.opencart.com/",
            ".product-thumb",
            fields,
            "target/scraped-data/products.json"
        );

        System.out.println(result);
        scraper.getWebClient().screenshot("products");
    } finally {
        scraper.quit();
    }
}
```

### Example 2: Scrape Table Data

```java
@Test
public void scrapeTable() {
    WebClient web = new WebClient();
    try {
        web.open("https://www.w3schools.com/html/html_tables.asp");
        Thread.sleep(2000);

        List<Map<String, String>> data = web.extractTable("#customers");

        System.out.println("Scraped " + data.size() + " rows");
        for (Map<String, String> row : data) {
            System.out.println(row);
        }
    } catch (Exception e) {
        e.printStackTrace();
    } finally {
        web.quit();
    }
}
```

### Example 3: Scrape News Headlines

```java
@Test
public void scrapeHeadlines() {
    WebClient web = new WebClient();
    try {
        web.open("https://news.ycombinator.com/");
        Thread.sleep(2000);

        List<String> headlines = web.extractAllText(".titleline > a");

        System.out.println("Found " + headlines.size() + " headlines:");
        for (int i = 0; i < Math.min(10, headlines.size()); i++) {
            System.out.println((i+1) + ". " + headlines.get(i));
        }
    } finally {
        web.quit();
    }
}
```

### Example 4: Scrape with Multiple Pages

```java
@Test
public void scrapeMultiplePages() {
    ScraperClient scraper = new ScraperClient();
    List<Map<String, String>> allData = new ArrayList<>();

    try {
        Map<String, String> fields = new HashMap<>();
        fields.put("title", "h3");
        fields.put("link", "a");

        for (int page = 1; page <= 3; page++) {
            String url = "https://example.com/products?page=" + page;
            scraper.open(url);
            Thread.sleep(2000);

            List<Map<String, String>> pageData =
                scraper.getWebClient().extractStructuredData(".product", fields);

            allData.addAll(pageData);
            System.out.println("Scraped page " + page + ": " + pageData.size() + " items");
        }

        scraper.exportToJson(allData, "target/scraped-data/all-products.json");
        System.out.println("Total items scraped: " + allData.size());

    } catch (Exception e) {
        e.printStackTrace();
    } finally {
        scraper.quit();
    }
}
```

---

## Best Practices

### 1. Respect Website Policies

- Check `robots.txt` before scraping
- Review website Terms of Service
- Add delays between requests (1-2 seconds)
- Don't overload servers with concurrent requests

### 2. Error Handling

```java
try {
    List<String> data = web.extractAllText(".selector");
    if (data.isEmpty() || data.get(0).startsWith("EXTRACT_ERROR:")) {
        System.err.println("Extraction failed");
    }
} catch (Exception e) {
    System.err.println("Scraping error: " + e.getMessage());
}
```

### 3. Use Appropriate Waits

```java
web.open("https://example.com/");
Thread.sleep(2000); // Allow dynamic content to load

// Or use explicit waits
web.waitForVisible(".product-list");
List<String> products = web.extractAllText(".product-name");
```

### 4. Handle Dynamic Content

For JavaScript-heavy sites:

```java
web.open("https://spa-app.com/");
Thread.sleep(3000); // Wait for JS to render
web.waitForVisible(".dynamic-content");
// Now scrape
```

### 5. Validate Scraped Data

```java
List<Map<String, String>> data = web.extractTable("table");

if (data.isEmpty()) {
    System.err.println("No data found!");
} else if (data.get(0).containsKey("ERROR")) {
    System.err.println("Error: " + data.get(0).get("ERROR"));
} else {
    System.out.println("Successfully scraped " + data.size() + " rows");
}
```

### 6. Use CSS Selectors Effectively

```java
// Good: Specific selectors
".product-card .price"
"#main-table tbody tr"
"article[data-type='blog-post'] h2"

// Avoid: Overly generic
"div"
"span"
"*"
```

---

## Integration with AI Generation Pipeline

The AI pipeline can now generate scraping scripts:

### 1. Re-ingest with Scraping Methods

```bash
cd pipeline
python ingest.py
```

This indexes `WebClient.java` and `ScraperClient.java` with all scraping methods.

### 2. Create Scraping Scenario

Create a file in `examples/inputs/` describing your scraping needs:

```markdown
# Scraping Scenario: Product Price Monitoring

## Objective
Scrape product prices from e-commerce site daily

## Target
- URL: https://demo.opencart.com/
- Elements: .product-thumb
- Fields: name (h4 a), price (.price)
- Output: target/prices.json

## Acceptance Criteria
- Extract all products on homepage
- Save to JSON with timestamp
- Handle missing prices gracefully
```

### 3. Generate Scraping Script

```bash
python generate.py --input examples/inputs/scraping_scenario.md
```

The AI will generate a TestNG test using appropriate scraping methods.

---

## Data Export Formats

### JSON Format

```json
[
  {
    "name": "Product 1",
    "price": "$19.99",
    "availability": "In stock"
  },
  {
    "name": "Product 2",
    "price": "$29.99",
    "availability": "Out of stock"
  }
]
```

### CSV Format

```csv
Company,Contact,Country
Alfreds Futterkiste,Maria Anders,Germany
Centro comercial,Francisco Chang,Mexico
Ernst Handel,Roland Mendel,Austria
```

---

## Troubleshooting

### Issue: Empty Results

**Cause**: Selector doesn't match any elements

**Solution**:
```java
// First check if elements exist
int count = web.countElements(".my-selector");
if (count == 0) {
    System.err.println("No elements found for selector: .my-selector");
}
```

### Issue: Timeout Errors

**Cause**: Elements load slowly or don't exist

**Solution**:
```java
// Use explicit waits
web.waitForVisible(".slow-loading-element");
List<String> data = web.extractAllText(".slow-loading-element");
```

### Issue: Stale Element Reference

**Cause**: Page changed after element was found

**Solution**:
```java
// Re-find elements before extraction
web.open(url);
Thread.sleep(2000);
// Don't store element references, extract immediately
List<String> data = web.extractAllText(".selector");
```

### Issue: CSV Export with Commas in Data

**Cause**: Data contains commas

**Solution**: The ScraperClient automatically handles CSV escaping:
- Wraps values containing commas in quotes
- Escapes existing quotes by doubling them
- Handles newlines in data

---

## API Reference Summary

### WebClient Scraping Methods

| Method | Return Type | Description |
|--------|------------|-------------|
| `extractText(selector)` | String | Single element text |
| `extractAllText(selector)` | List\<String\> | Multiple elements text |
| `extractAttribute(selector, attr)` | String | Element attribute value |
| `extractLinks(selector)` | List\<String\> | All href attributes |
| `extractImages(selector)` | List\<String\> | All src attributes |
| `extractTable(selector)` | List\<Map\<String, String\>\> | Table rows as maps |
| `extractStructuredData(itemSelector, fields)` | List\<Map\<String, String\>\> | Structured item data |
| `extractPageText()` | String | Full page text |
| `countElements(selector)` | int | Element count |

### ScraperClient Methods

| Method | Return Type | Description |
|--------|------------|-------------|
| `scrapeToJson(url, itemSel, fields, output)` | String | Scrape and save to JSON |
| `scrapeTableToCsv(url, tableSel, output)` | String | Scrape table to CSV |
| `scrapeLinks(url, selector)` | List\<String\> | Scrape links from page |
| `scrapeImages(url, selector)` | List\<String\> | Scrape images from page |
| `scrapeText(url, selector)` | List\<String\> | Scrape text from page |
| `exportToJson(data, output)` | String | Export data to JSON |
| `exportToCsv(data, output)` | String | Export data to CSV |

---

## Performance Tips

1. **Use Headless Mode** (for faster scraping):
```java
// Modify WebClient constructor to add:
options.addArguments("--headless=new");
```

2. **Minimize Wait Times**:
```java
Thread.sleep(1000); // Instead of 3000
```

3. **Scrape Only What You Need**:
```java
// Good: Specific fields
fields.put("price", ".price");

// Avoid: Extracting entire page
String fullPage = web.extractPageText();
```

4. **Batch Processing**:
```java
// Process multiple items before export
List<Map<String, String>> allData = new ArrayList<>();
for (String url : urls) {
    allData.addAll(scrapeUrl(url));
}
scraper.exportToJson(allData, "output.json");
```

---

## Legal and Ethical Considerations

⚠️ **Important**: Web scraping may be subject to legal restrictions:

- Always check the website's Terms of Service
- Respect robots.txt directives
- Don't scrape personal data without consent (GDPR, CCPA)
- Use rate limiting to avoid server overload
- Consider using official APIs when available
- For commercial use, consult with legal counsel

This framework is intended for:
- Testing and QA purposes
- Educational use
- Scraping public data with permission
- Internal business intelligence

---

## Next Steps

1. **Run Example Tests**:
```bash
cd java
mvn clean test -Dtest=TestScrapingTable
mvn clean test -Dtest=TestScrapingProducts
mvn clean test -Dtest=TestScrapingAdvanced
```

2. **Create Your Own Scenarios**:
- Add scenario to `examples/inputs/`
- Run AI generation pipeline
- Review and customize generated tests

3. **Extend Functionality**:
- Add custom scraping methods to WebClient
- Create domain-specific scrapers
- Integrate with databases or APIs

---

## Support

For issues or questions:
- Check existing test examples in `java/sqm-suite/src/test/java/`
- Review scenario documentation in `examples/inputs/`
- Refer to main README for pipeline setup

Happy scraping! 🕷️
