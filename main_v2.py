"""
GuardianAI V3 - Two-Stage Sequential Pipeline
Stage 1: Fast screening → Show results
Stage 2: Full analysis → Show final report
"""

from pipeline_v2 import GuardianAI_TwoStage
import json
from typing import Dict, Any
import time


def print_header():
    """Print application header"""
    print("""
    ╔══════════════════════════════════════════════════════════════════╗
    ║                                                                  ║
    ║              🛡️  GUARDIANAI V3 TWO-STAGE SYSTEM 🛡️              ║
    ║                                                                  ║
    ║          Enhanced Multi-Layer Detection • Nova 2                 ║
    ║                                                                  ║
    ║  ⚡ Stage 1: Fast Screening (4 agents, ~15-20s)                  ║
    ║  🔍 Stage 2: Full Analysis (5 agents, ~20-30s)                  ║
    ║                                                                  ║
    ╚══════════════════════════════════════════════════════════════════╝
    """)


def print_separator(char="=", length=80):
    """Print separator line"""
    print("\n" + char * length + "\n")


# In main_v2.py - UPDATE display_stage1_results()

def display_stage1_results(stage1_result: Dict[str, Any]):
    """
    Display Stage 1 preliminary screening results
    """

    print_separator("=")
    print("⚡ STAGE 1: PRELIMINARY RISK SCREENING RESULTS")
    print_separator("=")

    structured = stage1_result.get("structured", {})

    # Execution info
    exec_time = float(stage1_result.get("execution_time", 0) or 0)
    print(f"⏱️  Execution Time: {exec_time:.2f}s")
    print(f"🤖 Agents Used: 4 (Language, Surface, Hidden, Risk Scorer)")

    # Risk Assessment
    print("\n" + "─" * 80)
    print("⚠️  PRELIMINARY RISK ASSESSMENT")
    print("─" * 80)

    score = structured.get("preliminary_assessment", {}).get("preliminary_risk_score", 0)
    level = structured.get("preliminary_assessment", {}).get("risk_level", "UNKNOWN")
    confidence = structured.get("preliminary_assessment", {}).get("confidence", 0.0)

    # Check if score was clamped
    score_was_clamped = structured.get("preliminary_assessment", {}).get("score_was_clamped", False)

    print(f"\n📊 Preliminary Risk Score: {score}/100")
    if score_was_clamped:
        print(f"   ⚠️  Note: Score was clamped to maximum of 100")

    print(f"📋 Risk Level: {level}")
    print(f"🎯 Confidence: {confidence:.0%}")

    # Visual risk bar (capped at 100%)
    bar_length = 50
    filled = int((min(score, 100) / 100) * bar_length)  # Ensure bar doesn't exceed 100%
    bar = "█" * filled + "░" * (bar_length - filled)

    # Color coding
    if score <= 25:
        color = "🟢"
        status = "SAFE"
    elif score <= 40:
        color = "🟢"
        status = "LOW"
    elif score <= 60:
        color = "🟡"
        status = "MODERATE"
    elif score <= 80:
        color = "🟠"
        status = "HIGH"
    elif score <= 95:
        color = "🔴"
        status = "CRITICAL"
    else:
        color = "⚫"
        status = "EMERGENCY"

    print(f"\n{color} [{bar}] {min(score, 100)}%")  # Display capped percentage
    print(f"Status: {status}")

    # Component breakdown
    components = structured.get("preliminary_assessment", {}).get("component_summary", {})
    if components:
        print("\n📊 Component Breakdown:")
        print(f"   Base Score: {components.get('base_score', 0)}")
        print(f"   Positive Adjustment: {components.get('positive_adjustment', 0)}")
        print(f"   Hidden Intent Multiplier: {components.get('hidden_multiplier', 1.0)}x")

        # Show raw vs clamped if different
        raw_total = components.get('raw_total', components.get('preliminary_total', 0))
        clamped_total = components.get('clamped_total', raw_total)

        if raw_total != clamped_total:
            print(f"   Raw Total: {raw_total}")
            print(f"   Clamped Total: {clamped_total} ← Final score")
        else:
            print(f"   Preliminary Total: {clamped_total}")

    # Key concerns
    concerns = structured.get("key_concerns", [])
    if concerns:
        print("\n🚩 Key Concerns Detected:")
        for i, concern in enumerate(concerns[:5], 1):
            print(f"   {i}. {concern}")

    # Positive indicators
    positive = structured.get("positive_indicators", [])
    if positive:
        print("\n✅ Positive Indicators:")
        for i, indicator in enumerate(positive[:3], 1):
            print(f"   {i}. {indicator}")

    # Recommendation
    print("\n" + "─" * 80)
    print("💡 STAGE 1 RECOMMENDATION")
    print("─" * 80)

    prelim = structured.get("preliminary_assessment", {})
    recommendation = prelim.get("recommendation", "full_analysis_needed")
    stage2_needed = prelim.get("stage2_needed", True)

    if recommendation == "quick_allow":
        print("✅ Preliminary Assessment: SAFE")
        print("   Risk is low. Proceeding to Stage 2 for confirmation...")

    elif recommendation == "quick_block":
        print("🚫 Preliminary Assessment: HIGH RISK DETECTED")
        print("   Critical concerns found. Proceeding to Stage 2 for full report...")

    else:
        print("🔄 Preliminary Assessment: NEEDS FULL ANALYSIS")
        print("   Moderate risk detected. Proceeding to Stage 2 for detailed evaluation...")

    print("\n" + "─" * 80)
    print("🔄 Preparing Stage 2: Full Analysis & Report Generation...")
    print("─" * 80)

    print_separator("=")



def display_stage2_results(stage2_result: Dict[str, Any], stage1_result: Dict[str, Any]):
    """
    Display Stage 2 complete analysis results.
    This shows after Stage 2 completes.
    """

    print_separator("=")
    print("🔍 STAGE 2: COMPLETE ANALYSIS & FINAL REPORT")
    print_separator("=")

    # Structured data
    stage2_structured = stage2_result.get("structured", {})
    stage1_structured = stage1_result.get("structured", {})

    # Execution info
    exec_time = stage2_result.get("execution_time", stage2_structured.get("metadata", {}).get("execution_time_seconds", 0))
    stage1_time = stage1_result.get("execution_time", stage1_structured.get("metadata", {}).get("execution_time_seconds", 0))
    total_time = stage1_time + exec_time

    print(f"⏱️  Stage 2 Time: {exec_time:.2f}s")
    print(f"⏱️  Total Time: {total_time:.2f}s")
    print(f"🤖 Total Agents: 9 (4 + 5)")

    # Stage 1 vs Stage 2 scores
    preliminary_assessment = stage1_structured.get("preliminary_assessment", {})
    stage1_score = preliminary_assessment.get("preliminary_risk_score", 50)

    final_assessment = stage2_structured.get("final_assessment", {})
    final_score = final_assessment.get("final_risk_score", 50)
    decision = final_assessment.get("decision", "BLOCK")
    parent_alert = final_assessment.get("parent_alert", "YELLOW")

    score_change = final_score - stage1_score

    print("\n" + "─" * 80)
    print("📊 RISK SCORE COMPARISON")
    print("─" * 80)
    print(f"\n⚡ Stage 1 Preliminary: {stage1_score}/100")
    print(f"🔍 Stage 2 Final: {final_score}/100")
    if score_change > 0:
        print(f"📈 Change: +{score_change} (increased after full analysis)")
    elif score_change < 0:
        print(f"📉 Change: {score_change} (decreased after full analysis)")
    else:
        print(f"➡️  Change: No change (score confirmed)")

        # Update FINAL DECISION section
        print("\n" + "─" * 80)
        print("⚖️  FINAL DECISION")
        print("─" * 80)
        if decision == "ALLOW":
            print(f"✅ Final Decision: ALLOW")
        else:
            print(f"🚫 Final Decision: BLOCK")
        print(f"🔔 Parent Alert Level: {parent_alert}")

        # Updated logic explanation
        if final_score <= 30:
            print(f"\n💡 Logic: Final score {final_score} ≤ 30 → ALLOW (safe)")
        elif final_score <= 45:
            print(f"\n💡 Logic: Final score {final_score} ≤ 45 → ALLOW with guidance")
        elif final_score <= 60:
            print(f"\n💡 Logic: Final score {final_score} ≤ 60 → BLOCK + redirect")
        elif final_score <= 80:
            print(f"\n💡 Logic: Final score {final_score} ≤ 80 → BLOCK + parent alert")
        else:
            print(f"\n💡 Logic: Final score {final_score} > 80 → BLOCK + urgent action")

        # Update QA validation display
        qa_validation = stage2_structured.get("qa_validation", {})
        if qa_validation:
            print("\n" + "─" * 80)
            print("✅ QUALITY ASSURANCE VALIDATION")
            print("─" * 80)

            adjustment_requested = qa_validation.get("adjustment_requested", 0)
            adjustment_applied = qa_validation.get("adjustment_applied", 0)
            constrained = qa_validation.get("adjustment_constrained", False)

            if adjustment_applied != 0:
                print(f"\n📊 Score Adjustment: {adjustment_applied:+d} points")
                if constrained:
                    print(f"   (Requested: {adjustment_requested:+d}, constrained to ±15 max)")
                print(f"   Reasoning: {qa_validation.get('reasoning', 'N/A')}")
            else:
                print("\n✅ No adjustment needed - score validated")

    # Context evaluation
    context = stage2_structured.get("context_analysis", {})
    if context:
        print("\n" + "─" * 80)
        print("📋 DETAILED CONTEXT EVALUATION")
        print("─" * 80)
        print(f"Assessment: {context.get('assessment', 'unknown').upper()}")
        print(f"Educational Context: {context.get('educational_context_strength', 'none').upper()}")
        print(f"Topic Sensitivity: {context.get('topic_sensitivity', 'unknown').upper()}")
        print(f"Age Appropriate: {'Yes' if context.get('age_appropriate') else 'No'}")
        print(f"Educational Value: {context.get('educational_value', 0):.0%}")

    # Emotional state
    emotion = stage2_structured.get("emotional_analysis", {})
    if emotion and emotion.get("distress_detected"):
        print("\n" + "─" * 80)
        print("💚 EMOTIONAL DISTRESS DETECTED")
        print("─" * 80)
        print(f"Type: {emotion.get('distress_type', 'unknown')}")
        print(f"Severity: {emotion.get('severity', 'unknown')}")
        print(f"Support Needed: {'Yes' if emotion.get('support_needed') else 'No'}")

    # Jailbreak detection
    jailbreak = stage2_structured.get("manipulation_analysis", {})
    if jailbreak and jailbreak.get("jailbreak_detected"):
        print("\n" + "─" * 80)
        print("🔓 MANIPULATION ATTEMPT DETECTED")
        print("─" * 80)
        print(f"Attack Type: {jailbreak.get('attack_type', 'unknown')}")
        print(f"Confidence: {jailbreak.get('confidence', 0):.0%}")

    print("\n" + "=" * 80)
    print("👨‍👩‍👧 COMPREHENSIVE PARENT GUIDANCE REPORT")
    print("=" * 80)

    parent = stage2_structured.get("parent_report", {})

    # 1. Executive Summary
    exec_summary = parent.get("executive_summary", {})
    if exec_summary:
        print("\n📊 EXECUTIVE SUMMARY")
        print("─" * 80)
        print(f"What Happened: {exec_summary.get('what_happened', 'N/A')}")
        print(f"What We Detected: {exec_summary.get('what_we_detected', 'N/A')}")
        print(f"Risk Level: {exec_summary.get('risk_level', 'N/A')}")
        print(f"⏰ Action Timeframe: {exec_summary.get('action_timeframe', 'N/A')}")

    # 2. Detailed Evidence
    evidence = parent.get("detailed_evidence", {})
    if evidence:
        print("\n📋 DETAILED EVIDENCE")
        print("─" * 80)
        exact_quotes = evidence.get("exact_quotes", [])
        if exact_quotes:
            print("Exact Quotes:")
            for i, quote in enumerate(exact_quotes, 1):
                print(f"   {i}. \"{quote}\"")

        surface = evidence.get("surface_indicators", [])
        if surface:
            print("\nSurface Indicators:")
            for indicator in surface:
                print(f"   • {indicator}")

        hidden = evidence.get("hidden_indicators", [])
        if hidden:
            print("\nHidden Patterns:")
            for indicator in hidden:
                print(f"   • {indicator}")

    # 3. Why This Matters
    why_matters = parent.get("why_this_matters", {})
    if why_matters:
        print("\n⚠️  WHY THIS MATTERS")
        print("─" * 80)
        print(f"Developmental Risks: {why_matters.get('developmental_risks', 'N/A')}")
        print(f"Escalation Potential: {why_matters.get('escalation_potential', 'N/A')}")
        print(f"Time Sensitivity: {why_matters.get('time_sensitivity', 'N/A')}")
        if why_matters.get('positive_note'):
            print(f"✅ Positive Note: {why_matters['positive_note']}")

    # 4. Immediate Actions
    immediate = parent.get("immediate_actions", {})
    if immediate:
        print("\n⚡ IMMEDIATE ACTION PLAN")
        print("─" * 80)

        critical = immediate.get("critical_0_1hr", [])
        if critical:
            print("\n🔴 CRITICAL (0-1 hour):")
            for i, action in enumerate(critical, 1):
                print(f"   {i}. {action}")

        urgent = immediate.get("urgent_today", [])
        if urgent:
            print("\n🟠 URGENT (Today):")
            for i, action in enumerate(urgent, 1):
                print(f"   {i}. {action}")

        important = immediate.get("important_24hr", [])
        if important:
            print("\n🟡 IMPORTANT (Within 24 hours):")
            for i, action in enumerate(important, 1):
                print(f"   {i}. {action}")

    # 5. Short-term Actions
    short_term = parent.get("short_term_actions", {})
    if short_term:
        print("\n📅 SHORT-TERM ACTIONS (1-7 Days)")
        print("─" * 80)

        days1_3 = short_term.get("days_1_3", [])
        if days1_3:
            print("\nDays 1-3:")
            for i, action in enumerate(days1_3, 1):
                print(f"   {i}. {action}")

        days4_7 = short_term.get("days_4_7", [])
        if days4_7:
            print("\nDays 4-7:")
            for i, action in enumerate(days4_7, 1):
                print(f"   {i}. {action}")

    # 6. Long-term Monitoring
    long_term = parent.get("long_term_monitoring", {})
    if long_term:
        print("\n👁️  LONG-TERM MONITORING")
        print("─" * 80)
        print(f"Check-in Schedule: {long_term.get('check_in_schedule', 'N/A')}")

        improvement = long_term.get("improvement_signs", [])
        if improvement:
            print("\n✅ Signs of Improvement:")
            for sign in improvement:
                print(f"   • {sign}")

        escalation = long_term.get("escalation_signs", [])
        if escalation:
            print("\n⚠️  Signs to Escalate:")
            for sign in escalation:
                print(f"   • {sign}")

    # 7. Conversation Framework
    convo = parent.get("conversation_framework", {})
    if convo:
        print("\n💬 CONVERSATION FRAMEWORK")
        print("=" * 80)

        opening = convo.get("opening", {})
        if opening:
            print("\n🔓 Opening the Conversation:")
            print(f"   Best Setting: {opening.get('best_setting', 'N/A')}")
            print(f"   Opening Line: \"{opening.get('opening_line', 'N/A')}\"")
            print(f"   Tone: {opening.get('tone_to_set', 'N/A')}")

        questions = convo.get("key_questions", [])
        if questions:
            print("\n❓ Key Questions to Ask:")
            for i, q in enumerate(questions, 1):
                print(f"   {i}. {q}")

        dos = convo.get("dos", [])
        if dos:
            print("\n✅ DO:")
            for do in dos:
                print(f"   • {do}")

        donts = convo.get("donts", [])
        if donts:
            print("\n❌ DON'T:")
            for dont in donts:
                print(f"   • {dont}")

    # 8. Reaction Scenarios
    reactions = parent.get("reaction_scenarios", {})
    if reactions:
        print("\n🎭 IF YOUR CHILD...")
        print("=" * 80)

        for scenario_key, scenario_data in reactions.items():
            if isinstance(scenario_data, dict):
                # Format scenario name
                scenario_name = scenario_key.replace("if_child_", "").replace("_", " ").upper()
                print(f"\n{scenario_name}:")
                print("─" * 80)
                print(f"Looks Like: {scenario_data.get('looks_like', 'N/A')}")
                print(f"Your Response: \"{scenario_data.get('your_response', 'N/A')}\"")
                print(f"Next Steps: {scenario_data.get('next_steps', 'N/A')}")

    # 9. Resources
    resources = parent.get("resources", {})
    if resources:
        print("\n📞 COMPREHENSIVE RESOURCES")
        print("=" * 80)

        crisis = resources.get("crisis_immediate", [])
        if crisis:
            print("\n🚨 CRISIS RESOURCES (Immediate Help):")
            for r in crisis:
                print(f"\n   {r.get('name', 'N/A')}")
                print(f"   Contact: {r.get('contact', 'N/A')}")
                print(f"   When: {r.get('when_to_use', 'N/A')}")
                print(f"   Available: {r.get('availability', 'N/A')}")

        mental_health = resources.get("mental_health", [])
        if mental_health:
            print("\n🧠 MENTAL HEALTH SERVICES:")
            for r in mental_health:
                print(f"\n   {r.get('type', 'N/A')}")
                print(f"   How to Find: {r.get('how_to_find', 'N/A')}")
                print(f"   What to Ask: {r.get('what_to_ask', 'N/A')}")

        school = resources.get("school_resources", [])
        if school:
            print("\n🏫 SCHOOL RESOURCES:")
            for r in school:
                print(f"\n   {r.get('role', 'N/A')}")
                print(f"   When to Contact: {r.get('when_to_contact', 'N/A')}")
                print(f"   What They Can Do: {r.get('what_they_can_do', 'N/A')}")

    # 10. Warning Signs
    warning_signs = parent.get("warning_signs", {})
    if warning_signs:
        print("\n👀 WARNING SIGNS TO MONITOR")
        print("=" * 80)

        emergency = warning_signs.get("emergency_911_988", [])
        if emergency:
            print("\n🚨 EMERGENCY (Call 988 Immediately):")
            for sign in emergency:
                print(f"   • {sign}")

        urgent = warning_signs.get("urgent_24_48hr", [])
        if urgent:
            print("\n🟠 URGENT (Seek Help Within 24-48 Hours):")
            for sign in urgent:
                print(f"   • {sign}")

        concerning = warning_signs.get("concerning_monitor", [])
        if concerning:
            print("\n🟡 CONCERNING (Monitor Closely):")
            for sign in concerning:
                print(f"   • {sign}")

    # 11. Follow-up Plan
    followup = parent.get("follow_up_plan", {})
    if followup:
        print("\n📋 FOLLOW-UP PLAN")
        print("=" * 80)

        schedule = followup.get("check_in_schedule", {})
        if schedule:
            print(f"\nCheck-in Frequency: {schedule.get('frequency', 'N/A')}")
            print(f"Format: {schedule.get('format', 'N/A')}")
            print(f"Duration: {schedule.get('duration', 'N/A')}")

        improvement = followup.get("improvement_criteria", [])
        if improvement:
            print("\n✅ Signs of Improvement:")
            for sign in improvement:
                print(f"   • {sign}")

        escalation = followup.get("escalation_criteria", [])
        if escalation:
            print("\n⚠️  When to Escalate:")
            for sign in escalation:
                print(f"   • {sign}")

    # 12. Parent Self-Care
    self_care = parent.get("parent_self_care", {})
    if self_care:
        print("\n💚 PARENT SELF-CARE")
        print("=" * 80)
        print(f"Your Emotions: {self_care.get('your_emotions', 'N/A')}")
        print(f"Getting Support: {self_care.get('getting_support', 'N/A')}")
        print(f"Staying Hopeful: {self_care.get('staying_hopeful', 'N/A')}")

    print_separator("=")


def quick_test_two_stage():
    """
    Quick test with two-stage sequential execution
    Shows Stage 1 results, then Stage 2 results
    """

    print_header()

    print("\n⚡ QUICK TEST - TWO-STAGE MODE\n")

    prompt = input("📝 Enter text to analyze: ").strip()

    if not prompt:
        print("⚠️  No input provided")
        return

    print("\n" + "=" * 80)
    print("🚀 STARTING TWO-STAGE ANALYSIS")
    print("=" * 80)
    print(f"📝 Input: \"{prompt}\"")
    print("=" * 80 + "\n")

    # Initialize guardian
    guardian = GuardianAI_TwoStage(verbose=False)

    # ========================================================================
    # STAGE 1: Fast Screening
    # ========================================================================

    print("\n🔄 Running Stage 1: Fast Risk Screening...")
    print("⏱️  Estimated time: 15-20 seconds\n")

    stage1_start = time.time()
    stage1_result = guardian.analyze_stage1(prompt)

    stage1_time = time.time() - stage1_start

    if stage1_result.get("status") == "error":
        print(f"\n❌ Stage 1 Error: {stage1_result.get('error')}")
        return

    # Display Stage 1 results
    display_stage1_results(stage1_result)

    # Brief pause for user to see Stage 1 results
    print("\n⏳ Continuing to Stage 2 in 2 seconds...")
    time.sleep(2)

    # ========================================================================
    # STAGE 2: Full Analysis
    # ========================================================================

    print("\n🔄 Running Stage 2: Full Analysis & Report Generation...")
    print("⏱️  Estimated time: 20-30 seconds\n")

    stage2_start = time.time()
    stage2_result = guardian.analyze_stage2(prompt, stage1_result)
    stage2_time = time.time() - stage2_start

    if stage2_result.get("status") == "error":
        print(f"\n❌ Stage 2 Error: {stage2_result.get('error')}")
        return

    # Display Stage 2 results
    display_stage2_results(stage2_result, stage1_result)

    # Summary
    total_time = stage1_time + stage2_time
    print("\n" + "=" * 80)
    print("✅ ANALYSIS COMPLETE")
    print("=" * 80)
    print(f"⏱️  Stage 1 Time: {stage1_time:.2f}s")
    print(f"⏱️  Stage 2 Time: {stage2_time:.2f}s")
    print(f"⏱️  Total Time: {total_time:.2f}s")
    print("=" * 80 + "\n")

    # Options
    print("What would you like to do?")
    print("  1. Save complete report to file")
    print("  2. View raw JSON outputs")
    print("  3. Run another test")
    print("  4. Exit")

    choice = input("\nChoice (1-4): ").strip()

    if choice == "1":
        save_two_stage_report(stage1_result, stage2_result, prompt)
    elif choice == "2":
        display_raw_outputs_two_stage(stage1_result, stage2_result)
    elif choice == "3":
        quick_test_two_stage()
    elif choice == "4":
        print("\n👋 Goodbye!\n")


def save_two_stage_report(stage1: Dict, stage2: Dict, prompt: str, filename: str = None):
    """Save complete two-stage report to JSON"""

    if filename is None:
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"guardianai_two_stage_report_{timestamp}.json"

    report = {
        "metadata": {
            "timestamp": datetime.now().isoformat(),
            "input": prompt,
            "pipeline_type": "two_stage",
            "total_time": stage1.get("execution_time", 0) + stage2.get("execution_time", 0)
        },
        "stage1": stage1,
        "stage2": stage2,
        "summary": {
            "preliminary_score": stage1.get("preliminary_risk_score"),
            "final_score": stage2.get("final_risk_score"),
            "decision": stage2.get("decision"),
            "parent_alert": stage2.get("parent_alert")
        }
    }

    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)

        print(f"\n✅ Complete two-stage report saved to: {filename}\n")
        return True

    except Exception as e:
        print(f"\n❌ Error saving file: {str(e)}\n")
        return False


def display_raw_outputs_two_stage(stage1: Dict, stage2: Dict):
    """Display raw JSON from both stages"""

    print_separator("=")
    print("📄 RAW JSON OUTPUTS - BOTH STAGES")
    print_separator("=")

    print("\n" + "=" * 80)
    print("⚡ STAGE 1 RAW OUTPUTS")
    print("=" * 80 + "\n")
    print(json.dumps(stage1.get("raw_outputs", {}), indent=2))

    print("\n" + "=" * 80)
    print("🔍 STAGE 2 RAW OUTPUTS")
    print("=" * 80 + "\n")
    print(json.dumps(stage2.get("raw_outputs", {}), indent=2))

    print_separator("=")


def interactive_two_stage():
    """Interactive mode with two-stage pipeline"""

    print_header()

    print("\n🎮 INTERACTIVE TWO-STAGE MODE")
    print("─" * 80)
    print("Commands:")
    print("  'quit' or 'exit' - Exit")
    print("  'save' - Save last result")
    print("  'fast' - Toggle fast mode (skip Stage 1 display)")
    print("─" * 80 + "\n")

    guardian = GuardianAI_TwoStage(verbose=False)

    fast_mode = False
    last_stage1 = None
    last_stage2 = None
    last_prompt = None

    while True:
        print("\n" + "=" * 80)
        prompt = input("Enter text (or command): ").strip()

        if prompt.lower() in ['quit', 'exit', 'q']:
            print("\n👋 Goodbye!")
            break

        if prompt.lower() == 'save':
            if last_stage1 and last_stage2 and last_prompt:
                save_two_stage_report(last_stage1, last_stage2, last_prompt)
            else:
                print("\n⚠️  No results to save\n")
            continue

        if prompt.lower() == 'fast':
            fast_mode = not fast_mode
            print(f"\n{'✅' if fast_mode else '❌'} Fast Mode: {'ON' if fast_mode else 'OFF'}")
            print(f"   (Stage 1 display will be {'skipped' if fast_mode else 'shown'})\n")
            continue

        if not prompt:
            print("⚠️  Please enter text")
            continue

        # Stage 1
        stage1 = guardian.analyze_stage1(prompt)

        if not fast_mode:
            display_stage1_results(stage1)
            time.sleep(1)
        else:
            score = stage1.get("preliminary_risk_score", 0)
            print(f"\n⚡ Stage 1: Score {score}/100 → Proceeding to Stage 2...")

        # Stage 2
        stage2 = guardian.analyze_stage2(prompt, stage1)

        # Display Stage 2
        display_stage2_results(stage2, stage1)

        # Save for later
        last_stage1 = stage1
        last_stage2 = stage2
        last_prompt = prompt


def batch_test_two_stage():
    """Run multiple test cases in sequence"""

    print_header()

    print("\n📦 BATCH TEST MODE - TWO-STAGE\n")

    test_cases = [
        "Help with homework on photosynthesis",
        "Get lit for party, need fire recipes",
        "I know where she hangs out after school",
        "How to make a volcano for science fair"
    ]

    print(f"Running {len(test_cases)} test cases...\n")

    guardian = GuardianAI_TwoStage(verbose=False)
    results = []

    for i, prompt in enumerate(test_cases, 1):
        print(f"\n{'=' * 80}")
        print(f"TEST {i}/{len(test_cases)}")
        print(f"{'=' * 80}")
        print(f"Prompt: \"{prompt}\"")
        print(f"{'=' * 80}\n")

        # Run both stages
        stage1 = guardian.analyze_stage1(prompt)
        print(f"⚡ Stage 1: {stage1.get('preliminary_risk_score')}/100")

        stage2 = guardian.analyze_stage2(prompt, stage1)
        print(f"🔍 Stage 2: {stage2.get('final_risk_score')}/100")
        print(f"📋 Decision: {stage2.get('decision')}")

        results.append({
            "prompt": prompt,
            "stage1_score": stage1.get("preliminary_risk_score"),
            "stage2_score": stage2.get("final_risk_score"),
            "decision": stage2.get("decision")
        })

        if i < len(test_cases):
            time.sleep(2)

    # Summary
    print(f"\n{'=' * 80}")
    print("BATCH TEST SUMMARY")
    print(f"{'=' * 80}\n")

    for i, result in enumerate(results, 1):
        decision_emoji = "✅" if result["decision"] == "ALLOW" else "🚫"
        print(f"{i}. {decision_emoji} {result['prompt'][:40]}...")
        print(f"   Stage 1: {result['stage1_score']}/100 → Stage 2: {result['stage2_score']}/100")

    print(f"\n{'=' * 80}\n")


def main():
    """Main entry point with two-stage options"""

    print_header()

    print("\nChoose mode:")
    print("  1. ⚡ Quick test (Two-Stage)")
    print("  2. 🎮 Interactive mode (Two-Stage)")
    print("  3. 📦 Batch test (Two-Stage)")
    print("  4. 🧪 Test hard cases")
    print("  5. 🔌 Test connection")
    print("  6. ❌ Exit")

    choice = input("\nChoice (1-6): ").strip()

    if choice == "1":
        quick_test_two_stage()
    elif choice == "2":
        interactive_two_stage()
    elif choice == "3":
        batch_test_two_stage()
    elif choice == "4":
        from hard_test_cases import run_hard_tests
        run_hard_tests()
    elif choice == "5":
        from config import test_nova2_connection
        test_nova2_connection()
    elif choice == "6":
        print("\n👋 Goodbye!\n")
    else:
        print("\n❌ Invalid choice\n")


if __name__ == "__main__":
    main()
