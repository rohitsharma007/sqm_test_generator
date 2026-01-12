"""
InstructionParser - Parses natural language instructions into actionable steps
Uses LLM to understand user intent and generate automation steps
"""

import json
import re
from typing import List, Dict, Any
from langchain.prompts import PromptTemplate
from langchain_community.llms import Ollama, HuggingFacePipeline


class InstructionParser:
    """Parses natural language automation instructions into structured steps"""

    def __init__(self, llm_type: str = 'ollama', model_name: str = 'llama3'):
        """
        Initialize InstructionParser

        Args:
            llm_type: Type of LLM ('ollama' or 'hf')
            model_name: Model name
        """
        self.llm_type = llm_type
        self.model_name = model_name
        self.llm = self._init_llm()

    def _init_llm(self):
        """Initialize LLM"""
        if self.llm_type == 'ollama':
            try:
                return Ollama(model=self.model_name, temperature=0.1)
            except:
                print(f"Warning: Could not connect to Ollama. Using fallback.")
                return None
        return None

    def parse_instructions(self, instructions: str, page_summary: str = None) -> List[Dict[str, Any]]:
        """
        Parse natural language instructions into structured steps

        Args:
            instructions: Natural language instructions
            page_summary: Optional page summary for context

        Returns:
            List of structured action steps
        """
        if self.llm:
            return self._parse_with_llm(instructions, page_summary)
        else:
            return self._parse_with_heuristics(instructions)

    def _parse_with_llm(self, instructions: str, page_summary: str = None) -> List[Dict[str, Any]]:
        """Parse instructions using LLM"""
        prompt_template = """You are an expert at parsing web automation instructions.

Given user instructions, extract the individual action steps and identify:
- The action type (navigate, search, click, type, select, submit, wait, extract)
- The target element (what to interact with)
- The value/input (if applicable)

Instructions: {instructions}

{context}

Output ONLY a JSON array of steps in this exact format:
[
  {{"action": "navigate", "target": "url", "value": "https://example.com"}},
  {{"action": "type", "target": "search box", "value": "football shoe"}},
  {{"action": "click", "target": "search button", "value": ""}},
  {{"action": "click", "target": "first search result", "value": ""}},
  {{"action": "click", "target": "add to cart button", "value": ""}}
]

Output (JSON array only, no explanations):"""

        context = f"\nPage Context: {page_summary}" if page_summary else ""

        prompt = PromptTemplate(
            template=prompt_template,
            input_variables=["instructions", "context"]
        )

        try:
            result = self.llm.invoke(prompt.format(instructions=instructions, context=context))
            steps = self._extract_json(result)
            if steps:
                return steps
        except Exception as e:
            print(f"LLM parsing failed: {e}")

        # Fallback to heuristics
        return self._parse_with_heuristics(instructions)

    def _parse_with_heuristics(self, instructions: str) -> List[Dict[str, Any]]:
        """Parse instructions using rule-based heuristics"""
        steps = []

        # Split by common delimiters
        lines = re.split(r'[,.\n]|and then|then|next', instructions.lower())
        lines = [line.strip() for line in lines if line.strip()]

        for line in lines:
            step = self._identify_action(line)
            if step:
                steps.append(step)

        return steps

    def _identify_action(self, text: str) -> Dict[str, Any]:
        """Identify action type from text using heuristics"""
        text = text.lower().strip()

        # Navigate/Go to
        if any(keyword in text for keyword in ['go to', 'navigate', 'open', 'visit', 'goto']):
            # Extract URL if present
            url_match = re.search(r'(https?://\S+|\w+\.\w+)', text)
            url = url_match.group(0) if url_match else text.split()[-1]
            return {'action': 'navigate', 'target': 'url', 'value': url}

        # Search
        if any(keyword in text for keyword in ['search for', 'search', 'find', 'look for']):
            # Extract search term
            for keyword in ['search for', 'search', 'find', 'look for']:
                if keyword in text:
                    search_term = text.split(keyword)[-1].strip()
                    return {'action': 'search', 'target': 'search box', 'value': search_term}

        # Type/Enter/Fill
        if any(keyword in text for keyword in ['type', 'enter', 'fill', 'input']):
            parts = text.split()
            if len(parts) > 1:
                value = ' '.join(parts[1:])
                return {'action': 'type', 'target': 'input field', 'value': value}

        # Click
        if any(keyword in text for keyword in ['click', 'press', 'tap', 'select']):
            # Identify what to click
            target = self._extract_target(text)
            return {'action': 'click', 'target': target, 'value': ''}

        # Add to cart
        if 'add to cart' in text or 'add cart' in text:
            return {'action': 'click', 'target': 'add to cart button', 'value': ''}

        # Checkout
        if 'checkout' in text or 'check out' in text:
            return {'action': 'click', 'target': 'checkout button', 'value': ''}

        # Login
        if 'login' in text or 'log in' in text or 'sign in' in text:
            return {'action': 'click', 'target': 'login button', 'value': ''}

        # Submit
        if 'submit' in text:
            return {'action': 'click', 'target': 'submit button', 'value': ''}

        # Wait
        if 'wait' in text:
            return {'action': 'wait', 'target': 'page load', 'value': '2'}

        # Extract/Get/Scrape
        if any(keyword in text for keyword in ['extract', 'get', 'scrape', 'collect']):
            target = self._extract_target(text)
            return {'action': 'extract', 'target': target, 'value': ''}

        return None

    def _extract_target(self, text: str) -> str:
        """Extract the target element from instruction text"""
        # Common patterns
        patterns = [
            r'(?:click|press|tap)\s+(?:on\s+)?(?:the\s+)?(.+)',
            r'(?:first|second|third)\s+(.+)',
            r'(?:button|link|item|result|product)\s+(.+)',
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()

        # Fallback: return everything after action word
        action_words = ['click', 'press', 'tap', 'select', 'on', 'the']
        words = text.split()
        for i, word in enumerate(words):
            if word in action_words and i < len(words) - 1:
                return ' '.join(words[i+1:])

        return text

    def _extract_json(self, text: str) -> List[Dict[str, Any]]:
        """Extract JSON array from LLM response"""
        try:
            # Find JSON array in text
            match = re.search(r'\[.*\]', text, re.DOTALL)
            if match:
                json_str = match.group(0)
                return json.loads(json_str)
        except:
            pass
        return None

    def format_steps_for_display(self, steps: List[Dict[str, Any]]) -> str:
        """Format steps in human-readable format"""
        output = ["Parsed Action Steps:", "=" * 50]

        for i, step in enumerate(steps, 1):
            action = step.get('action', 'unknown')
            target = step.get('target', '')
            value = step.get('value', '')

            if value:
                output.append(f"{i}. {action.upper()}: {target} → '{value}'")
            else:
                output.append(f"{i}. {action.upper()}: {target}")

        return '\n'.join(output)


if __name__ == '__main__':
    # Test the parser
    parser = InstructionParser(llm_type='ollama', model_name='llama3')

    # Test instructions
    test_instructions = [
        "go to amazon.com, search for football shoe, click first item, add to cart, checkout",
        "navigate to ebay.com and type 'laptop' in search box then click search button",
        "open walmart.com, search for iphone 15, select second result, add to cart",
    ]

    for instructions in test_instructions:
        print(f"\nInput: {instructions}")
        print()

        steps = parser.parse_instructions(instructions)
        print(parser.format_steps_for_display(steps))
        print("\nJSON:")
        print(json.dumps(steps, indent=2))
        print("\n" + "=" * 70)
