"""
ElementDiscovery - Maps parsed instructions to actual page elements
Uses AI and heuristics to find the best matching elements on the page
"""

import json
from typing import List, Dict, Any, Optional
from langchain.prompts import PromptTemplate
from langchain_community.llms import Ollama


class ElementDiscovery:
    """Discovers and matches page elements to automation instructions"""

    def __init__(self, llm_type: str = 'ollama', model_name: str = 'llama3'):
        """
        Initialize ElementDiscovery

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
                print(f"Warning: Could not connect to Ollama. Using heuristics only.")
                return None
        return None

    def map_step_to_element(self, step: Dict[str, Any], page_analysis: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Map an instruction step to a specific page element

        Args:
            step: Parsed instruction step
            page_analysis: Page analysis from PageAnalyzer

        Returns:
            Dict with element selector and action details, or None if not found
        """
        action = step.get('action', '').lower()
        target = step.get('target', '').lower()
        value = step.get('value', '')

        # Different strategies based on action type
        if action == 'navigate':
            return self._map_navigate(value)

        elif action in ['search', 'type']:
            return self._map_input(target, value, page_analysis)

        elif action == 'click':
            return self._map_click(target, page_analysis)

        elif action == 'select':
            return self._map_select(target, value, page_analysis)

        elif action == 'extract':
            return self._map_extract(target, page_analysis)

        elif action == 'wait':
            return {'action': 'wait', 'selector': None, 'value': value or '2', 'method': 'sleep'}

        return None

    def _map_navigate(self, url: str) -> Dict[str, Any]:
        """Map navigate action"""
        # Ensure URL has protocol
        if not url.startswith('http'):
            url = f'https://{url}'

        return {
            'action': 'navigate',
            'selector': None,
            'value': url,
            'method': 'open'
        }

    def _map_input(self, target: str, value: str, page_analysis: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Map input/search action to input element"""
        inputs = page_analysis.get('inputs', [])

        # Try to find best matching input
        candidates = []

        for inp in inputs:
            score = self._calculate_match_score(target, inp)
            if score > 0:
                candidates.append((score, inp))

        if candidates:
            # Sort by score and pick best match
            candidates.sort(reverse=True, key=lambda x: x[0])
            best_input = candidates[0][1]

            selector = self._build_selector(best_input)

            return {
                'action': 'type',
                'selector': selector,
                'value': value,
                'method': 'type',
                'element_info': best_input
            }

        return None

    def _map_click(self, target: str, page_analysis: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Map click action to button, link, or clickable element"""
        buttons = page_analysis.get('buttons', [])
        links = page_analysis.get('links', [])
        clickable = page_analysis.get('clickable_elements', [])

        candidates = []

        # Check buttons
        for btn in buttons:
            score = self._calculate_match_score(target, btn)
            if score > 0:
                candidates.append((score, 'button', btn))

        # Check links
        for link in links:
            score = self._calculate_match_score(target, link)
            if score > 0:
                candidates.append((score, 'link', link))

        # Check other clickable elements
        for elem in clickable:
            score = self._calculate_match_score(target, elem)
            if score > 0:
                candidates.append((score, 'clickable', elem))

        if candidates:
            # Sort and pick best match
            candidates.sort(reverse=True, key=lambda x: x[0])
            score, elem_type, element = candidates[0]

            selector = self._build_selector(element)

            return {
                'action': 'click',
                'selector': selector,
                'value': '',
                'method': 'click',
                'element_type': elem_type,
                'element_info': element
            }

        return None

    def _map_select(self, target: str, value: str, page_analysis: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Map select action to dropdown element"""
        selects = page_analysis.get('selects', [])

        candidates = []
        for sel in selects:
            score = self._calculate_match_score(target, sel)
            if score > 0:
                candidates.append((score, sel))

        if candidates:
            candidates.sort(reverse=True, key=lambda x: x[0])
            best_select = candidates[0][1]

            selector = self._build_selector(best_select)

            return {
                'action': 'select',
                'selector': selector,
                'value': value,
                'method': 'select',
                'element_info': best_select
            }

        return None

    def _map_extract(self, target: str, page_analysis: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Map extract action for data scraping"""
        # Use heuristics to find elements to extract
        selector = None

        if 'price' in target:
            selector = '.price, [class*="price"], [data-price]'
        elif 'title' in target or 'name' in target:
            selector = 'h1, h2, .title, .product-name'
        elif 'description' in target:
            selector = '.description, [class*="description"]'
        elif 'image' in target:
            selector = 'img'

        return {
            'action': 'extract',
            'selector': selector,
            'value': target,
            'method': 'extractText'
        }

    def _calculate_match_score(self, target: str, element: Dict[str, Any]) -> float:
        """Calculate how well an element matches the target description"""
        target_lower = target.lower()
        score = 0.0

        # Build searchable text from element attributes
        searchable_parts = [
            element.get('text', ''),
            element.get('placeholder', ''),
            element.get('aria_label', ''),
            element.get('id', ''),
            element.get('name', ''),
            element.get('type', ''),
            element.get('class', ''),
        ]

        searchable_text = ' '.join(str(part) for part in searchable_parts if part).lower()

        # Exact match in text
        if target_lower in searchable_text:
            score += 10.0

        # Keyword matching
        target_keywords = set(target_lower.split())
        text_keywords = set(searchable_text.split())
        common_keywords = target_keywords & text_keywords

        if common_keywords:
            score += len(common_keywords) * 2.0

        # Special scoring for common patterns
        if 'search' in target_lower and any(keyword in searchable_text for keyword in ['search', 'query', 'find']):
            score += 5.0

        if 'cart' in target_lower and 'cart' in searchable_text:
            score += 8.0

        if 'checkout' in target_lower and 'checkout' in searchable_text:
            score += 8.0

        if 'login' in target_lower and any(keyword in searchable_text for keyword in ['login', 'sign in', 'signin']):
            score += 8.0

        if 'submit' in target_lower and element.get('type') == 'submit':
            score += 7.0

        if 'button' in target_lower and element.get('type') in ['button', 'submit']:
            score += 3.0

        # First, second, third matching
        if 'first' in target_lower and element.get('index', 99) == 0:
            score += 10.0
        elif 'second' in target_lower and element.get('index', 99) == 1:
            score += 10.0
        elif 'third' in target_lower and element.get('index', 99) == 2:
            score += 10.0

        return score

    def _build_selector(self, element: Dict[str, Any]) -> str:
        """Build best CSS selector for an element"""
        # Priority: ID > Name > Class > Type

        elem_id = element.get('id', '')
        if elem_id:
            return f"#{elem_id}"

        elem_name = element.get('name', '')
        if elem_name:
            return f"[name='{elem_name}']"

        elem_class = element.get('class', '')
        if elem_class:
            # Use first class
            first_class = elem_class.split()[0] if elem_class else ''
            if first_class:
                return f".{first_class}"

        elem_type = element.get('type', '')
        if elem_type:
            return f"[type='{elem_type}']"

        # Fallback to tag name or generic selector
        tag = element.get('tag', 'div')
        return tag

    def generate_automation_plan(self, steps: List[Dict[str, Any]], page_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate complete automation plan with element mappings

        Args:
            steps: Parsed instruction steps
            page_analysis: Page analysis data

        Returns:
            List of executable automation steps with selectors
        """
        automation_plan = []

        for step in steps:
            mapped = self.map_step_to_element(step, page_analysis)
            if mapped:
                automation_plan.append(mapped)
            else:
                # Include unmapped steps with warning
                automation_plan.append({
                    'action': step.get('action'),
                    'selector': None,
                    'value': step.get('value', ''),
                    'warning': f"Could not find element for: {step.get('target')}"
                })

        return automation_plan

    def format_plan_for_display(self, plan: List[Dict[str, Any]]) -> str:
        """Format automation plan for human-readable display"""
        output = ["Automation Plan:", "=" * 70]

        for i, step in enumerate(plan, 1):
            action = step.get('action', 'unknown').upper()
            selector = step.get('selector', 'N/A')
            value = step.get('value', '')
            method = step.get('method', 'unknown')
            warning = step.get('warning', '')

            if warning:
                output.append(f"{i}. ⚠️  {action}: {warning}")
            else:
                if value:
                    output.append(f"{i}. ✓ {action}: {method}('{selector}', '{value}')")
                else:
                    output.append(f"{i}. ✓ {action}: {method}('{selector}')")

        return '\n'.join(output)


if __name__ == '__main__':
    # Test element discovery
    import sys
    sys.path.append('..')

    from page_analyzer import PageAnalyzer
    from instruction_parser import InstructionParser

    # Example usage
    url = "https://www.amazon.com"
    instructions = "search for football shoe, click first result, add to cart"

    print(f"URL: {url}")
    print(f"Instructions: {instructions}\n")
    print("=" * 70)

    # 1. Analyze page
    print("\n1. Analyzing page...")
    analyzer = PageAnalyzer(headless=True)
    analysis = analyzer.analyze_page(url)
    print(analyzer.get_page_summary(analysis))

    # 2. Parse instructions
    print("\n2. Parsing instructions...")
    parser = InstructionParser()
    steps = parser.parse_instructions(instructions)
    print(parser.format_steps_for_display(steps))

    # 3. Map to elements
    print("\n3. Mapping to page elements...")
    discovery = ElementDiscovery()
    plan = discovery.generate_automation_plan(steps, analysis)
    print(discovery.format_plan_for_display(plan))

    # Cleanup
    analyzer.quit()

    # Save plan
    with open('automation_plan.json', 'w') as f:
        json.dump(plan, f, indent=2)
        print("\n\nAutomation plan saved to automation_plan.json")
