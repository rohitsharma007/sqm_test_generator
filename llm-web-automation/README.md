# LLM-Powered Web Automation System

AI-driven web scraping and automation that interprets natural language prompts and generates executable automation code or JSON action sequences.

## Overview

This system allows you to automate web interactions using natural language prompts. It captures user actions, interprets navigation requirements, handles dynamic content, and generates:

- **Automation Code**: Python/Java scripts ready to execute
- **JSON Action Files**: Structured action sequences with selectors and metadata
- **Test Cases**: Full test scenarios with assertions

## Features

### 🧠 LLM-Powered Interpretation
- Natural language prompt understanding
- Dynamic selector generation
- Context-aware navigation
- Smart element detection

### 🎬 Action Recording
- Browser interaction capture
- Element selector recording
- Network request logging
- Screenshot capture at each step

### 🔐 Complex Scenario Support
- Login and authentication flows
- Multi-page navigation
- Dynamic content handling
- Session management
- Form interactions across pages

### 📝 Multiple Output Formats
- **Python Code**: Selenium/Playwright scripts
- **Java Code**: Selenium TestNG tests
- **JSON**: Action sequences for replay
- **Test Cases**: Full ADO/Jira test scenarios

## Quick Start

### 1. Installation

```bash
cd llm-web-automation
pip install -r requirements.txt
```

### 2. Basic Usage

```bash
# Run automation from natural language prompt
python main.py --prompt "open Google and search for Coforge and click on careers"

# Record live user actions
python main.py --mode record --url "https://example.com"

# Generate from recorded session
python main.py --mode generate --session output/session_123.json
```

### 3. Example Prompts

```bash
# Simple search flow
--prompt "open Google, search for Python tutorials, click first result"

# E-commerce flow
--prompt "go to Amazon, search for laptop, filter by price under 1000, add first item to cart"

# Multi-page with login
--prompt "login to portal with user@test.com, navigate to reports, download Q4 summary, logout"

# Form filling
--prompt "open contact form, fill name as John, email as john@test.com, message as Hello, submit"
```

## Architecture

```
llm-web-automation/
├── core/                    # Core components
│   ├── llm_interpreter.py   # LLM prompt interpreter
│   ├── action_recorder.py   # Action recording engine
│   ├── element_detector.py  # Smart element detection
│   ├── session_manager.py   # Session and state management
│   └── page_analyzer.py     # Page structure analysis
├── generators/              # Code generators
│   ├── code_generator.py    # Python/Java code generation
│   ├── json_generator.py    # JSON action sequence generation
│   └── test_generator.py    # Test case generation
├── recorders/               # Recording components
│   ├── browser_recorder.py  # Browser interaction recorder
│   └── network_recorder.py  # Network traffic recorder
├── models/                  # Data models
│   ├── action_model.py      # Action data structures
│   ├── page_model.py        # Page state models
│   └── session_model.py     # Session data structures
├── config/                  # Configuration
│   ├── config.yaml          # Main configuration
│   └── selectors.yaml       # Common selector patterns
├── examples/                # Example scenarios
│   ├── google_search.json   # Simple search example
│   ├── ecommerce_flow.json  # E-commerce example
│   └── login_multi_page.json # Complex multi-page example
├── output/                  # Generated outputs
│   ├── sessions/            # Recorded sessions
│   ├── code/                # Generated code
│   └── json/                # Generated JSON
└── main.py                  # Main entry point
```

## Usage Modes

### 1. Prompt-Based Automation

Generate and execute automation from natural language:

```python
from core.llm_interpreter import LLMInterpreter
from generators.code_generator import CodeGenerator

interpreter = LLMInterpreter()
actions = interpreter.parse_prompt("open Google and search for Coforge")

generator = CodeGenerator()
code = generator.generate_python(actions)
```

### 2. Action Recording

Record live user interactions:

```python
from recorders.browser_recorder import BrowserRecorder

recorder = BrowserRecorder()
recorder.start("https://example.com")
# Perform actions manually in browser
session = recorder.stop()
session.save("output/sessions/my_session.json")
```

### 3. Session Replay

Replay recorded sessions:

```python
from core.session_manager import SessionManager

manager = SessionManager()
session = manager.load("output/sessions/my_session.json")
manager.replay(session)
```

## Configuration

Edit `config/config.yaml`:

```yaml
llm:
  provider: ollama  # ollama, openai, anthropic
  model: llama3
  temperature: 0.3

browser:
  driver: chrome  # chrome, firefox, safari
  headless: false
  timeout: 30

recording:
  capture_screenshots: true
  capture_network: true
  capture_console: true

output:
  format: both  # code, json, both
  language: python  # python, java
  test_framework: pytest  # pytest, unittest, testng
```

## Advanced Features

### Multi-Page Authentication Flow

```python
prompt = """
1. Open https://portal.example.com
2. Click login button
3. Fill username with user@test.com
4. Fill password with SecurePass123
5. Click sign in
6. Wait for dashboard to load
7. Navigate to Reports section
8. Click on Q4 Report
9. Download PDF
10. Logout
"""
```

### Dynamic Content Handling

The system automatically handles:
- AJAX/Fetch requests
- Dynamic DOM updates
- Lazy loading
- Infinite scroll
- Modal dialogs
- iFrames

### Smart Element Detection

Uses multiple strategies:
1. **Semantic Analysis**: Understands element purpose
2. **Visual Detection**: OCR and visual matching
3. **Context Awareness**: Considers page context
4. **Fallback Selectors**: Multiple selector strategies

## Output Examples

### Generated Python Code

```python
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def test_google_search_coforge():
    driver = webdriver.Chrome()
    wait = WebDriverWait(driver, 10)

    # Open Google
    driver.get("https://www.google.com")

    # Search for Coforge
    search_box = wait.until(EC.presence_of_element_located((By.NAME, "q")))
    search_box.send_keys("Coforge")
    search_box.submit()

    # Click on careers
    careers_link = wait.until(EC.element_to_be_clickable((By.PARTIAL_LINK_TEXT, "careers")))
    careers_link.click()

    driver.quit()
```

### Generated JSON

```json
{
  "session_id": "session_20260123_143022",
  "url": "https://www.google.com",
  "actions": [
    {
      "step": 1,
      "action": "navigate",
      "url": "https://www.google.com",
      "timestamp": "2026-01-23T14:30:22Z"
    },
    {
      "step": 2,
      "action": "fill",
      "element": {
        "selector": "input[name='q']",
        "type": "css",
        "fallback": ["//input[@name='q']", "#search-input"]
      },
      "value": "Coforge",
      "timestamp": "2026-01-23T14:30:25Z"
    },
    {
      "step": 3,
      "action": "click",
      "element": {
        "selector": "input[type='submit']",
        "type": "css",
        "text": "Google Search"
      },
      "timestamp": "2026-01-23T14:30:27Z"
    }
  ]
}
```

## CLI Reference

```bash
# Main commands
python main.py --prompt "your prompt"                    # Run from prompt
python main.py --mode record --url "https://..."         # Record actions
python main.py --mode replay --session "path/to/session" # Replay session
python main.py --mode generate --session "path"          # Generate code

# Options
--llm [ollama|openai]      # LLM provider
--model [model-name]       # Model to use
--output [code|json|both]  # Output format
--language [python|java]   # Code language
--headless                 # Run in headless mode
--screenshot               # Capture screenshots
--verbose                  # Verbose logging
```

## Integration with Existing Project

This module can integrate with the main `sqm_test_generator` project:

```python
# Use with existing pipeline
from pipeline.generate import generate_test_case
from llm_web_automation.core.llm_interpreter import LLMInterpreter

# Generate actions from prompt
interpreter = LLMInterpreter()
actions = interpreter.parse_prompt("search for laptop on Amazon")

# Use with SQM libraries
from java.sqm_web.src.main.java.SmartWebClient import SmartWebClient
# Integration code here
```

## Troubleshooting

### Common Issues

1. **Selector Not Found**: System generates multiple fallback selectors
2. **Timeout**: Adjust `browser.timeout` in config
3. **Dynamic Content**: Enable `wait_for_ajax` in config
4. **Authentication**: Use session recording for complex auth flows

## Contributing

See main project README for contribution guidelines.

## License

Same as parent project.
