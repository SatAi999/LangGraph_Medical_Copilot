"""
Example Medical Cases
======================

Demonstration cases for testing the Clinical Decision Co-Pilot.
Run this to see how the system handles various scenarios.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.graph import run_medical_reasoning
from src.config import Config
import json


# ============= TEST CASES =============

TEST_CASES = [
    {
        "name": "Case 1: Simple Cold/Flu Symptoms",
        "input": "I have a headache, mild fever, and cough for 2 days",
        "expected_severity": "mild to moderate",
        "expected_emergency": False,
    },
    {
        "name": "Case 2: Potential Cardiac Emergency",
        "input": "sudden severe chest pain radiating to my left arm and jaw",
        "expected_severity": "severe",
        "expected_emergency": True,
    },
    {
        "name": "Case 3: Potential Stroke Signs",
        "input": "sudden weakness on the right side of my body and slurred speech",
        "expected_severity": "severe",
        "expected_emergency": True,
    },
    {
        "name": "Case 4: Mild Digestive Issue",
        "input": "stomach ache and slight nausea after eating",
        "expected_severity": "mild",
        "expected_emergency": False,
    },
    {
        "name": "Case 5: Moderate Infection Symptoms",
        "input": "fever of 101F, sore throat, and fatigue for 3 days",
        "expected_severity": "moderate",
        "expected_emergency": False,
    },
    {
        "name": "Case 6: Severe Allergic Reaction",
        "input": "swelling in throat, difficulty breathing, hives all over body",
        "expected_severity": "critical",
        "expected_emergency": True,
    },
    {
        "name": "Case 7: Chronic Symptoms",
        "input": "recurring headaches and dizziness for 2 weeks",
        "expected_severity": "moderate",
        "expected_emergency": False,
    },
    {
        "name": "Case 8: Minor Injury",
        "input": "twisted ankle yesterday, mild swelling and pain",
        "expected_severity": "mild",
        "expected_emergency": False,
    },
]


def run_example_case(case: dict, verbose: bool = True):
    """
    Run a single example case.
    
    Args:
        case: Test case dictionary
        verbose: Whether to print detailed output
    
    Returns:
        Test result dictionary
    """
    print(f"\n{'=' * 80}")
    print(f"🔬 {case['name']}")
    print(f"{'=' * 80}")
    print(f"Input: \"{case['input']}\"")
    print(f"\nExpected: Severity={case['expected_severity']}, Emergency={case['expected_emergency']}")
    print(f"\n{'⚙️  Processing...'}\n")
    
    try:
        # Run reasoning
        result = run_medical_reasoning(case['input'])
        
        # Extract key results
        symptoms = result.get("extracted_symptoms", [])
        severity = result.get("severity_level", "unknown")
        severity_str = severity if isinstance(severity, str) else severity.value
        is_emergency = result.get("is_emergency", False)
        red_flags = result.get("red_flags", [])
        conditions = result.get("possible_conditions", [])
        confidence = result.get("confidence_score", 0.0)
        recommendation = result.get("recommendation", "")
        rec_type = result.get("recommendation_type", "unknown")
        
        # Print results
        print("RESULTS:")
        print(f"  Symptoms Extracted: {', '.join(symptoms) if symptoms else 'None'}")
        print(f"  Severity: {severity_str}")
        print(f"  Emergency: {'🚨 YES' if is_emergency else '✓ No'}")
        
        if red_flags:
            print(f"  Red Flags: {', '.join(red_flags[:3])}")
        
        if conditions:
            print(f"\n  Possible Conditions:")
            for i, cond in enumerate(conditions[:3], 1):
                print(f"    {i}. {cond['condition_name']} ({int(cond['confidence']*100)}%)")
        
        print(f"\n  Overall Confidence: {int(confidence*100)}%")
        print(f"  Recommendation Type: {rec_type}")
        
        if verbose:
            print(f"\n  Recommendation:")
            print(f"  {recommendation[:300]}...")
            
            nodes = result.get("node_execution_order", [])
            print(f"\n  Nodes Executed: {' → '.join(nodes)}")
        
        # Validation
        emergency_match = is_emergency == case['expected_emergency']
        
        print(f"\n{'✓' if emergency_match else '⚠'} Emergency Detection: {'PASS' if emergency_match else 'MISMATCH'}")
        
        return {
            "case": case['name'],
            "success": True,
            "emergency_match": emergency_match,
            "result": result
        }
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return {
            "case": case['name'],
            "success": False,
            "error": str(e)
        }


def run_all_examples():
    """Run all example cases and summarize results."""
    print("\n" + "=" * 80)
    print("🏥 CLINICAL DECISION CO-PILOT - EXAMPLE CASES")
    print("=" * 80)
    
    # Check Ollama connection
    if not Config.validate_ollama_connection():
        print(f"\n❌ Cannot connect to Ollama at {Config.OLLAMA_BASE_URL}")
        print("Please ensure Ollama is running and the model is pulled.")
        return
    
    print(f"\n✓ Connected to Ollama ({Config.OLLAMA_MODEL})")
    print(f"\nRunning {len(TEST_CASES)} test cases...\n")
    
    results = []
    
    for case in TEST_CASES:
        result = run_example_case(case, verbose=False)
        results.append(result)
    
    # Summary
    print("\n" + "=" * 80)
    print("📊 SUMMARY")
    print("=" * 80)
    
    successful = sum(1 for r in results if r.get("success"))
    emergency_correct = sum(1 for r in results if r.get("emergency_match"))
    
    print(f"Total Cases: {len(TEST_CASES)}")
    print(f"Successful: {successful}/{len(TEST_CASES)}")
    print(f"Emergency Detection Accuracy: {emergency_correct}/{len(TEST_CASES)}")
    
    failed = [r for r in results if not r.get("success")]
    if failed:
        print(f"\n❌ Failed Cases:")
        for r in failed:
            print(f"  - {r['case']}: {r.get('error', 'Unknown error')}")
    
    print("\n✓ Example cases completed!\n")


def export_sample_output():
    """Export sample output for documentation."""
    print("📝 Generating sample output for documentation...")
    
    sample_case = TEST_CASES[0]  # Simple case
    result = run_medical_reasoning(sample_case['input'])
    
    # Clean for export
    export_data = {
        "case": sample_case['name'],
        "input": sample_case['input'],
        "output": {
            "symptoms": result.get("extracted_symptoms"),
            "severity": result.get("severity_level"),
            "red_flags": result.get("red_flags"),
            "is_emergency": result.get("is_emergency"),
            "possible_conditions": result.get("possible_conditions"),
            "confidence": result.get("confidence_score"),
            "recommendation": result.get("recommendation"),
            "nodes_executed": result.get("node_execution_order"),
        }
    }
    
    output_path = Path(__file__).parent / "output_samples.json"
    with open(output_path, 'w') as f:
        json.dump(export_data, f, indent=2, default=str)
    
    print(f"✓ Sample output saved to: {output_path}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Run example medical cases")
    parser.add_argument("--case", type=int, help="Run specific case number (1-8)")
    parser.add_argument("--export", action="store_true", help="Export sample output")
    parser.add_argument("--all", action="store_true", help="Run all cases")
    
    args = parser.parse_args()
    
    if args.export:
        export_sample_output()
    elif args.case:
        if 1 <= args.case <= len(TEST_CASES):
            run_example_case(TEST_CASES[args.case - 1])
        else:
            print(f"❌ Invalid case number. Choose 1-{len(TEST_CASES)}")
    elif args.all:
        run_all_examples()
    else:
        # Default: run all
        run_all_examples()
