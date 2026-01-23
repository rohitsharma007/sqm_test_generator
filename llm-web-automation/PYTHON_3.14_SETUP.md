# Python 3.14 Setup Guide

## Quick Fix for Your Mac

Run these commands in your terminal:

```bash
cd /Users/rohitsharma/Downloads/workspace/SQM/sqm_test_generator

# Pull the latest fixes
git pull origin claude/web-scraping-llm-automation-rq9L3

# Navigate to the automation folder
cd llm-web-automation

# Create a clean virtual environment (RECOMMENDED)
python3 -m venv .venv

# Activate it
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Now run the tool
python main.py --prompt "open Google and search for Coforge and click on careers"
```

## What Was Fixed

### 1. **Python 3.14 Compatibility**
- Updated langchain to version 0.3.0+ (better Python 3.14 support)
- Updated pydantic to 2.9.0+ (fixes Pydantic v1 warnings)
- Added graceful import fallbacks

### 2. **Works Without LLM (New!)**
- Created `llm_interpreter_fixed.py` with smart fallbacks
- If LLM dependencies fail, it uses rule-based parsing
- You can now use the tool without Ollama installed

### 3. **Better Error Handling**
- Graceful degradation when imports fail
- Clear error messages
- Automatic fallback to simpler parsing

## Installation Options

### Option 1: With LLM Support (Full Features)

```bash
# Install all dependencies
pip install -r requirements.txt

# Make sure Ollama is installed and running
ollama pull llama3

# Run with LLM
python main.py --prompt "your prompt"
```

### Option 2: Without LLM (Basic Features)

```bash
# Install only core dependencies
pip install selenium beautifulsoup4 pydantic pyyaml requests jinja2 python-dotenv

# Run without LLM (uses rule-based parsing)
python main.py --prompt "open Google and search for Coforge and click on careers"
```

## Testing the Installation

```bash
# Simple test
python main.py --prompt "open Google and search for Python"

# This should generate:
# - output/code/prompt_automation_automation.py
# - output/json/prompt_automation_automation_actions.json
```

## Expected Output

When you run successfully, you should see:

```
============================================================
Running automation from prompt
Prompt: open Google and search for Coforge and click on careers
============================================================
INFO:__main__:Parsing prompt with LLM...
INFO:core.llm_interpreter_fixed:Using rule-based parsing
INFO:core.llm_interpreter_fixed:Parsed 4 actions using rule-based parsing
INFO:__main__:Generated 4 actions:
  1. Navigate to https://www.google.com
  2. Enter 'Coforge' in search box
  3. Submit search
  4. Click on careers
INFO:__main__:Generating python code...
INFO:generators.code_generator:Python code generated: XXXX characters
INFO:__main__:Generating JSON...
INFO:__main__:JSON generated: 4 actions
INFO:__main__:Automation script generation completed!
```

## Troubleshooting

### Still Getting Import Errors?

```bash
# Uninstall all langchain packages
pip uninstall -y langchain langchain-community langchain-core

# Reinstall with specific versions
pip install langchain>=0.3.0 langchain-community>=0.3.0 langchain-core>=0.3.0
```

### Pydantic V1 Warning?

```bash
# Update pydantic
pip install --upgrade pydantic>=2.9.0
```

### Module Not Found?

```bash
# Make sure you're in the right directory
cd /Users/rohitsharma/Downloads/workspace/SQM/sqm_test_generator/llm-web-automation

# And that you've pulled the latest code
git pull origin claude/web-scraping-llm-automation-rq9L3
```

## Verification

Check that the files exist:

```bash
ls -la core/
# Should show:
# - __init__.py
# - llm_interpreter.py
# - llm_interpreter_fixed.py

ls -la models/
# Should show:
# - __init__.py
# - action_model.py
```

## Alternative: Use Python 3.11 or 3.12

If Python 3.14 continues to have issues:

```bash
# Install Python 3.12 via Homebrew
brew install python@3.12

# Create venv with 3.12
python3.12 -m venv .venv

# Activate and install
source .venv/bin/activate
pip install -r requirements.txt
```

## Success Indicators

✅ No import errors
✅ Code generates in `output/code/`
✅ JSON generates in `output/json/`
✅ Rule-based parsing works (even without Ollama)

## Need Help?

Check the generated files to see if they exist:

```bash
ls -la output/code/
ls -la output/json/
```

If files are generated, the tool is working!
