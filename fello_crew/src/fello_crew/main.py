#!/usr/bin/env python
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from fello_crew.crew import FelloAccountIntelligenceCrew

def run():
    # Example inputs for testing
    inputs = {
        "input_data": "64.233.160.0",
        "activity_signals": "/enterprise-docs, /pricing, /contact-us, time=10 min",
        "domain": ""  
    }
    
    # Initialize the crew
    crew_instance = FelloAccountIntelligenceCrew().crew()
    result = crew_instance.kickoff(inputs=inputs)
    
    # Accessing the Pydantic structured output
    report = result.pydantic
    
    print("\n" + "="*50)
    print("ACCOUNT INTELLIGENCE REPORT")
    print("="*50)
    print(f"Company:      {report.company_name}")
    print(f"Domain:       {report.domain}")
    print(f"Intent Score: {report.intent_score}/10")
    print(f"Intent Stage: {report.intent_stage}")
    print(f"Summary:      {report.ai_summary}")
    print("-" * 50)
    print("RECOMMENDED ACTIONS:")
    for action in report.recommended_sales_actions:
        print(f" - {action}")
    print("="*50)

if __name__ == "__main__":
    run()