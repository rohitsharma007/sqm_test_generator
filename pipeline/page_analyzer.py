"""
PageAnalyzer - Scrapes and analyzes web page structure
Discovers interactive elements (inputs, buttons, links) and their attributes
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import json
from typing import Dict, List, Any


class PageAnalyzer:
    """Analyzes web pages to discover interactive elements and page structure"""

    def __init__(self, headless: bool = True):
        """
        Initialize PageAnalyzer

        Args:
            headless: Run browser in headless mode (default True)
        """
        self.headless = headless
        self.driver = None

    def _init_driver(self):
        """Initialize Selenium WebDriver"""
        options = Options()
        if self.headless:
            options.add_argument('--headless=new')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')

        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=options)

    def analyze_page(self, url: str) -> Dict[str, Any]:
        """
        Analyze a web page and extract interactive elements

        Args:
            url: URL to analyze

        Returns:
            Dict containing page structure and discovered elements
        """
        if not self.driver:
            self._init_driver()

        self.driver.get(url)
        self.driver.implicitly_wait(3)

        analysis = {
            'url': url,
            'title': self.driver.title,
            'inputs': self._find_inputs(),
            'buttons': self._find_buttons(),
            'links': self._find_links(),
            'forms': self._find_forms(),
            'selects': self._find_selects(),
            'textareas': self._find_textareas(),
            'clickable_elements': self._find_clickable_elements(),
        }

        return analysis

    def _find_inputs(self) -> List[Dict[str, str]]:
        """Find all input elements"""
        inputs = []
        elements = self.driver.find_elements(By.TAG_NAME, 'input')

        for idx, elem in enumerate(elements):
            try:
                if not elem.is_displayed():
                    continue

                input_info = {
                    'type': elem.get_attribute('type') or 'text',
                    'id': elem.get_attribute('id') or '',
                    'name': elem.get_attribute('name') or '',
                    'placeholder': elem.get_attribute('placeholder') or '',
                    'class': elem.get_attribute('class') or '',
                    'aria_label': elem.get_attribute('aria-label') or '',
                    'value': elem.get_attribute('value') or '',
                    'index': idx,
                    'selector_id': f"#{elem.get_attribute('id')}" if elem.get_attribute('id') else '',
                    'selector_name': f"[name='{elem.get_attribute('name')}']" if elem.get_attribute('name') else '',
                }
                inputs.append(input_info)
            except:
                continue

        return inputs

    def _find_buttons(self) -> List[Dict[str, str]]:
        """Find all button elements"""
        buttons = []

        # Find <button> elements
        button_elements = self.driver.find_elements(By.TAG_NAME, 'button')
        # Find <input type="submit/button">
        submit_elements = self.driver.find_elements(By.CSS_SELECTOR, 'input[type="submit"], input[type="button"]')

        all_buttons = button_elements + submit_elements

        for idx, elem in enumerate(all_buttons):
            try:
                if not elem.is_displayed():
                    continue

                button_info = {
                    'text': elem.text or elem.get_attribute('value') or '',
                    'id': elem.get_attribute('id') or '',
                    'name': elem.get_attribute('name') or '',
                    'class': elem.get_attribute('class') or '',
                    'type': elem.get_attribute('type') or 'button',
                    'aria_label': elem.get_attribute('aria-label') or '',
                    'index': idx,
                    'selector_id': f"#{elem.get_attribute('id')}" if elem.get_attribute('id') else '',
                    'selector_text': f"button:contains('{elem.text}')" if elem.text else '',
                }
                buttons.append(button_info)
            except:
                continue

        return buttons

    def _find_links(self) -> List[Dict[str, str]]:
        """Find all link elements"""
        links = []
        elements = self.driver.find_elements(By.TAG_NAME, 'a')

        for idx, elem in enumerate(elements[:50]):  # Limit to first 50 links
            try:
                if not elem.is_displayed():
                    continue

                link_info = {
                    'text': elem.text or '',
                    'href': elem.get_attribute('href') or '',
                    'id': elem.get_attribute('id') or '',
                    'class': elem.get_attribute('class') or '',
                    'aria_label': elem.get_attribute('aria-label') or '',
                    'index': idx,
                }
                links.append(link_info)
            except:
                continue

        return links

    def _find_forms(self) -> List[Dict[str, Any]]:
        """Find all form elements"""
        forms = []
        elements = self.driver.find_elements(By.TAG_NAME, 'form')

        for idx, elem in enumerate(elements):
            try:
                form_info = {
                    'id': elem.get_attribute('id') or '',
                    'name': elem.get_attribute('name') or '',
                    'class': elem.get_attribute('class') or '',
                    'action': elem.get_attribute('action') or '',
                    'method': elem.get_attribute('method') or 'get',
                    'index': idx,
                }
                forms.append(form_info)
            except:
                continue

        return forms

    def _find_selects(self) -> List[Dict[str, str]]:
        """Find all select/dropdown elements"""
        selects = []
        elements = self.driver.find_elements(By.TAG_NAME, 'select')

        for idx, elem in enumerate(elements):
            try:
                if not elem.is_displayed():
                    continue

                select_info = {
                    'id': elem.get_attribute('id') or '',
                    'name': elem.get_attribute('name') or '',
                    'class': elem.get_attribute('class') or '',
                    'index': idx,
                }
                selects.append(select_info)
            except:
                continue

        return selects

    def _find_textareas(self) -> List[Dict[str, str]]:
        """Find all textarea elements"""
        textareas = []
        elements = self.driver.find_elements(By.TAG_NAME, 'textarea')

        for idx, elem in enumerate(elements):
            try:
                if not elem.is_displayed():
                    continue

                textarea_info = {
                    'id': elem.get_attribute('id') or '',
                    'name': elem.get_attribute('name') or '',
                    'placeholder': elem.get_attribute('placeholder') or '',
                    'class': elem.get_attribute('class') or '',
                    'index': idx,
                }
                textareas.append(textarea_info)
            except:
                continue

        return textareas

    def _find_clickable_elements(self) -> List[Dict[str, str]]:
        """Find elements with click handlers (divs, spans with onclick, etc.)"""
        clickable = []

        # Find elements with onclick attribute
        elements = self.driver.find_elements(By.CSS_SELECTOR, '[onclick]')

        for idx, elem in enumerate(elements[:30]):  # Limit to 30
            try:
                if not elem.is_displayed():
                    continue

                clickable_info = {
                    'tag': elem.tag_name,
                    'text': elem.text[:50] if elem.text else '',
                    'id': elem.get_attribute('id') or '',
                    'class': elem.get_attribute('class') or '',
                    'index': idx,
                }
                clickable.append(clickable_info)
            except:
                continue

        return clickable

    def find_element_by_purpose(self, purpose: str, analysis: Dict[str, Any] = None) -> List[Dict[str, str]]:
        """
        Find elements by their semantic purpose (e.g., 'search', 'login', 'cart')

        Args:
            purpose: Semantic purpose (e.g., 'search', 'login', 'submit', 'cart')
            analysis: Pre-analyzed page data (if None, will analyze current page)

        Returns:
            List of matching elements with their selectors
        """
        if not analysis and not self.driver:
            raise ValueError("No page analysis provided and no active driver")

        purpose_lower = purpose.lower()
        matches = []

        # Search in inputs
        for inp in analysis.get('inputs', []):
            if self._matches_purpose(inp, purpose_lower):
                matches.append({
                    'type': 'input',
                    'element': inp,
                    'selector': inp.get('selector_id') or inp.get('selector_name') or f"input[type='{inp.get('type')}']",
                    'confidence': 0.8
                })

        # Search in buttons
        for btn in analysis.get('buttons', []):
            if self._matches_purpose(btn, purpose_lower):
                matches.append({
                    'type': 'button',
                    'element': btn,
                    'selector': btn.get('selector_id') or f"button:contains('{btn.get('text')}')",
                    'confidence': 0.9
                })

        # Search in links
        for link in analysis.get('links', []):
            if self._matches_purpose(link, purpose_lower):
                matches.append({
                    'type': 'link',
                    'element': link,
                    'selector': f"a:contains('{link.get('text')}')" if link.get('text') else '',
                    'confidence': 0.7
                })

        return matches

    def _matches_purpose(self, element: Dict[str, str], purpose: str) -> bool:
        """Check if element matches a semantic purpose"""
        searchable_text = ' '.join([
            str(element.get('text', '')),
            str(element.get('placeholder', '')),
            str(element.get('id', '')),
            str(element.get('name', '')),
            str(element.get('aria_label', '')),
            str(element.get('class', '')),
            str(element.get('type', '')),
        ]).lower()

        return purpose in searchable_text

    def get_page_summary(self, analysis: Dict[str, Any]) -> str:
        """Generate human-readable summary of page structure"""
        summary = []
        summary.append(f"Page: {analysis.get('title', 'Unknown')}")
        summary.append(f"URL: {analysis.get('url', '')}\n")

        summary.append(f"Interactive Elements:")
        summary.append(f"  - {len(analysis.get('inputs', []))} input fields")
        summary.append(f"  - {len(analysis.get('buttons', []))} buttons")
        summary.append(f"  - {len(analysis.get('links', []))} links")
        summary.append(f"  - {len(analysis.get('forms', []))} forms")
        summary.append(f"  - {len(analysis.get('selects', []))} dropdowns")

        return '\n'.join(summary)

    def quit(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()
            self.driver = None

    def __del__(self):
        """Cleanup"""
        self.quit()


if __name__ == '__main__':
    # Example usage
    analyzer = PageAnalyzer(headless=False)

    try:
        # Analyze a page
        analysis = analyzer.analyze_page('https://www.amazon.com')

        print(analyzer.get_page_summary(analysis))
        print("\n" + "="*50 + "\n")

        # Find search-related elements
        search_elements = analyzer.find_element_by_purpose('search', analysis)
        print(f"Found {len(search_elements)} search-related elements:")
        for elem in search_elements:
            print(f"  - {elem['type']}: {elem['selector']}")

        # Save analysis to JSON
        with open('page_analysis.json', 'w') as f:
            json.dump(analysis, f, indent=2)
            print("\nFull analysis saved to page_analysis.json")

    finally:
        analyzer.quit()
