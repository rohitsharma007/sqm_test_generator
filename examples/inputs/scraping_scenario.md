# Web Scraping Scenario: Product Data Collection

## Objective
Scrape product information from an e-commerce website and export to JSON/CSV format for analysis.

## Preconditions
- Target website is accessible
- Chrome browser is available
- Output directory exists

## Test Data
- **URL**: https://demo.opencart.com/
- **Output Format**: JSON
- **Output Path**: target/scraped-data/products.json

## Scraping Specification

### Target Elements
- **Product Container**: `.product-thumb`
- **Product Name**: `h4 a` (within container)
- **Product Price**: `.price` (within container)
- **Product Image**: `img` (src attribute)

### Acceptance Criteria
1. Successfully navigate to the target URL
2. Identify all product containers on the page
3. Extract specified fields from each product:
   - Product name (text)
   - Product price (text)
   - Product image URL (src attribute)
4. Export extracted data to JSON file
5. Verify JSON file is created and contains valid data
6. Handle errors gracefully (missing elements, network issues)

## Test Steps

### Step 1: Initialize Scraper
```java
ScraperClient scraper = new ScraperClient();
```

### Step 2: Navigate to Target URL
```java
scraper.open("https://demo.opencart.com/");
Thread.sleep(2000); // Allow page to load
```

### Step 3: Define Data Fields
```java
Map<String, String> fields = new HashMap<>();
fields.put("name", "h4 a");
fields.put("price", ".price");
fields.put("image", "img");
```

### Step 4: Scrape and Export
```java
String result = scraper.scrapeToJson(
    "https://demo.opencart.com/",
    ".product-thumb",
    fields,
    "target/scraped-data/products.json"
);
System.out.println(result);
```

### Step 5: Verify Output
- Check that JSON file exists at target path
- Verify file contains array of product objects
- Validate each object has required fields

### Step 6: Cleanup
```java
scraper.quit();
```

## Expected Results
- JSON file created at specified path
- File contains array of product objects
- Each product has: name, price, image fields
- Minimum 10 products scraped (depending on page content)
- No errors or exceptions thrown

## Alternative Scenarios

### Scenario A: Scrape Table Data to CSV
```java
String result = scraper.scrapeTableToCsv(
    "https://www.w3schools.com/html/html_tables.asp",
    "#customers",
    "target/scraped-data/table-data.csv"
);
```

### Scenario B: Scrape Links Only
```java
List<String> links = scraper.scrapeLinks(
    "https://demo.opencart.com/",
    "nav a"
);
System.out.println("Found " + links.size() + " links");
```

### Scenario C: Scrape Images Only
```java
List<String> images = scraper.scrapeImages(
    "https://demo.opencart.com/",
    ".product-thumb img"
);
System.out.println("Found " + images.size() + " images");
```

## Error Handling
- **Timeout**: Wait up to 15 seconds for elements
- **Missing Elements**: Return empty string or empty list
- **Network Errors**: Return error message with details
- **Invalid Selectors**: Return error message

## Performance Considerations
- Add appropriate delays between requests (2 seconds recommended)
- Limit concurrent scraping operations
- Respect robots.txt and website terms of service
- Use headless mode for faster execution (optional)

## Tags
`scraping`, `data-extraction`, `e-commerce`, `json-export`, `automation`

## Related Files
- **Java Test**: `java/sqm-suite/src/test/java/com/example/sqm/suite/TestScrapingProducts.java`
- **WebClient**: `java/sqm-web/src/main/java/com/example/sqm/web/WebClient.java`
- **ScraperClient**: `java/sqm-web/src/main/java/com/example/sqm/web/ScraperClient.java`
