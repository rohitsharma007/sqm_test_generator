"""
LLM-powered prompt interpreter for web automation.
Parses natural language prompts into structured web actions.
"""
import re
from typing import List, Dict, Any, Optional
try:
    from langchain_community.llms import Ollama
except ImportError:
    from langchain.llms import Ollama
try:
    from langchain_core.prompts import PromptTemplate
except ImportError:
    from langchain.prompts import PromptTemplate
import json
import logging

from models.action_model import (
    WebAction, ActionType, ElementSelector, SelectorType,
    NavigationFlow, AuthenticationFlow
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LLMInterpreter:
    """Interprets natural language prompts into web automation actions"""

    def __init__(self, llm_provider: str = "ollama", model: str = "llama3"):
        self.llm_provider = llm_provider
        self.model = model
        self.llm = self._init_llm()

    def _init_llm(self):
        """Initialize LLM based on provider"""
        if self.llm_provider == "ollama":
            return Ollama(model=self.model, temperature=0.3)
        else:
            raise ValueError(f"Unsupported LLM provider: {self.llm_provider}")

    def parse_prompt(self, prompt: str, starting_url: Optional[str] = None) -> List[WebAction]:
        """
        Parse natural language prompt into structured actions.

        Args:
            prompt: Natural language description of actions
            starting_url: Optional starting URL

        Returns:
            List of WebAction objects
        """
        logger.info(f"Parsing prompt: {prompt}")

        # Create LLM chain for action extraction
        action_template = """You are a web automation expert. Parse the following natural language prompt into a structured list of web automation actions.

Prompt: {prompt}

For each action, identify:
1. The action type (navigate, click, fill, select, submit, wait, etc.)
2. The target element (describe it clearly)
3. Any values to input
4. The sequence order

Return a JSON array of actions in this format:
[
  {{
    "step": 1,
    "action": "navigate",
    "description": "Open Google homepage",
    "url": "https://www.google.com"
  }},
  {{
    "step": 2,
    "action": "fill",
    "description": "Enter search term in search box",
    "element_description": "search input box with name 'q'",
    "value": "Coforge"
  }},
  {{
    "step": 3,
    "action": "click",
    "description": "Click search button or press enter",
    "element_description": "search button or submit"
  }}
]

Important:
- Be specific about element descriptions
- Include wait actions if needed
- Preserve the logical sequence
- For forms, include all field fills before submit

Return ONLY the JSON array, no additional text.
"""

        prompt_obj = PromptTemplate(template=action_template, input_variables=["prompt"])

        try:
            result = self.llm.invoke(prompt_obj.format(prompt=prompt))
            logger.debug(f"LLM response: {result}")

            # Extract JSON from response
            actions_data = self._extract_json(result)

            # Convert to WebAction objects with element selectors
            actions = []
            for action_data in actions_data:
                action = self._create_web_action(action_data, starting_url)
                actions.append(action)

            logger.info(f"Parsed {len(actions)} actions from prompt")
            return actions

        except Exception as e:
            logger.error(f"Error parsing prompt: {e}")
            # Fallback to rule-based parsing
            return self._fallback_parse(prompt, starting_url)

    def _extract_json(self, text: str) -> List[Dict]:
        """Extract JSON array from LLM response"""
        # Try to find JSON array in response
        json_match = re.search(r'\[.*\]', text, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
            return json.loads(json_str)
        raise ValueError("No JSON array found in LLM response")

    def _create_web_action(self, action_data: Dict, starting_url: Optional[str]) -> WebAction:
        """Create WebAction from parsed data"""
        action_type = ActionType(action_data["action"].lower())

        # Generate element selector if element description provided
        element = None
        if "element_description" in action_data:
            element = self._generate_selector(
                action_data["element_description"],
                action_data.get("value")
            )

        # Build action
        action = WebAction(
            step=action_data["step"],
            action=action_type,
            description=action_data["description"],
            element=element,
            value=action_data.get("value"),
            url=action_data.get("url") or (starting_url if action_type == ActionType.NAVIGATE else None),
            screenshot=action_data.get("screenshot", False),
            metadata=action_data.get("metadata", {})
        )

        return action

    def _generate_selector(self, element_description: str, value: Optional[str] = None) -> ElementSelector:
        """
        Generate element selector from description using LLM.

        Args:
            element_description: Natural language description of element
            value: Optional value to help identify element

        Returns:
            ElementSelector with primary and fallback selectors
        """
        selector_template = """Generate CSS and XPath selectors for the following element description.

Element: {element_description}
{value_context}

Generate multiple selectors in order of reliability:
1. ID-based (if likely)
2. Name-based (for form fields)
3. CSS class-based
4. XPath with text content
5. Generic CSS with attributes

Return JSON:
{{
  "primary": "css selector",
  "type": "css",
  "fallbacks": ["xpath", "other css"],
  "text_content": "expected text if any",
  "attributes": {{"attr": "value"}}
}}

Return ONLY the JSON, no additional text.
"""

        value_context = f"Value to input: {value}" if value else "No value (likely a button/link)"

        prompt_obj = PromptTemplate(
            template=selector_template,
            input_variables=["element_description", "value_context"]
        )

        try:
            result = self.llm.invoke(
                prompt_obj.format(
                    element_description=element_description,
                    value_context=value_context
                )
            )

            selector_data = self._extract_json_object(result)
            return ElementSelector(**selector_data)

        except Exception as e:
            logger.warning(f"Error generating selector, using fallback: {e}")
            return self._fallback_selector(element_description, value)

    def _extract_json_object(self, text: str) -> Dict:
        """Extract JSON object from LLM response"""
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            return json.loads(json_match.group(0))
        raise ValueError("No JSON object found in response")

    def _fallback_selector(self, element_description: str, value: Optional[str]) -> ElementSelector:
        """Fallback selector generation using heuristics"""
        desc_lower = element_description.lower()

        # Common patterns
        if "search" in desc_lower:
            return ElementSelector(
                primary="input[type='search'], input[name*='search'], input[placeholder*='search']",
                type=SelectorType.CSS,
                fallbacks=[
                    "//input[contains(@name, 'search') or contains(@placeholder, 'Search')]",
                    "input[name='q']"
                ]
            )
        elif "email" in desc_lower:
            return ElementSelector(
                primary="input[type='email'], input[name*='email']",
                type=SelectorType.CSS,
                fallbacks=["//input[@type='email' or contains(@name, 'email')]"]
            )
        elif "password" in desc_lower:
            return ElementSelector(
                primary="input[type='password']",
                type=SelectorType.CSS,
                fallbacks=["//input[@type='password']"]
            )
        elif "button" in desc_lower or "submit" in desc_lower:
            return ElementSelector(
                primary="button[type='submit'], input[type='submit']",
                type=SelectorType.CSS,
                fallbacks=["//button[@type='submit'] | //input[@type='submit']"]
            )
        else:
            # Generic fallback
            return ElementSelector(
                primary="*",
                type=SelectorType.CSS,
                fallbacks=["//body/*"]
            )

    def _fallback_parse(self, prompt: str, starting_url: Optional[str]) -> List[WebAction]:
        """Fallback rule-based parsing when LLM fails"""
        logger.warning("Using fallback rule-based parsing")

        actions = []
        step = 1

        # Simple pattern matching
        sentences = re.split(r'[,;]|\sand\s|\sthen\s', prompt.lower())

        for sentence in sentences:
            sentence = sentence.strip()

            if not sentence:
                continue

            # Detect action type
            if "open" in sentence or "navigate" in sentence or "go to" in sentence:
                url_match = re.search(r'https?://[^\s]+', sentence)
                url = url_match.group(0) if url_match else starting_url
                actions.append(WebAction(
                    step=step,
                    action=ActionType.NAVIGATE,
                    description=f"Navigate to {url}",
                    url=url
                ))

            elif "search for" in sentence or "search" in sentence:
                search_term = re.search(r'search (?:for )?["\']?([^"\']+)["\']?', sentence)
                value = search_term.group(1) if search_term else "search term"
                actions.append(WebAction(
                    step=step,
                    action=ActionType.FILL,
                    description=f"Enter '{value}' in search box",
                    element=ElementSelector(
                        primary="input[type='search'], input[name*='search']",
                        type=SelectorType.CSS
                    ),
                    value=value
                ))

            elif "click" in sentence:
                target = sentence.replace("click", "").strip()
                actions.append(WebAction(
                    step=step,
                    action=ActionType.CLICK,
                    description=f"Click {target}",
                    element=ElementSelector(
                        primary="a, button",
                        type=SelectorType.CSS,
                        text_content=target
                    )
                ))

            elif "fill" in sentence or "enter" in sentence:
                # Extract field and value
                fill_match = re.search(r'(fill|enter) ([^\s]+) (?:with |as )?([^\s]+)', sentence)
                if fill_match:
                    field = fill_match.group(2)
                    value = fill_match.group(3)
                    actions.append(WebAction(
                        step=step,
                        action=ActionType.FILL,
                        description=f"Fill {field} with {value}",
                        element=ElementSelector(
                            primary=f"input[name*='{field}'], input[id*='{field}']",
                            type=SelectorType.CSS
                        ),
                        value=value
                    ))

            step += 1

        return actions if actions else [
            WebAction(
                step=1,
                action=ActionType.NAVIGATE,
                description="Navigate to starting URL",
                url=starting_url or "https://www.google.com"
            )
        ]

    def detect_authentication_flow(self, prompt: str) -> Optional[AuthenticationFlow]:
        """Detect if prompt requires authentication"""
        auth_keywords = ["login", "sign in", "authenticate", "username", "password"]

        if any(keyword in prompt.lower() for keyword in auth_keywords):
            # Extract login details if present
            return AuthenticationFlow(
                type="form",
                login_url="",  # Will be determined from navigation
                credentials={}  # Should be provided separately
            )

        return None
