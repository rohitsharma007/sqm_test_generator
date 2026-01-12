# POC 1.0 – SQM Test Generation Pipeline

This project demonstrates a data ingestion and test generation pipeline:

- Java SQM libraries for Web and API with 10+ reusable methods each
- **NEW**: Web scraping capabilities with data export (JSON, CSV)
- **NEW**: 🤖 Smart Automation - AI-powered automation for ANY website with natural language instructions
- ADO test case template (YAML) for non-linear, step-based test cases
- Vector database (FAISS) storing embeddings of the Java libraries and templates
- Retriever + Prompt + LLM chain to generate test cases and TestNG-style scripts using SQM libraries

## Prerequisites

- macOS with Python 3.9+
- Java 17+
- Optional: [Ollama](https://ollama.com/) running a local model like `llama3` or `qwen2`

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

If using Ollama, ensure a model is pulled:

```bash
ollama pull llama3
```

## Usage

1. Run ingestion to build FAISS index from Java libs and templates:
```bash
python pipeline/ingest.py
```

2. Generate from inputs (acceptance criteria, swagger snippets, etc.):
```bash
# Run both agents
python pipeline/generate.py --input examples/inputs/acceptance_criteria.md --llm ollama --model llama3 --agent both

# Run TestcaseAgent only (produces ado_testcases.yaml)
python pipeline/generate.py --input examples/inputs/acceptance_criteria.md --llm ollama --model llama3 --agent testcase

# Run ScriptAgent only (produces TestSuiteGenerated.java)
python pipeline/generate.py --input examples/inputs/acceptance_criteria.md --llm ollama --model llama3 --agent script
```

Outputs will be saved to `outputs/` including:

- `ado_testcases.yaml` – ADO-style test case artifacts
- `TestSuiteGenerated.java` – TestNG-style suite using SQM libraries

### Quickstart: Execution Commands

```bash
# 1) Setup and activate environment
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt

# 2) Build embeddings index
python pipeline/ingest.py

# 3a) Generate with local LLM (Ollama)
python pipeline/generate.py --input examples/inputs/acceptance_criteria.md --llm ollama --model llama3 --agent both

# 3b) Generate using deterministic fallback (no external LLM)
python pipeline/generate.py --input examples/inputs/acceptance_criteria.md --llm hf --model tiny --agent both

# 4) View outputs
ls -la outputs
sed -n '1,120p' outputs/ado_testcases.yaml
sed -n '1,120p' outputs/TestSuiteGenerated.java
```

## Web Scraping Features

The framework now includes comprehensive web scraping capabilities:

### Quick Start - Scraping Examples

```bash
# Run table scraping example
cd java
mvn clean test -Dtest=TestScrapingTable

# Run product scraping example (with JSON export)
mvn clean test -Dtest=TestScrapingProducts

# Run advanced scraping examples
mvn clean test -Dtest=TestScrapingAdvanced
```

### Available Scraping Methods

**WebClient** (11 new methods):
- `extractText(selector)` - Extract text from single element
- `extractAllText(selector)` - Extract text from multiple elements
- `extractAttribute(selector, attribute)` - Extract any attribute value
- `extractLinks(selector)` - Extract all href attributes
- `extractImages(selector)` - Extract all src attributes
- `extractTable(selector)` - Extract table data as List<Map>
- `extractStructuredData(itemSelector, fields)` - Extract structured items
- `extractPageText()` - Extract all page text
- `countElements(selector)` - Count matching elements

**ScraperClient** (high-level API with data export):
- `scrapeToJson(url, itemSelector, fields, outputPath)` - Scrape and save to JSON
- `scrapeTableToCsv(url, tableSelector, outputPath)` - Scrape table to CSV
- `scrapeLinks(url, selector)` - Scrape links from page
- `scrapeImages(url, selector)` - Scrape images from page
- `scrapeText(url, selector)` - Scrape text elements

### Example Usage

```java
// Scrape product data to JSON
ScraperClient scraper = new ScraperClient();
Map<String, String> fields = new HashMap<>();
fields.put("name", "h4 a");
fields.put("price", ".price");

scraper.scrapeToJson(
    "https://demo.opencart.com/",
    ".product-thumb",
    fields,
    "target/scraped-data/products.json"
);
scraper.quit();
```

📖 **Full Documentation**: See [docs/web_scraping_guide.md](docs/web_scraping_guide.md) for comprehensive guide, examples, and best practices.

## 🤖 Smart Automation Features

**Automate ANY website with natural language instructions!**

The Smart Automation System uses AI to analyze pages, discover elements, and generate automation code without hardcoded selectors.

### Quick Start - Smart Automation

```bash
# Automate Amazon with natural language
cd pipeline
python smart_agent.py \
  --url "https://www.amazon.com" \
  --instructions "search for football shoe, click first item, add to cart" \
  --llm ollama \
  --model llama3

# Generated test will be in outputs/SmartTestGenerated.java

# Run the generated test
cd ../java
mvn clean test -Dtest=SmartTestGenerated

# Or use SmartWebClient directly in your tests
mvn clean test -Dtest=TestSmartAutomation
```

### How It Works

1. **Page Analysis** - Scrapes and analyzes page structure (inputs, buttons, forms, links)
2. **Instruction Parsing** - Parses natural language into action steps
3. **Element Discovery** - Maps instructions to actual page elements using AI + heuristics
4. **Code Generation** - Generates Java TestNG test with discovered selectors

### SmartWebClient Features

**Works across ANY e-commerce site** (Amazon, eBay, Walmart, etc.):

```java
SmartWebClient smart = new SmartWebClient();

// Same code works on ANY site!
smart.open("https://www.amazon.com");  // or ebay.com, walmart.com
smart.smartSearch("football shoe");     // Finds search box automatically
smart.smartClickFirstResult();          // Clicks first product
smart.smartAddToCart();                 // Finds add to cart button
smart.smartCheckout();                  // Proceeds to checkout

smart.screenshot("result");
smart.quit();
```

**Smart Methods**:
- `smartSearch(term)` - Finds and uses search functionality on any site
- `smartClickFirstResult()` - Clicks first search result
- `smartAddToCart()` - Finds and clicks add to cart button
- `smartCheckout()` - Proceeds to checkout
- `smartClickLogin()` - Clicks login/sign-in button
- `smartFillField(purpose, value)` - Fills forms intelligently
- `smartClickByText(text)` - Clicks elements containing text
- `smartExtractProductInfo()` - Extracts product details

### Example: Cross-Site Automation

```java
// Same automation works across multiple sites!
String[] sites = {
    "https://www.amazon.com",
    "https://www.ebay.com",
    "https://www.walmart.com"
};

SmartWebClient smart = new SmartWebClient();
for (String site : sites) {
    smart.open(site);
    smart.smartSearch("laptop");
    smart.smartClickFirstResult();
}
smart.quit();
```

### Natural Language Examples

```bash
# E-commerce checkout
--instructions "search for wireless headphones, click second result, add to cart, checkout"

# Form filling
--instructions "fill name with John Doe, fill email with john@example.com, click submit"

# Multi-step flow
--instructions "login with user@test.com, navigate to orders, download latest invoice"
```

📖 **Full Documentation**: See [docs/smart_automation_guide.md](docs/smart_automation_guide.md) for complete guide, architecture, and advanced usage.

## Structure

```
java/
  sqm-api/src/main/java/com/example/sqm/api/ApiClient.java
  sqm-web/src/main/java/com/example/sqm/web/
    WebClient.java       # Extended with scraping methods
    ScraperClient.java   # High-level scraping with data export
    SmartWebClient.java  # 🤖 Smart automation with dynamic element discovery
  sqm-suite/src/test/java/com/example/sqm/suite/
    TestScrapingTable.java
    TestScrapingProducts.java
    TestScrapingAdvanced.java
    TestSmartAutomation.java  # 🤖 Smart automation examples
templates/
  ado_testcase_template.yaml
pipeline/
  ingest.py
  generate.py
  page_analyzer.py        # 🤖 Page structure analysis
  instruction_parser.py   # 🤖 Natural language parsing
  element_discovery.py    # 🤖 AI-powered element mapping
  smart_agent.py          # 🤖 Smart automation orchestrator
examples/inputs/
  acceptance_criteria.md
  scraping_scenario.md         # Example scraping scenario
  smart_amazon_scenario.md     # 🤖 Smart automation scenario
docs/
  web_scraping_guide.md        # Comprehensive scraping documentation
  smart_automation_guide.md    # 🤖 Smart automation complete guide
outputs/
  page_analysis.json           # 🤖 Generated page analysis
  automation_plan.json         # 🤖 Generated automation plan
  SmartTestGenerated.java      # 🤖 Generated smart test
```

## Notes

- Embeddings use `FastEmbedEmbeddings` for lightweight, fast local embedding.
- FAISS index lives in `.vector_store/faiss_index/`.
- LLM can be local Ollama (`--llm ollama --model <name>`) or a deterministic fallback (`--llm hf`) that formats ADO YAML and Java without external inference.

## Java: Build and Run Tests

```bash
# From repository root
cd java
mvn -q -DskipTests=false test
```

This compiles `sqm-api` and `sqm-web`, and runs tests in `sqm-suite`. The generated `outputs/TestSuiteGenerated.java` is copied into the suite at build time and executed by TestNG.

## Azure DevOps Push (ADO)

Set environment variables:

```bash
export ADO_ORG="<your-org>"
export ADO_PROJECT="<your-project>"
export ADO_PAT="<your-personal-access-token>"
```

Dry run (show payloads without pushing):

```bash
python pipeline/ado_push.py --input outputs/ado_testcases.yaml --dry-run true
```

Live push:

```bash
python pipeline/ado_push.py --input outputs/ado_testcases.yaml --dry-run false
```

Note: Mapping steps to `Microsoft.VSTS.TCM.Steps` XML can be added to create structured step fields; currently steps are included in `System.Description`.
