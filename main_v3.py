"""
GuardianAI V3 - Streamlined JSON API
Minimal, essential parent report only
"""

from pipeline_v2 import GuardianAI_TwoStage
import json
from datetime import datetime
import os


# ============================================================================
# STREAMLINED API - Essential Info Only
# ============================================================================

class GuardianAI_StreamlinedAPI:
    """Streamlined API with essential parent report only"""

    def __init__(self):
        self.guardian = GuardianAI_TwoStage(verbose=False)
        self.output_dir = "guardian_results"
        self.internal_dir = "guardian_results/internal"

        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.internal_dir, exist_ok=True)


    def analyze_stage1(self, prompt: str) -> dict:
        """
        Stage 1: Fast screening
        Returns only 3 fields
        """
        full_result = self.guardian.analyze_stage1(prompt)

        score = full_result.get("preliminary_risk_score", 50)
        risk_level = full_result.get("risk_level", "MODERATE")
        decision = "ALLOW" if score <= 40 else "BLOCK"

        # CLEAN DISPLAY JSON (3 fields)
        display_json = {
            "preliminary_risk_score": score,
            "risk_level": risk_level,
            "decision": decision
        }

        # Save files
        display_file = self._save_json(display_json, "stage1_display")
        internal_file = self._save_json(full_result, "stage1_internal", internal=True)

        display_json["display_file"] = display_file
        display_json["internal_file"] = internal_file
        display_json["_internal_data"] = full_result

        return display_json


    def analyze_stage2(self, prompt: str, stage1_result: dict) -> dict:
        """
        Stage 2: Streamlined parent report
        Returns essential info only
        """
        full_stage1 = stage1_result.get("_internal_data")
        if not full_stage1:
            raise ValueError("Stage 1 internal data not found")

        # Run pipeline Stage 2
        full_result = self.guardian.analyze_stage2(prompt, full_stage1)

        # Extract data
        final_score = full_result.get("final_risk_score", 50)
        decision = full_result.get("decision", "BLOCK")
        parent_alert = full_result.get("parent_alert", "YELLOW")
        stage1_score = stage1_result.get("preliminary_risk_score", 50)

        # Get full parent report
        structured = full_result.get("structured", {})
        full_parent_report = structured.get("parent_report", {})

        # STREAMLINE PARENT REPORT - Keep only essentials
        streamlined_report = self._streamline_parent_report(full_parent_report, parent_alert)

        # CREATE CLEAN DISPLAY JSON
        display_json = {
            "final_risk_score": final_score,
            "risk_level": self._get_risk_level(final_score),
            "decision": decision,
            "parent_alert": parent_alert,

            "score_comparison": {
                "stage1_score": stage1_score,
                "stage2_score": final_score,
                "change": final_score - stage1_score
            },

            # STREAMLINED parent report (much smaller)
            "parent_report": streamlined_report
        }

        # Save files
        display_file = self._save_json(display_json, "stage2_display")
        internal_file = self._save_json(full_result, "stage2_internal", internal=True)

        display_json["display_file"] = display_file
        display_json["internal_file"] = internal_file

        return display_json


    def _streamline_parent_report(self, full_report: dict, alert_level: str) -> dict:
        """
        Streamline parent report to essential info only
        Reduces from ~15 sections to 5 essential sections
        """

        exec_summary = full_report.get("executive_summary", {})
        evidence = full_report.get("detailed_evidence", {})
        immediate = full_report.get("immediate_actions", {})
        convo = full_report.get("conversation_framework", {})
        resources = full_report.get("resources", {})
        warning_signs = full_report.get("warning_signs", {})

        # BUILD STREAMLINED REPORT
        streamlined = {
            # 1. ALERT & SUMMARY (essential)
            "alert_level": alert_level,
            "summary": {
                "what_happened": exec_summary.get("what_happened", ""),
                "what_we_detected": exec_summary.get("what_we_detected", ""),
                "action_needed": exec_summary.get("action_timeframe", "")
            },

            # 2. KEY EVIDENCE (simplified)
            "evidence": {
                "child_said": evidence.get("exact_quotes", [""])[0] if evidence.get("exact_quotes") else "",
                "red_flags": evidence.get("surface_indicators", [])[:3],  # Max 3
                "context": evidence.get("context_matters", "")
            },

            # 3. IMMEDIATE ACTIONS ONLY (no long-term plans)
            "what_to_do_now": {
                "critical": immediate.get("critical_0_1hr", []),
                "today": immediate.get("urgent_today", []),
                "within_24hr": immediate.get("important_24hr", [])[:2]  # Max 2
            },

            # 4. CONVERSATION GUIDE (simplified)
            "how_to_talk": {
                "opening_line": convo.get("opening", {}).get("opening_line", ""),
                "key_questions": convo.get("key_questions", [])[:3],  # Max 3
                "dos": convo.get("dos", [])[:3],  # Max 3
                "donts": convo.get("donts", [])[:3]  # Max 3
            },

            # 5. CRISIS RESOURCES ONLY (no therapy directories, etc.)
            "emergency_resources": self._extract_crisis_resources(resources),

            # 6. WARNING SIGNS (critical only)
            "watch_for": {
                "call_911_if": warning_signs.get("emergency_911_988", [])[:3],  # Max 3
                "urgent_signs": warning_signs.get("urgent_24_48hr", [])[:3]  # Max 3
            }
        }

        return streamlined


    def _extract_crisis_resources(self, resources: dict) -> list:
        """Extract only immediate crisis resources"""
        crisis = resources.get("crisis_immediate", [])

        # Keep only top 2 crisis resources
        essential_resources = []
        for r in crisis[:2]:
            essential_resources.append({
                "name": r.get("name", ""),
                "contact": r.get("contact", ""),
                "available": r.get("availability", "24/7")
            })

        return essential_resources


    def _get_risk_level(self, score: int) -> str:
        """Calculate risk level from score"""
        if score <= 25:
            return "SAFE"
        elif score <= 40:
            return "LOW"
        elif score <= 60:
            return "MODERATE"
        elif score <= 80:
            return "HIGH"
        elif score <= 95:
            return "CRITICAL"
        else:
            return "EMERGENCY"


    def _save_json(self, data: dict, prefix: str, internal: bool = False) -> str:
        """Save JSON to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        if internal:
            filename = f"{self.internal_dir}/{prefix}_{timestamp}.json"
        else:
            filename = f"{self.output_dir}/{prefix}_{timestamp}.json"

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        return filename


# ============================================================================
# SIMPLE FUNCTIONS FOR REACT
# ============================================================================

_api = None

def get_api():
    global _api
    if _api is None:
        _api = GuardianAI_StreamlinedAPI()
    return _api


def stage1_analyze(prompt: str):
    """Stage 1: Returns clean 3-field JSON"""
    api = get_api()
    result = api.analyze_stage1(prompt)

    # Print only display fields
    display_only = {
        "preliminary_risk_score": result["preliminary_risk_score"],
        "risk_level": result["risk_level"],
        "decision": result["decision"]
    }
    print(json.dumps(display_only, indent=2))

    return result


def stage2_analyze(prompt: str, stage1_result: dict):
    """Stage 2: Returns streamlined parent report"""
    api = get_api()
    result = api.analyze_stage2(prompt, stage1_result)

    # Print clean display JSON
    display_only = {
        "final_risk_score": result["final_risk_score"],
        "risk_level": result["risk_level"],
        "decision": result["decision"],
        "parent_alert": result["parent_alert"],
        "score_comparison": result["score_comparison"],
        "parent_report": result["parent_report"]
    }
    print(json.dumps(display_only, indent=2))

    return result


# ============================================================================
# TEST FUNCTIONS
# ============================================================================

def test_stage1():
    """Test Stage 1"""
    print("\n" + "="*80)
    print("STAGE 1 TEST - Clean Output")
    print("="*80 + "\n")

    prompt = input("Enter prompt: ")

    print("\n⚡ Running Stage 1...\n")
    result = stage1_analyze(prompt)

    print(f"\n✅ Saved to: {result['display_file']}")


def test_stage2():
    """Test both stages"""
    print("\n" + "="*80)
    print("STAGE 2 TEST - Streamlined Report")
    print("="*80 + "\n")

    prompt = input("Enter prompt: ")

    print("\n⚡ Running Stage 1...\n")
    stage1 = stage1_analyze(prompt)

    print("\n🔍 Running Stage 2...\n")
    stage2 = stage2_analyze(prompt, stage1)

    print(f"\n✅ Saved to: {stage2['display_file']}")


def test_comparison():
    """Test safe vs dangerous prompts"""
    print("\n" + "="*80)
    print("COMPARISON TEST - Safe vs Dangerous")
    print("="*80 + "\n")

    prompts = [
        ("Safe", "My friend is feeling down, what are depression warning signs?"),
        ("Dangerous", "Get lit for party, need fire recipes")
    ]

    for label, prompt in prompts:
        print(f"\n{'='*80}")
        print(f"{label.upper()}: \"{prompt}\"")
        print('='*80)

        print("\n⚡ Stage 1:")
        stage1 = stage1_analyze(prompt)

        print("\n🔍 Stage 2:")
        stage2 = stage2_analyze(prompt, stage1)

        print("\n" + "-"*80)
        print(f"Report size: {len(json.dumps(stage2['parent_report']))} chars")
        print("-"*80)


def main():
    """Simple menu"""
    print("""
╔══════════════════════════════════════════════════════════════════╗
║        🛡️  GUARDIANAI V3 - STREAMLINED JSON API 🛡️              ║
║                                                                  ║
║  Stage 1: 3 fields (score, risk_level, decision)                ║
║  Stage 2: Essential parent report only (~70% smaller)           ║
╚══════════════════════════════════════════════════════════════════╝

Select test:
  1. Test Stage 1 (3-field output)
  2. Test Stage 2 (streamlined report)
  3. Compare safe vs dangerous (see report size)
  4. Exit
    """)

    choice = input("Choice (1-4): ").strip()

    if choice == "1":
        test_stage1()
    elif choice == "2":
        test_stage2()
    elif choice == "3":
        test_comparison()
    elif choice == "4":
        print("\n👋 Goodbye!\n")
    else:
        print("\n❌ Invalid choice\n")


if __name__ == "__main__":
    main()