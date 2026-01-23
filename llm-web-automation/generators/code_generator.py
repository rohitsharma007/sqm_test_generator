"""
Code generator for web automation.
Generates Python, Java, and other language automation scripts.
"""
import logging
from typing import List, Optional
from jinja2 import Template
from pathlib import Path

from models.action_model import (
    AutomationSession, WebAction, ActionType, SelectorType
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CodeGenerator:
    """Generates executable automation code from action sequences"""

    def __init__(self, output_dir: str = "output/code"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_python(
        self,
        session: AutomationSession,
        framework: str = "selenium",
        output_file: Optional[str] = None
    ) -> str:
        """
        Generate Python automation code.

        Args:
            session: AutomationSession with actions
            framework: 'selenium' or 'playwright'
            output_file: Optional output file path

        Returns:
            Generated Python code
        """
        logger.info(f"Generating Python code with {framework}")

        if framework == "selenium":
            code = self._generate_python_selenium(session)
        elif framework == "playwright":
            code = self._generate_python_playwright(session)
        else:
            raise ValueError(f"Unsupported framework: {framework}")

        # Save to file
        if not output_file:
            output_file = self.output_dir / f"{session.session_id}_automation.py"

        with open(output_file, "w") as f:
            f.write(code)

        logger.info(f"Python code saved to {output_file}")
        return code

    def _generate_python_selenium(self, session: AutomationSession) -> str:
        """Generate Python Selenium code"""

        # Pre-generate all action codes
        action_codes = []
        for action in session.actions:
            action_code = self._generate_action_code(action)
            action_codes.append({
                'step': action.step,
                'description': action.description,
                'code': action_code
            })

        template = Template("""#!/usr/bin/env python3
\"\"\"
Generated automation script
Session: {{ session.session_id }}
Created: {{ session.created_at }}
{% if session.prompt %}
Original prompt: {{ session.prompt }}
{% endif %}
\"\"\"
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException


class AutomationTest:
    def __init__(self, headless=False):
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument("--headless")
        options.add_argument("--start-maximized")
        self.driver = webdriver.Chrome(options=options)
        self.wait = WebDriverWait(self.driver, 10)

    def run(self):
        \"\"\"Execute automation steps\"\"\"
        try:
{% for action in action_codes %}
            # Step {{ action.step }}: {{ action.description }}
{{ action.code | indent(12, first=true) }}
{% endfor %}

            print("Automation completed successfully!")

        except Exception as e:
            print(f"Error during automation: {e}")
            self.driver.save_screenshot("error_screenshot.png")
            raise

        finally:
            time.sleep(2)  # Brief pause before closing
            self.driver.quit()

    def find_element_with_fallback(self, selectors):
        \"\"\"Try multiple selectors until one works\"\"\"
        for selector_type, selector_value in selectors:
            try:
                by_type = getattr(By, selector_type.upper())
                element = self.wait.until(
                    EC.presence_of_element_located((by_type, selector_value))
                )
                return element
            except TimeoutException:
                continue
        raise NoSuchElementException(f"Could not find element with any selector")


if __name__ == "__main__":
    test = AutomationTest(headless=False)
    test.run()
""")

        code = template.render(
            session=session,
            action_codes=action_codes
        )

        return code

    def _generate_action_code(self, action: WebAction) -> str:
        """Generate Python code for a single action"""
        if action.action == ActionType.NAVIGATE:
            return f'self.driver.get("{action.url}")\ntime.sleep(1)'

        elif action.action == ActionType.CLICK:
            return self._generate_element_interaction(
                action,
                "element.click()"
            )

        elif action.action == ActionType.FILL:
            return self._generate_element_interaction(
                action,
                f'element.clear()\nelement.send_keys("{action.value}")'
            )

        elif action.action == ActionType.SUBMIT:
            return self._generate_element_interaction(
                action,
                "element.submit()"
            )

        elif action.action == ActionType.WAIT:
            return f"time.sleep({action.timeout})"

        elif action.action == ActionType.SCREENSHOT:
            return f'self.driver.save_screenshot("step_{action.step}.png")'

        else:
            return f"# TODO: Implement {action.action}"

    def _generate_element_interaction(self, action: WebAction, interaction_code: str) -> str:
        """Generate code to find element and interact with it"""
        if not action.element:
            return f"# No element selector provided for {action.action}"

        # Generate selectors list with fallbacks
        selectors = [(action.element.type, action.element.primary)]
        for fallback in action.element.fallbacks:
            selector_type = "XPATH" if fallback.startswith("//") else "CSS_SELECTOR"
            selectors.append((selector_type, fallback))

        code = f"""selectors = {selectors}
element = self.find_element_with_fallback(selectors)
{interaction_code}
time.sleep(0.5)  # Brief pause after action"""

        return code

    def _generate_python_playwright(self, session: AutomationSession) -> str:
        """Generate Python Playwright code"""

        # Pre-generate all action codes
        action_codes = []
        for action in session.actions:
            action_code = self._generate_playwright_action(action)
            action_codes.append({
                'step': action.step,
                'description': action.description,
                'code': action_code
            })

        template = Template("""#!/usr/bin/env python3
\"\"\"
Generated automation script (Playwright)
Session: {{ session.session_id }}
\"\"\"
import asyncio
from playwright.async_api import async_playwright


async def run_automation():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()

        try:
{% for action in action_codes %}
            # Step {{ action.step }}: {{ action.description }}
{{ action.code | indent(12, first=true) }}
{% endfor %}

            print("Automation completed successfully!")

        finally:
            await browser.close()


if __name__ == "__main__":
    asyncio.run(run_automation())
""")

        code = template.render(session=session, action_codes=action_codes)
        return code

    def _generate_playwright_action(self, action: WebAction) -> str:
        """Generate Playwright code for action"""
        if action.action == ActionType.NAVIGATE:
            return f'await page.goto("{action.url}")'

        elif action.action == ActionType.CLICK:
            selector = action.element.primary if action.element else "*"
            return f'await page.click("{selector}")'

        elif action.action == ActionType.FILL:
            selector = action.element.primary if action.element else "*"
            return f'await page.fill("{selector}", "{action.value}")'

        else:
            return f"# TODO: Implement {action.action}"

    def generate_java(
        self,
        session: AutomationSession,
        output_file: Optional[str] = None
    ) -> str:
        """
        Generate Java Selenium TestNG code.

        Args:
            session: AutomationSession with actions
            output_file: Optional output file path

        Returns:
            Generated Java code
        """
        logger.info("Generating Java TestNG code")

        # Pre-generate all action codes
        action_codes = []
        for action in session.actions:
            action_code = self._generate_java_action(action)
            action_codes.append({
                'step': action.step,
                'description': action.description,
                'code': action_code
            })

        template = Template("""package com.example.sqm.web.generated;

import org.testng.annotations.*;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;
import org.openqa.selenium.By;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.ui.WebDriverWait;
import org.openqa.selenium.support.ui.ExpectedConditions;
import java.time.Duration;

/**
 * Generated automation test
 * Session: {{ session.session_id }}
 * Created: {{ session.created_at }}
{% if session.prompt %}
 * Original prompt: {{ session.prompt }}
{% endif %}
 */
public class GeneratedAutomationTest {
    private WebDriver driver;
    private WebDriverWait wait;

    @BeforeClass
    public void setUp() {
        ChromeOptions options = new ChromeOptions();
        options.addArguments("--start-maximized");
        driver = new ChromeDriver(options);
        wait = new WebDriverWait(driver, Duration.ofSeconds(10));
    }

    @Test
    public void testAutomation() throws InterruptedException {
{% for action in action_codes %}
        // Step {{ action.step }}: {{ action.description }}
{{ action.code | indent(8, first=true) }}
{% endfor %}

        System.out.println("Automation completed successfully!");
    }

    @AfterClass
    public void tearDown() {
        if (driver != null) {
            driver.quit();
        }
    }

    private WebElement findElementWithFallback(String... selectors) {
        for (String selector : selectors) {
            try {
                By locator = selector.startsWith("//")
                    ? By.xpath(selector)
                    : By.cssSelector(selector);
                return wait.until(ExpectedConditions.presenceOfElementLocated(locator));
            } catch (Exception e) {
                continue;
            }
        }
        throw new RuntimeException("Could not find element with any selector");
    }
}
""")

        code = template.render(session=session, action_codes=action_codes)

        # Save to file
        if not output_file:
            output_file = self.output_dir / "GeneratedAutomationTest.java"

        with open(output_file, "w") as f:
            f.write(code)

        logger.info(f"Java code saved to {output_file}")
        return code

    def _generate_java_action(self, action: WebAction) -> str:
        """Generate Java code for action"""
        if action.action == ActionType.NAVIGATE:
            return f'driver.get("{action.url}");\nThread.sleep(1000);'

        elif action.action == ActionType.CLICK:
            selectors = self._get_java_selectors(action)
            return f'WebElement element = findElementWithFallback({selectors});\nelement.click();\nThread.sleep(500);'

        elif action.action == ActionType.FILL:
            selectors = self._get_java_selectors(action)
            return f'WebElement element = findElementWithFallback({selectors});\nelement.clear();\nelement.sendKeys("{action.value}");\nThread.sleep(500);'

        elif action.action == ActionType.SUBMIT:
            selectors = self._get_java_selectors(action)
            return f'WebElement element = findElementWithFallback({selectors});\nelement.submit();'

        elif action.action == ActionType.WAIT:
            return f"Thread.sleep({action.timeout * 1000});"

        else:
            return f"// TODO: Implement {action.action}"

    def _get_java_selectors(self, action: WebAction) -> str:
        """Get Java selector array string"""
        if not action.element:
            return '""'

        selectors = [f'"{action.element.primary}"']
        for fallback in action.element.fallbacks:
            selectors.append(f'"{fallback}"')

        return ", ".join(selectors)


# Example usage
if __name__ == "__main__":
    from models.action_model import ElementSelector

    # Create example session
    session = AutomationSession(
        session_id="example_session",
        starting_url="https://www.google.com",
        prompt="Search for Coforge on Google",
        actions=[
            WebAction(
                step=1,
                action=ActionType.NAVIGATE,
                description="Open Google",
                url="https://www.google.com"
            ),
            WebAction(
                step=2,
                action=ActionType.FILL,
                description="Enter search term",
                element=ElementSelector(
                    primary="input[name='q']",
                    type=SelectorType.CSS
                ),
                value="Coforge"
            ),
            WebAction(
                step=3,
                action=ActionType.SUBMIT,
                description="Submit search",
                element=ElementSelector(
                    primary="input[name='q']",
                    type=SelectorType.CSS
                )
            )
        ]
    )

    generator = CodeGenerator()
    python_code = generator.generate_python(session, framework="selenium")
    java_code = generator.generate_java(session)

    print("Python code generated")
    print("Java code generated")
