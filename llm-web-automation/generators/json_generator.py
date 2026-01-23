"""
JSON generator for web automation.
Generates structured JSON action sequences.
"""
import json
import logging
from typing import Optional, Dict, Any
from pathlib import Path
from datetime import datetime

from models.action_model import AutomationSession

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class JSONGenerator:
    """Generates JSON action sequences from automation sessions"""

    def __init__(self, output_dir: str = "output/json"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate(
        self,
        session: AutomationSession,
        output_file: Optional[str] = None,
        format: str = "detailed"
    ) -> Dict[str, Any]:
        """
        Generate JSON action sequence.

        Args:
            session: AutomationSession with actions
            output_file: Optional output file path
            format: 'detailed' or 'compact'

        Returns:
            JSON dict
        """
        logger.info(f"Generating JSON in {format} format")

        if format == "detailed":
            json_data = self._generate_detailed(session)
        elif format == "compact":
            json_data = self._generate_compact(session)
        else:
            raise ValueError(f"Unsupported format: {format}")

        # Save to file
        if not output_file:
            output_file = self.output_dir / f"{session.session_id}_actions.json"

        with open(output_file, "w") as f:
            json.dump(json_data, f, indent=2, default=str)

        logger.info(f"JSON saved to {output_file}")
        return json_data

    def _generate_detailed(self, session: AutomationSession) -> Dict[str, Any]:
        """Generate detailed JSON with all metadata"""
        return {
            "session": {
                "id": session.session_id,
                "created_at": session.created_at.isoformat() if session.created_at else None,
                "completed": session.completed,
                "prompt": session.prompt
            },
            "configuration": {
                "starting_url": session.starting_url,
                "browser": session.browser,
                "viewport": session.viewport
            },
            "authentication": self._serialize_auth(session.authentication) if session.authentication else None,
            "actions": [
                self._serialize_action_detailed(action) for action in session.actions
            ],
            "page_states": [
                self._serialize_page_state(state) for state in session.page_states
            ],
            "network_logs": session.network_logs,
            "console_logs": session.console_logs,
            "screenshots": session.screenshots,
            "metadata": session.metadata,
            "statistics": {
                "total_actions": len(session.actions),
                "total_pages": len(session.page_states),
                "duration_seconds": self._calculate_duration(session)
            }
        }

    def _generate_compact(self, session: AutomationSession) -> Dict[str, Any]:
        """Generate compact JSON with essential information only"""
        return {
            "session_id": session.session_id,
            "url": session.starting_url,
            "actions": [
                self._serialize_action_compact(action) for action in session.actions
            ]
        }

    def _serialize_action_detailed(self, action) -> Dict[str, Any]:
        """Serialize action with full details"""
        action_dict = {
            "step": action.step,
            "action": action.action,
            "description": action.description,
            "timeout": action.timeout
        }

        if action.element:
            action_dict["element"] = {
                "selector": action.element.primary,
                "type": action.element.type,
                "fallbacks": action.element.fallbacks,
                "text_content": action.element.text_content,
                "attributes": action.element.attributes
            }

        if action.value:
            action_dict["value"] = action.value

        if action.url:
            action_dict["url"] = action.url

        if action.screenshot:
            action_dict["screenshot"] = action.screenshot

        if action.timestamp:
            action_dict["timestamp"] = action.timestamp.isoformat()

        if action.metadata:
            action_dict["metadata"] = action.metadata

        return action_dict

    def _serialize_action_compact(self, action) -> Dict[str, Any]:
        """Serialize action in compact format"""
        action_dict = {
            "step": action.step,
            "action": action.action,
            "description": action.description
        }

        if action.element:
            action_dict["selector"] = action.element.primary

        if action.value:
            action_dict["value"] = action.value

        if action.url:
            action_dict["url"] = action.url

        return action_dict

    def _serialize_auth(self, auth) -> Dict[str, Any]:
        """Serialize authentication flow"""
        return {
            "type": auth.type,
            "login_url": auth.login_url,
            "has_credentials": bool(auth.credentials),
            "pre_auth_actions": len(auth.pre_auth_actions),
            "post_auth_validation": auth.post_auth_validation
        }

    def _serialize_page_state(self, state) -> Dict[str, Any]:
        """Serialize page state"""
        return {
            "url": state.url,
            "title": state.title,
            "timestamp": state.timestamp.isoformat() if state.timestamp else None,
            "screenshot": state.screenshot_path,
            "cookies_count": len(state.cookies)
        }

    def _calculate_duration(self, session: AutomationSession) -> float:
        """Calculate session duration in seconds"""
        if not session.actions or len(session.actions) < 2:
            return 0

        first_action = session.actions[0]
        last_action = session.actions[-1]

        if first_action.timestamp and last_action.timestamp:
            duration = last_action.timestamp - first_action.timestamp
            return duration.total_seconds()

        return 0

    def generate_replay_script(
        self,
        session: AutomationSession,
        output_file: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate JSON format optimized for replay engines.

        Returns JSON that can be directly consumed by automation replay tools.
        """
        replay_data = {
            "version": "1.0",
            "replay": {
                "browser": session.browser,
                "viewport": session.viewport,
                "starting_url": session.starting_url
            },
            "steps": []
        }

        for action in session.actions:
            step = {
                "id": f"step_{action.step}",
                "type": action.action,
                "description": action.description
            }

            if action.action == "navigate":
                step["url"] = action.url

            elif action.element:
                step["target"] = {
                    "selector": action.element.primary,
                    "selectorType": action.element.type,
                    "fallbacks": action.element.fallbacks
                }

                if action.value:
                    step["value"] = action.value

            if action.wait_condition:
                step["wait"] = action.wait_condition

            step["timeout"] = action.timeout

            replay_data["steps"].append(step)

        # Save to file
        if not output_file:
            output_file = self.output_dir / f"{session.session_id}_replay.json"

        with open(output_file, "w") as f:
            json.dump(replay_data, f, indent=2)

        logger.info(f"Replay script saved to {output_file}")
        return replay_data


# Example usage
if __name__ == "__main__":
    from models.action_model import (
        WebAction, ActionType, ElementSelector, SelectorType
    )

    # Create example session
    session = AutomationSession(
        session_id="example_json_session",
        starting_url="https://www.google.com",
        prompt="Search for Coforge",
        browser="chrome",
        actions=[
            WebAction(
                step=1,
                action=ActionType.NAVIGATE,
                description="Open Google",
                url="https://www.google.com",
                timestamp=datetime.now()
            ),
            WebAction(
                step=2,
                action=ActionType.FILL,
                description="Enter search term",
                element=ElementSelector(
                    primary="input[name='q']",
                    type=SelectorType.CSS,
                    fallbacks=["//input[@name='q']"]
                ),
                value="Coforge",
                timestamp=datetime.now()
            ),
            WebAction(
                step=3,
                action=ActionType.CLICK,
                description="Click search button",
                element=ElementSelector(
                    primary="input[type='submit']",
                    type=SelectorType.CSS
                ),
                timestamp=datetime.now()
            )
        ]
    )

    generator = JSONGenerator()

    # Generate detailed JSON
    detailed = generator.generate(session, format="detailed")
    print(f"Generated detailed JSON with {len(detailed['actions'])} actions")

    # Generate compact JSON
    compact = generator.generate(session, format="compact")
    print(f"Generated compact JSON with {len(compact['actions'])} actions")

    # Generate replay script
    replay = generator.generate_replay_script(session)
    print(f"Generated replay script with {len(replay['steps'])} steps")
