# LLM Web Automation - Complete Usage Guide

## Table of Contents
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage Modes](#usage-modes)
- [Examples](#examples)
- [Configuration](#configuration)
- [Advanced Features](#advanced-features)
- [Troubleshooting](#troubleshooting)

## Installation

### Prerequisites
- Python 3.9+
- Chrome or Firefox browser
- ChromeDriver or GeckoDriver (installed automatically with Selenium)
- Ollama with llama3 model (for LLM features)

### Setup

```bash
cd llm-web-automation
pip install -r requirements.txt

# If using Ollama (recommended)
ollama pull llama3
```

## Quick Start

### 1. Simple Automation from Prompt

```bash
python main.py --prompt "open Google and search for Coforge and click on careers"
```

This will:
1. Parse your natural language prompt using LLM
2. Generate action sequences
3. Create Python and Java automation scripts
4. Save JSON action files

### 2. Record Your Actions

```bash
python main.py --mode record --url "https://www.google.com"
```

Perform actions in the browser, then press Enter. The system will:
1. Record all your clicks, inputs, and navigation
2. Generate selectors automatically
3. Create automation scripts from your actions

### 3. Generate from Existing Session

```bash
python main.py --mode generate --session output/sessions/my_session.json
```

## Usage Modes

### Mode 1: Prompt-Based Generation

Generate automation from natural language:

```bash
# Basic usage
python main.py --prompt "your automation description"

# With starting URL
python main.py --prompt "search for laptops" --url "https://www.amazon.com"

# Generate Java code
python main.py --prompt "your prompt" --language java

# Generate JSON only
python main.py --prompt "your prompt" --output json

# Use different LLM model
python main.py --prompt "your prompt" --llm ollama --model llama3
```

**Example Prompts:**

```bash
# Simple search
--prompt "open Google, search for Python tutorials, click first result"

# E-commerce flow
--prompt "go to Amazon, search for wireless mouse, filter by 4+ stars, add first item to cart"

# Form filling
--prompt "open contact form, fill name as John Doe, email as john@test.com, message as Hello, submit"

# Multi-page with login
--prompt "login with user@test.com and password123, navigate to settings, update profile name, save changes"
```

### Mode 2: Live Recording

Record real user interactions:

```bash
# Start recording
python main.py --mode record --url "https://example.com"

# Headless recording (no visible browser)
python main.py --mode record --url "https://example.com" --headless
```

**Recording Process:**
1. Browser opens to the specified URL
2. Perform your actions (clicks, typing, navigation)
3. Press Enter in terminal when done
4. System generates scripts from your actions

### Mode 3: Session Generation

Generate code from saved sessions:

```bash
# Generate Python code
python main.py --mode generate --session output/sessions/my_session.json --language python

# Generate Java code
python main.py --mode generate --session output/sessions/my_session.json --language java

# Generate both code and JSON
python main.py --mode generate --session output/sessions/my_session.json --output both
```

## Examples

### Example 1: Google Search

```bash
python main.py --prompt "open Google and search for Coforge and click on careers"
```

**Generated Python:**
```python
from selenium import webdriver

driver = webdriver.Chrome()
driver.get("https://www.google.com")

search_box = driver.find_element(By.NAME, "q")
search_box.send_keys("Coforge")
search_box.submit()

careers_link = driver.find_element(By.PARTIAL_LINK_TEXT, "careers")
careers_link.click()

driver.quit()
```

### Example 2: E-commerce Checkout

```bash
python main.py \
  --prompt "search for laptop, click first item, add to cart" \
  --url "https://www.amazon.com" \
  --language java
```

### Example 3: Form Automation

```bash
python main.py --prompt "fill contact form: name John, email john@test.com, submit"
```

### Example 4: Multi-Page Navigation

```bash
python main.py --prompt "login, go to dashboard, download latest report, logout"
```

## Configuration

### Configuration File

Edit `config/config.yaml`:

```yaml
llm:
  provider: ollama
  model: llama3
  temperature: 0.3

browser:
  driver: chrome
  headless: false
  timeout: 30

output:
  format: both  # code, json, both
  language: python
  test_framework: pytest
```

### Command-Line Overrides

Override config with CLI arguments:

```bash
python main.py \
  --prompt "your prompt" \
  --llm ollama \
  --model llama3 \
  --output both \
  --language python \
  --headless
```

## Advanced Features

### 1. Authentication Flows

The system automatically detects and handles login:

```bash
python main.py --prompt "login with user@test.com, navigate to reports, download PDF"
```

Features:
- Detects username/password fields
- Handles various authentication methods
- Maintains session state

### 2. Multi-Page Crawling

Navigate across multiple pages:

```bash
python main.py --prompt "start at homepage, click products, filter by category, click details, capture info"
```

### 3. Dynamic Content Handling

Automatically waits for:
- AJAX requests
- Dynamic DOM updates
- Lazy-loaded content
- Modal dialogs

### 4. Smart Element Detection

Uses multiple strategies:
1. **AI-Generated Selectors**: LLM generates optimal selectors
2. **Fallback Selectors**: Multiple selectors per element
3. **Text-Based**: Finds elements by text content
4. **Attribute-Based**: Uses multiple attributes

### 5. Network and Console Logging

Captures:
- Network requests/responses
- Console logs and errors
- Performance metrics
- Screenshots at each step

## Output Files

After running automation, find outputs in:

```
output/
├── code/
│   ├── {session_id}_automation.py
│   └── GeneratedAutomationTest.java
├── json/
│   ├── {session_id}_actions.json
│   └── {session_id}_replay.json
└── sessions/
    └── {session_id}.json
```

### Output Formats

**1. Python Code (`_automation.py`)**
- Selenium-based script
- Ready to execute
- Includes error handling

**2. Java Code (`GeneratedAutomationTest.java`)**
- TestNG test class
- Integrates with existing test suite
- Maven-compatible

**3. JSON Actions (`_actions.json`)**
- Structured action sequence
- All metadata and selectors
- Can be replayed

**4. Replay Script (`_replay.json`)**
- Optimized for replay engines
- Minimal format
- Tool-independent

## Running Generated Code

### Python

```bash
cd output/code
python session_123_automation.py
```

### Java

```bash
# Copy to test directory
cp output/code/GeneratedAutomationTest.java java/sqm-web/src/test/java/com/example/sqm/web/generated/

# Run with Maven
cd java
mvn test -Dtest=GeneratedAutomationTest
```

## Troubleshooting

### Issue: "Module not found"

```bash
pip install -r requirements.txt
```

### Issue: "LLM connection failed"

Check Ollama is running:
```bash
ollama list
ollama pull llama3
```

### Issue: "Element not found"

The system generates fallback selectors. If still failing:
1. Check selector in generated JSON
2. Manually verify element exists
3. Increase timeout in config

### Issue: "Browser not starting"

```bash
# Install/update ChromeDriver
pip install --upgrade selenium

# Or use headless mode
python main.py --prompt "your prompt" --headless
```

### Issue: "Slow generation"

```bash
# Use faster model
python main.py --prompt "your prompt" --model llama3:7b

# Or run in background
python main.py --prompt "your prompt" > output.log &
```

## Best Practices

### 1. Clear Prompts

✅ Good: "open Google, search for Coforge, click careers link"
❌ Bad: "go to Google and do stuff"

### 2. Specific URLs

✅ Good: `--url "https://www.google.com"`
❌ Bad: `--url "google"`

### 3. Logical Steps

Break complex flows into steps:
```bash
--prompt "login, then navigate to reports, then download Q4 summary, then logout"
```

### 4. Use Recording for Complex Flows

For complicated interactions, use record mode:
```bash
python main.py --mode record --url "https://complex-site.com"
```

### 5. Verify Generated Code

Always review generated code before production use.

## Integration with Main Project

### Use with SQM Test Generator

```python
# In your pipeline
from llm_web_automation.core.llm_interpreter import LLMInterpreter
from llm_web_automation.generators.code_generator import CodeGenerator

interpreter = LLMInterpreter()
actions = interpreter.parse_prompt("your automation flow")

generator = CodeGenerator()
code = generator.generate_java(session)
```

### Extend with Custom Actions

Add custom actions in `models/action_model.py`:

```python
class ActionType(str, Enum):
    # ... existing actions
    CUSTOM_ACTION = "custom_action"
```

## CLI Reference

```
usage: main.py [-h] [--mode {prompt,record,generate}] [--prompt PROMPT]
               [--url URL] [--session SESSION] [--llm {ollama,openai,anthropic}]
               [--model MODEL] [--output {code,json,both}]
               [--language {python,java}] [--headless] [--config CONFIG]
               [--verbose]

Options:
  --mode              Operation mode (prompt, record, generate)
  --prompt            Natural language prompt
  --url               Starting URL
  --session           Session file path (for generate mode)
  --llm               LLM provider (ollama, openai, anthropic)
  --model             LLM model name
  --output            Output format (code, json, both)
  --language          Code language (python, java)
  --headless          Run browser in headless mode
  --config            Config file path
  --verbose           Verbose logging
```

## Support

For issues or questions:
1. Check this guide
2. Review example files in `examples/`
3. Check logs in `logs/automation.log`
4. Refer to main project README

## Next Steps

- Try the examples in `examples/` directory
- Customize configuration in `config/config.yaml`
- Integrate with your existing test suite
- Build custom automation workflows
