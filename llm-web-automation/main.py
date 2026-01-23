#!/usr/bin/env python3
"""
LLM-Powered Web Automation System
Main entry point and CLI interface
"""
import argparse
import logging
import sys
from pathlib import Path
import yaml

try:
    from core.llm_interpreter_fixed import LLMInterpreter
except ImportError:
    from core.llm_interpreter import LLMInterpreter
from recorders.browser_recorder import BrowserRecorder
from generators.code_generator import CodeGenerator
from generators.json_generator import JSONGenerator
from models.action_model import AutomationSession

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class WebAutomationCLI:
    """CLI interface for web automation system"""

    def __init__(self, config_path: str = "config/config.yaml"):
        self.config = self._load_config(config_path)
        self.llm_interpreter = None
        self.code_generator = CodeGenerator(self.config["output"]["directory"] + "/code")
        self.json_generator = JSONGenerator(self.config["output"]["directory"] + "/json")

    def _load_config(self, config_path: str) -> dict:
        """Load configuration from YAML file"""
        try:
            with open(config_path, "r") as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            logger.warning(f"Config file not found: {config_path}, using defaults")
            return self._default_config()

    def _default_config(self) -> dict:
        """Return default configuration"""
        return {
            "llm": {
                "provider": "ollama",
                "model": "llama3"
            },
            "browser": {
                "driver": "chrome",
                "headless": False
            },
            "output": {
                "format": "both",
                "language": "python",
                "directory": "output"
            }
        }

    def run_from_prompt(self, prompt: str, url: str = None):
        """
        Generate and execute automation from natural language prompt.

        Args:
            prompt: Natural language description
            url: Optional starting URL
        """
        logger.info("=" * 60)
        logger.info("Running automation from prompt")
        logger.info(f"Prompt: {prompt}")
        logger.info("=" * 60)

        # Initialize LLM interpreter
        if not self.llm_interpreter:
            self.llm_interpreter = LLMInterpreter(
                llm_provider=self.config["llm"]["provider"],
                model=self.config["llm"]["model"]
            )

        # Parse prompt into actions
        logger.info("Parsing prompt with LLM...")
        actions = self.llm_interpreter.parse_prompt(prompt, url)

        logger.info(f"Generated {len(actions)} actions:")
        for action in actions:
            logger.info(f"  {action.step}. {action.description}")

        # Create session
        session = AutomationSession(
            session_id=f"prompt_{Path(url).stem if url else 'automation'}",
            starting_url=url or actions[0].url if actions else "https://www.google.com",
            prompt=prompt,
            actions=actions,
            browser=self.config["browser"]["driver"]
        )

        # Generate outputs
        self._generate_outputs(session)

        logger.info("Automation script generation completed!")

    def record_session(self, url: str):
        """
        Record live user interactions.

        Args:
            url: Starting URL
        """
        logger.info("=" * 60)
        logger.info("Starting recording mode")
        logger.info(f"URL: {url}")
        logger.info("=" * 60)

        recorder = BrowserRecorder(
            browser=self.config["browser"]["driver"],
            headless=self.config["browser"]["headless"]
        )

        # Start recording
        session = recorder.start(url)

        logger.info("Recording started. Perform actions in the browser.")
        logger.info("Press Enter when you're done recording...")
        input()

        # Stop recording
        session = recorder.stop()
        session_path = recorder.save_session()

        logger.info(f"Session recorded: {session_path}")
        logger.info(f"Total actions: {len(session.actions)}")

        # Generate outputs from recorded session
        self._generate_outputs(session)

    def generate_from_session(self, session_file: str):
        """
        Generate code from existing session file.

        Args:
            session_file: Path to session JSON file
        """
        logger.info("=" * 60)
        logger.info("Generating from session file")
        logger.info(f"File: {session_file}")
        logger.info("=" * 60)

        # Load session
        session = BrowserRecorder.load_session(session_file)

        logger.info(f"Loaded session: {session.session_id}")
        logger.info(f"Actions: {len(session.actions)}")

        # Generate outputs
        self._generate_outputs(session)

    def _generate_outputs(self, session: AutomationSession):
        """Generate all configured outputs"""
        output_format = self.config["output"]["format"]
        language = self.config["output"]["language"]

        if output_format in ["code", "both"]:
            logger.info(f"Generating {language} code...")

            if language == "python":
                code = self.code_generator.generate_python(session, framework="selenium")
                logger.info(f"Python code generated: {len(code)} characters")

            elif language == "java":
                code = self.code_generator.generate_java(session)
                logger.info(f"Java code generated: {len(code)} characters")

        if output_format in ["json", "both"]:
            logger.info("Generating JSON...")
            json_data = self.json_generator.generate(
                session,
                format=self.config["output"].get("json_format", "detailed")
            )
            logger.info(f"JSON generated: {len(json_data['actions'])} actions")

            # Also generate replay script
            self.json_generator.generate_replay_script(session)
            logger.info("Replay script generated")


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="LLM-Powered Web Automation System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate from natural language prompt
  python main.py --prompt "open Google and search for Coforge and click on careers"

  # Generate with specific URL
  python main.py --prompt "search for laptops" --url "https://www.amazon.com"

  # Record live user actions
  python main.py --mode record --url "https://example.com"

  # Generate from recorded session
  python main.py --mode generate --session output/sessions/my_session.json

  # Use different LLM
  python main.py --prompt "your prompt" --llm ollama --model llama3

  # Generate Java code
  python main.py --prompt "your prompt" --language java

  # Generate JSON only
  python main.py --prompt "your prompt" --output json
        """
    )

    parser.add_argument(
        "--mode",
        choices=["prompt", "record", "generate"],
        default="prompt",
        help="Operation mode"
    )

    parser.add_argument(
        "--prompt",
        type=str,
        help="Natural language prompt describing automation"
    )

    parser.add_argument(
        "--url",
        type=str,
        help="Starting URL"
    )

    parser.add_argument(
        "--session",
        type=str,
        help="Path to session file (for generate mode)"
    )

    parser.add_argument(
        "--llm",
        type=str,
        default="ollama",
        choices=["ollama", "openai", "anthropic"],
        help="LLM provider"
    )

    parser.add_argument(
        "--model",
        type=str,
        default="llama3",
        help="LLM model name"
    )

    parser.add_argument(
        "--output",
        type=str,
        choices=["code", "json", "both"],
        default="both",
        help="Output format"
    )

    parser.add_argument(
        "--language",
        type=str,
        choices=["python", "java"],
        default="python",
        help="Code language"
    )

    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run browser in headless mode"
    )

    parser.add_argument(
        "--config",
        type=str,
        default="config/config.yaml",
        help="Path to config file"
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Verbose logging"
    )

    args = parser.parse_args()

    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Initialize CLI
    cli = WebAutomationCLI(args.config)

    # Override config with CLI arguments
    if args.llm:
        cli.config["llm"]["provider"] = args.llm
    if args.model:
        cli.config["llm"]["model"] = args.model
    if args.output:
        cli.config["output"]["format"] = args.output
    if args.language:
        cli.config["output"]["language"] = args.language
    if args.headless:
        cli.config["browser"]["headless"] = True

    try:
        # Execute based on mode
        if args.mode == "prompt":
            if not args.prompt:
                parser.error("--prompt is required for prompt mode")
            cli.run_from_prompt(args.prompt, args.url)

        elif args.mode == "record":
            if not args.url:
                parser.error("--url is required for record mode")
            cli.record_session(args.url)

        elif args.mode == "generate":
            if not args.session:
                parser.error("--session is required for generate mode")
            cli.generate_from_session(args.session)

    except KeyboardInterrupt:
        logger.info("\nOperation cancelled by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=args.verbose)
        sys.exit(1)


if __name__ == "__main__":
    main()
