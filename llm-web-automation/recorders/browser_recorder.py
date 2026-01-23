"""
Browser interaction recorder.
Records user actions in real-time and generates action sequences.
"""
import json
import logging
from datetime import datetime
from typing import Optional, List
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

from models.action_model import (
    AutomationSession, WebAction, ActionType, ElementSelector,
    SelectorType, PageState
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class BrowserRecorder:
    """Records browser interactions and generates automation sessions"""

    def __init__(self, browser: str = "chrome", headless: bool = False):
        self.browser = browser
        self.headless = headless
        self.driver: Optional[webdriver.Chrome] = None
        self.session: Optional[AutomationSession] = None
        self.is_recording = False
        self.step_counter = 0

    def start(self, url: str, session_id: Optional[str] = None) -> AutomationSession:
        """
        Start recording session.

        Args:
            url: Starting URL
            session_id: Optional session ID, generated if not provided

        Returns:
            AutomationSession object
        """
        logger.info(f"Starting recording session for {url}")

        # Initialize browser
        self.driver = self._init_browser()

        # Create session
        if not session_id:
            session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        self.session = AutomationSession(
            session_id=session_id,
            starting_url=url,
            browser=self.browser
        )

        # Navigate to starting URL
        self.driver.get(url)
        self.is_recording = True

        # Record initial page state
        self._capture_page_state()

        # Inject recording JavaScript
        self._inject_recorder_script()

        logger.info(f"Recording started: {session_id}")
        return self.session

    def _init_browser(self) -> webdriver.Chrome:
        """Initialize browser with recording capabilities"""
        options = webdriver.ChromeOptions()

        if self.headless:
            options.add_argument("--headless")

        options.add_argument("--start-maximized")
        options.add_argument("--disable-blink-features=AutomationControlled")

        # Enable performance logging
        options.set_capability("goog:loggingPrefs", {"performance": "ALL"})

        driver = webdriver.Chrome(options=options)
        return driver

    def _inject_recorder_script(self):
        """Inject JavaScript to record user interactions"""
        recorder_js = """
        window.recordedActions = [];

        // Record clicks
        document.addEventListener('click', function(e) {
            const element = e.target;
            window.recordedActions.push({
                type: 'click',
                tag: element.tagName,
                id: element.id,
                className: element.className,
                text: element.textContent?.substring(0, 50),
                xpath: getXPath(element),
                timestamp: new Date().toISOString()
            });
        }, true);

        // Record input changes
        document.addEventListener('input', function(e) {
            const element = e.target;
            window.recordedActions.push({
                type: 'fill',
                tag: element.tagName,
                id: element.id,
                name: element.name,
                className: element.className,
                value: element.value,
                xpath: getXPath(element),
                timestamp: new Date().toISOString()
            });
        }, true);

        // Record form submissions
        document.addEventListener('submit', function(e) {
            const form = e.target;
            window.recordedActions.push({
                type: 'submit',
                tag: form.tagName,
                id: form.id,
                action: form.action,
                xpath: getXPath(form),
                timestamp: new Date().toISOString()
            });
        }, true);

        // Helper to get XPath
        function getXPath(element) {
            if (element.id) {
                return `//*[@id="${element.id}"]`;
            }
            if (element === document.body) {
                return '/html/body';
            }

            let ix = 0;
            const siblings = element.parentNode?.childNodes;
            if (siblings) {
                for (let i = 0; i < siblings.length; i++) {
                    const sibling = siblings[i];
                    if (sibling === element) {
                        return getXPath(element.parentNode) + '/' + element.tagName.toLowerCase() + '[' + (ix + 1) + ']';
                    }
                    if (sibling.nodeType === 1 && sibling.tagName === element.tagName) {
                        ix++;
                    }
                }
            }
            return '';
        }

        console.log('Action recorder initialized');
        """

        self.driver.execute_script(recorder_js)
        logger.debug("Recorder script injected")

    def get_recorded_actions(self) -> List[dict]:
        """Retrieve actions recorded by JavaScript"""
        if not self.driver:
            return []

        try:
            actions = self.driver.execute_script("return window.recordedActions || [];")
            # Clear recorded actions
            self.driver.execute_script("window.recordedActions = [];")
            return actions
        except Exception as e:
            logger.error(f"Error retrieving recorded actions: {e}")
            return []

    def record_action(self, action_type: ActionType, **kwargs) -> WebAction:
        """
        Manually record an action.

        Args:
            action_type: Type of action
            **kwargs: Action parameters

        Returns:
            Created WebAction
        """
        if not self.is_recording:
            raise RuntimeError("Recording not started")

        self.step_counter += 1

        action = WebAction(
            step=self.step_counter,
            action=action_type,
            description=kwargs.get("description", f"Step {self.step_counter}"),
            element=kwargs.get("element"),
            value=kwargs.get("value"),
            url=kwargs.get("url"),
            timestamp=datetime.now()
        )

        self.session.actions.append(action)
        logger.debug(f"Recorded action: {action.action} - {action.description}")

        return action

    def _capture_page_state(self):
        """Capture current page state"""
        if not self.driver:
            return

        state = PageState(
            url=self.driver.current_url,
            title=self.driver.title,
            cookies=[cookie for cookie in self.driver.get_cookies()],
            timestamp=datetime.now()
        )

        # Capture screenshot
        screenshot_dir = Path("output/screenshots")
        screenshot_dir.mkdir(parents=True, exist_ok=True)

        screenshot_path = screenshot_dir / f"{self.session.session_id}_step_{self.step_counter}.png"
        self.driver.save_screenshot(str(screenshot_path))
        state.screenshot_path = str(screenshot_path)

        self.session.page_states.append(state)
        self.session.screenshots.append(str(screenshot_path))

    def stop(self) -> AutomationSession:
        """
        Stop recording and finalize session.

        Returns:
            Completed AutomationSession
        """
        logger.info("Stopping recording session")

        if not self.is_recording:
            raise RuntimeError("Recording not started")

        # Get any remaining recorded actions from JavaScript
        js_actions = self.get_recorded_actions()
        for js_action in js_actions:
            self._convert_js_action(js_action)

        # Final page state
        self._capture_page_state()

        # Mark session as completed
        self.session.completed = True
        self.is_recording = False

        # Close browser
        if self.driver:
            self.driver.quit()
            self.driver = None

        logger.info(f"Recording stopped: {len(self.session.actions)} actions recorded")
        return self.session

    def _convert_js_action(self, js_action: dict):
        """Convert JavaScript-recorded action to WebAction"""
        action_type = ActionType(js_action["type"])

        # Build element selector
        element = None
        if "id" in js_action and js_action["id"]:
            element = ElementSelector(
                primary=f"#{js_action['id']}",
                type=SelectorType.CSS,
                fallbacks=[js_action.get("xpath", "")]
            )
        elif "name" in js_action and js_action["name"]:
            element = ElementSelector(
                primary=f"[name='{js_action['name']}']",
                type=SelectorType.CSS,
                fallbacks=[js_action.get("xpath", "")]
            )
        elif "xpath" in js_action:
            element = ElementSelector(
                primary=js_action["xpath"],
                type=SelectorType.XPATH
            )

        self.step_counter += 1
        action = WebAction(
            step=self.step_counter,
            action=action_type,
            description=f"{action_type.value} on {js_action.get('tag', 'element')}",
            element=element,
            value=js_action.get("value"),
            timestamp=datetime.fromisoformat(js_action["timestamp"].replace('Z', '+00:00'))
        )

        self.session.actions.append(action)

    def save_session(self, output_path: Optional[str] = None) -> str:
        """
        Save session to JSON file.

        Args:
            output_path: Optional output path

        Returns:
            Path to saved file
        """
        if not self.session:
            raise RuntimeError("No session to save")

        if not output_path:
            output_dir = Path("output/sessions")
            output_dir.mkdir(parents=True, exist_ok=True)
            output_path = output_dir / f"{self.session.session_id}.json"

        with open(output_path, "w") as f:
            json.dump(self.session.model_dump(mode='json'), f, indent=2, default=str)

        logger.info(f"Session saved to {output_path}")
        return str(output_path)

    @staticmethod
    def load_session(file_path: str) -> AutomationSession:
        """Load session from JSON file"""
        with open(file_path, "r") as f:
            data = json.load(f)
        return AutomationSession(**data)


# Example usage
if __name__ == "__main__":
    recorder = BrowserRecorder()

    # Start recording
    session = recorder.start("https://www.google.com")

    print("Recording started. Perform actions in the browser...")
    print("Press Enter when done...")
    input()

    # Stop and save
    session = recorder.stop()
    session_path = recorder.save_session()

    print(f"Session saved: {session_path}")
    print(f"Total actions: {len(session.actions)}")
