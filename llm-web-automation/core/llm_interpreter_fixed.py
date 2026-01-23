"""
Simplified LLM interpreter with fallback to rule-based parsing.
Works without LLM dependencies for basic automation.
"""
import re
from typing import List, Dict, Any, Optional
import json
import logging

from models.action_model import (
    WebAction, ActionType, ElementSelector, SelectorType,
    NavigationFlow, AuthenticationFlow
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try to import LLM components, but don't fail if they're not available
LLM_AVAILABLE = False
try:
    from langchain_community.llms import Ollama
    from langchain_core.prompts import PromptTemplate
    LLM_AVAILABLE = True
    logger.info("LLM components available - using AI-powered parsing")
except ImportError:
    logger.warning("LLM components not available - using rule-based parsing only")


class LLMInterpreter:
    """Interprets natural language prompts into web automation actions"""

    def __init__(self, llm_provider: str = "ollama", model: str = "llama3", use_llm: bool = True):
        self.llm_provider = llm_provider
        self.model = model
        self.use_llm = use_llm and LLM_AVAILABLE
        self.llm = None

        if self.use_llm:
            try:
                self.llm = self._init_llm()
                logger.info(f"LLM initialized: {llm_provider}/{model}")
            except Exception as e:
                logger.warning(f"Failed to initialize LLM: {e}. Falling back to rule-based parsing.")
                self.use_llm = False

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

        if self.use_llm and self.llm:
            try:
                return self._parse_with_llm(prompt, starting_url)
            except Exception as e:
                logger.warning(f"LLM parsing failed: {e}. Falling back to rule-based parsing.")

        return self._fallback_parse(prompt, starting_url)

    def _parse_with_llm(self, prompt: str, starting_url: Optional[str]) -> List[WebAction]:
        """Parse using LLM"""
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

        result = self.llm.invoke(prompt_obj.format(prompt=prompt))
        logger.debug(f"LLM response: {result}")

        # Extract JSON from response
        actions_data = self._extract_json(result)

        # Convert to WebAction objects with element selectors
        actions = []
        for action_data in actions_data:
            action = self._create_web_action(action_data, starting_url)
            actions.append(action)

        logger.info(f"Parsed {len(actions)} actions from prompt using LLM")
        return actions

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
            if self.use_llm and self.llm:
                try:
                    element = self._generate_selector_with_llm(
                        action_data["element_description"],
                        action_data.get("value")
                    )
                except Exception as e:
                    logger.warning(f"LLM selector generation failed: {e}. Using fallback.")
                    element = self._fallback_selector(
                        action_data["element_description"],
                        action_data.get("value")
                    )
            else:
                element = self._fallback_selector(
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

    def _generate_selector_with_llm(self, element_description: str, value: Optional[str] = None) -> ElementSelector:
        """Generate element selector from description using LLM"""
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

        result = self.llm.invoke(
            prompt_obj.format(
                element_description=element_description,
                value_context=value_context
            )
        )

        selector_data = self._extract_json_object(result)
        return ElementSelector(**selector_data)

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
        if "search" in desc_lower or "query" in desc_lower:
            return ElementSelector(
                primary="input[type='search'], input[name*='search'], input[name*='q'], input[placeholder*='search']",
                type=SelectorType.CSS,
                fallbacks=[
                    "//input[contains(@name, 'search') or contains(@placeholder, 'Search') or @name='q']",
                    "input[name='q']",
                    "textarea[name='q']"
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
        elif "username" in desc_lower or "user" in desc_lower:
            return ElementSelector(
                primary="input[name*='user'], input[name*='login']",
                type=SelectorType.CSS,
                fallbacks=["//input[contains(@name, 'user') or contains(@name, 'login')]"]
            )
        elif "button" in desc_lower or "submit" in desc_lower:
            return ElementSelector(
                primary="button[type='submit'], input[type='submit']",
                type=SelectorType.CSS,
                fallbacks=[
                    "//button[@type='submit'] | //input[@type='submit']",
                    "button",
                    "input[type='button']"
                ]
            )
        elif "link" in desc_lower or "click" in desc_lower:
            # Try to extract link text
            text_match = re.search(r'["\']([^"\']+)["\']', element_description)
            link_text = text_match.group(1) if text_match else ""
            return ElementSelector(
                primary="a",
                type=SelectorType.CSS,
                fallbacks=[f"//a[contains(text(), '{link_text}')]"] if link_text else ["//a"],
                text_content=link_text
            )
        else:
            # Generic fallback
            return ElementSelector(
                primary="*",
                type=SelectorType.CSS,
                fallbacks=["//body/*"]
            )

    def _fallback_parse(self, prompt: str, starting_url: Optional[str]) -> List[WebAction]:
        """Fallback rule-based parsing when LLM fails or is unavailable"""
        logger.info("Using rule-based parsing")

        actions = []
        step = 1

        # Extract URL if present
        url_match = re.search(r'https?://[^\s]+', prompt)
        base_url = url_match.group(0) if url_match else starting_url

        # Simple pattern matching
        sentences = re.split(r'\s+and\s+|\s+then\s+|,\s+', prompt, flags=re.IGNORECASE)

        for sentence in sentences:
            sentence = sentence.strip()

            if not sentence:
                continue

            # Detect action type
            if re.search(r'\b(open|navigate|go to)\b', sentence, re.IGNORECASE):
                # Extract URL or use default
                url = base_url or "https://www.google.com"
                if "google" in sentence.lower():
                    url = "https://www.google.com"

                actions.append(WebAction(
                    step=step,
                    action=ActionType.NAVIGATE,
                    description=f"Navigate to {url}",
                    url=url
                ))
                step += 1

            elif re.search(r'\bsearch\s+for\b', sentence, re.IGNORECASE):
                # Extract search term
                search_match = re.search(r'search\s+for\s+["\']?([^"\']+?)["\']?(?:\s+and|\s+then|$)', sentence, re.IGNORECASE)
                value = search_match.group(1).strip() if search_match else "search term"

                actions.append(WebAction(
                    step=step,
                    action=ActionType.FILL,
                    description=f"Enter '{value}' in search box",
                    element=self._fallback_selector("search input box", value),
                    value=value
                ))
                step += 1

                # Add submit action
                actions.append(WebAction(
                    step=step,
                    action=ActionType.SUBMIT,
                    description="Submit search",
                    element=self._fallback_selector("search input box", None)
                ))
                step += 1

            elif re.search(r'\bclick\s+(?:on\s+)?(.+)', sentence, re.IGNORECASE):
                click_match = re.search(r'click\s+(?:on\s+)?(.+?)(?:\s+and|\s+then|$)', sentence, re.IGNORECASE)
                target = click_match.group(1).strip() if click_match else "element"

                actions.append(WebAction(
                    step=step,
                    action=ActionType.CLICK,
                    description=f"Click on {target}",
                    element=ElementSelector(
                        primary=f"a:contains('{target}'), button:contains('{target}')",
                        type=SelectorType.CSS,
                        fallbacks=[
                            f"//a[contains(text(), '{target}')]",
                            f"//button[contains(text(), '{target}')]",
                            f"//*[contains(text(), '{target}')]"
                        ],
                        text_content=target
                    )
                ))
                step += 1

            elif re.search(r'\b(fill|enter|type)\b', sentence, re.IGNORECASE):
                # Extract field and value
                fill_match = re.search(r'(fill|enter|type)\s+(.+?)\s+(?:with|as)\s+(.+?)(?:\s+and|\s+then|$)', sentence, re.IGNORECASE)
                if fill_match:
                    field = fill_match.group(2).strip()
                    value = fill_match.group(3).strip()

                    actions.append(WebAction(
                        step=step,
                        action=ActionType.FILL,
                        description=f"Fill {field} with {value}",
                        element=self._fallback_selector(field, value),
                        value=value
                    ))
                    step += 1

        # If no actions were parsed, create a default navigation
        if not actions:
            actions.append(WebAction(
                step=1,
                action=ActionType.NAVIGATE,
                description="Navigate to starting URL",
                url=base_url or "https://www.google.com"
            ))

        logger.info(f"Parsed {len(actions)} actions using rule-based parsing")
        return actions

    def detect_authentication_flow(self, prompt: str) -> Optional[AuthenticationFlow]:
        """Detect if prompt requires authentication"""
        auth_keywords = ["login", "sign in", "authenticate", "username", "password"]

        if any(keyword in prompt.lower() for keyword in auth_keywords):
            return AuthenticationFlow(
                type="form",
                login_url="",  # Will be determined from navigation
                credentials={}  # Should be provided separately
            )

        return None
