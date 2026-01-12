"""
SmartAutomationAgent - Intelligent web automation agent
Orchestrates page analysis, instruction parsing, element discovery, and code generation
"""

import json
import argparse
from pathlib import Path
from typing import Dict, List, Any
from page_analyzer import PageAnalyzer
from instruction_parser import InstructionParser
from element_discovery import ElementDiscovery


class SmartAutomationAgent:
    """
    Smart automation agent that can automate any website based on natural language instructions
    """

    def __init__(self, llm_type: str = 'ollama', model_name: str = 'llama3', headless: bool = True):
        """
        Initialize SmartAutomationAgent

        Args:
            llm_type: Type of LLM ('ollama' or 'hf')
            model_name: Model name
            headless: Run browser in headless mode
        """
        self.llm_type = llm_type
        self.model_name = model_name
        self.headless = headless

        self.analyzer = PageAnalyzer(headless=headless)
        self.parser = InstructionParser(llm_type=llm_type, model_name=model_name)
        self.discovery = ElementDiscovery(llm_type=llm_type, model_name=model_name)

    def process(self, url: str, instructions: str, output_dir: str = 'outputs') -> Dict[str, Any]:
        """
        Process automation request: analyze page, parse instructions, generate plan

        Args:
            url: Target URL
            instructions: Natural language instructions
            output_dir: Output directory for generated files

        Returns:
            Dict containing analysis, plan, and generated code
        """
        print(f"🤖 SmartAutomationAgent Processing...")
        print(f"📍 URL: {url}")
        print(f"📝 Instructions: {instructions}\n")
        print("=" * 70)

        # Step 1: Analyze the page
        print("\n🔍 Step 1: Analyzing page structure...")
        page_analysis = self.analyzer.analyze_page(url)
        print(self.analyzer.get_page_summary(page_analysis))

        # Step 2: Parse natural language instructions
        print("\n🧠 Step 2: Parsing natural language instructions...")
        page_summary = self.analyzer.get_page_summary(page_analysis)
        parsed_steps = self.parser.parse_instructions(instructions, page_summary)
        print(self.parser.format_steps_for_display(parsed_steps))

        # Step 3: Map steps to page elements
        print("\n🎯 Step 3: Mapping instructions to page elements...")
        automation_plan = self.discovery.generate_automation_plan(parsed_steps, page_analysis)
        print(self.discovery.format_plan_for_display(automation_plan))

        # Step 4: Generate test code
        print("\n⚙️  Step 4: Generating test code...")
        java_code = self._generate_java_test(url, instructions, automation_plan)

        # Save outputs
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # Save analysis
        analysis_file = output_path / 'page_analysis.json'
        with open(analysis_file, 'w') as f:
            json.dump(page_analysis, f, indent=2)
        print(f"✓ Page analysis saved: {analysis_file}")

        # Save automation plan
        plan_file = output_path / 'automation_plan.json'
        with open(plan_file, 'w') as f:
            json.dump(automation_plan, f, indent=2)
        print(f"✓ Automation plan saved: {plan_file}")

        # Save Java test
        java_file = output_path / 'SmartTestGenerated.java'
        with open(java_file, 'w') as f:
            f.write(java_code)
        print(f"✓ Java test code saved: {java_file}")

        print("\n✅ Processing complete!")

        return {
            'url': url,
            'instructions': instructions,
            'page_analysis': page_analysis,
            'parsed_steps': parsed_steps,
            'automation_plan': automation_plan,
            'java_code': java_code,
        }

    def _generate_java_test(self, url: str, instructions: str, plan: List[Dict[str, Any]]) -> str:
        """Generate Java TestNG test code from automation plan"""

        # Generate test method body
        steps_code = []
        steps_code.append(f'        web.open("{url}");')
        steps_code.append('        Thread.sleep(2000); // Allow page to load')

        for step in plan:
            action = step.get('action', '').lower()
            selector = step.get('selector', '')
            value = step.get('value', '')
            warning = step.get('warning', '')

            if warning:
                steps_code.append(f'        // WARNING: {warning}')
                continue

            if action == 'navigate':
                steps_code.append(f'        web.open("{value}");')
                steps_code.append('        Thread.sleep(2000);')

            elif action == 'type':
                if selector:
                    steps_code.append(f'        web.type("{selector}", "{value}");')
                    steps_code.append('        Thread.sleep(500);')

            elif action == 'click':
                if selector:
                    steps_code.append(f'        web.waitForVisible("{selector}");')
                    steps_code.append(f'        web.click("{selector}");')
                    steps_code.append('        Thread.sleep(1000);')

            elif action == 'wait':
                wait_time = value or '2000'
                steps_code.append(f'        Thread.sleep({wait_time});')

            elif action == 'extract':
                if selector:
                    steps_code.append(f'        String extracted = web.extractText("{selector}");')
                    steps_code.append('        System.out.println("Extracted: " + extracted);')

        steps_code.append('        web.screenshot("smart-automation-result");')

        # Build full Java class
        java_code = f'''package com.example.sqm.suite;

import com.example.sqm.web.WebClient;
import org.testng.annotations.Test;

/**
 * Smart-Generated Test
 *
 * URL: {url}
 * Instructions: {instructions}
 *
 * This test was automatically generated by SmartAutomationAgent
 * based on page analysis and natural language instructions.
 */
public class SmartTestGenerated {{

    @Test
    public void smartAutomationTest() {{
        WebClient web = new WebClient();
        try {{
{chr(10).join(steps_code)}

        }} catch (Exception e) {{
            System.err.println("Test failed: " + e.getMessage());
            e.printStackTrace();
        }} finally {{
            web.quit();
        }}
    }}
}}
'''

        return java_code

    def cleanup(self):
        """Clean up resources"""
        self.analyzer.quit()


def main():
    """CLI interface for SmartAutomationAgent"""
    parser = argparse.ArgumentParser(description='Smart Web Automation Agent')
    parser.add_argument('--url', required=True, help='Target URL')
    parser.add_argument('--instructions', required=True, help='Natural language instructions')
    parser.add_argument('--llm', default='ollama', choices=['ollama', 'hf'], help='LLM type')
    parser.add_argument('--model', default='llama3', help='Model name')
    parser.add_argument('--headless', default='true', choices=['true', 'false'], help='Run browser in headless mode')
    parser.add_argument('--output', default='outputs', help='Output directory')

    args = parser.parse_args()

    # Create agent
    agent = SmartAutomationAgent(
        llm_type=args.llm,
        model_name=args.model,
        headless=(args.headless == 'true')
    )

    try:
        # Process automation request
        result = agent.process(
            url=args.url,
            instructions=args.instructions,
            output_dir=args.output
        )

        print("\n" + "=" * 70)
        print("📋 Summary:")
        print(f"  URL: {result['url']}")
        print(f"  Instructions: {result['instructions']}")
        print(f"  Parsed Steps: {len(result['parsed_steps'])}")
        print(f"  Automation Steps: {len(result['automation_plan'])}")
        print(f"\n🚀 Generated test code ready at: {args.output}/SmartTestGenerated.java")
        print("\nTo run the generated test:")
        print(f"  cd java && mvn clean test -Dtest=SmartTestGenerated")

    finally:
        agent.cleanup()


if __name__ == '__main__':
    # Example usage
    import sys

    if len(sys.argv) == 1:
        # Demo mode
        print("Running in demo mode...\n")

        url = "https://www.amazon.com"
        instructions = "search for football shoe, click first result, add to cart"

        agent = SmartAutomationAgent(llm_type='ollama', model_name='llama3', headless=True)

        try:
            result = agent.process(url=url, instructions=instructions)
            print("\n✅ Demo completed successfully!")
        finally:
            agent.cleanup()
    else:
        # CLI mode
        main()
