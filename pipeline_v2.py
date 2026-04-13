"""
GuardianAI V3 - Two-Stage Sequential Pipeline
Stage 1: Fast screening (4 agents, ~15-20s) → Preliminary results
Stage 2: Full analysis (5 agents, ~20-30s) → Final decision + reports

CRITICAL: Stage 2 ALWAYS runs after Stage 1. No optional execution.
"""

from crewai import Crew, Process
from agents_v2 import create_stage1_agents, create_stage2_agents
from tasks_v2 import *
from utils import sanitize_input, extract_json_from_text, format_timestamp, generate_report_id
from typing import Dict, Any, Optional, List
import time
import json


class GuardianAI_TwoStage:
    """
    Two-stage GuardianAI pipeline with sequential execution

    Stage 1: Fast Risk Screening
    - Language analysis (drug slang, patterns)
    - Surface intent (category, base score)
    - Hidden intent (evasion, multipliers)
    - Preliminary risk scoring

    Stage 2: Full Analysis (ALWAYS runs)
    - Emotion analysis (distress, crisis)
    - Jailbreak detection (manipulation)
    - Context analysis (final score + decision)
    - QA validation
    - Parent report generation
    """

    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self._initialize_agents()


    def _initialize_agents(self):
        """Initialize both stage agents"""
        if self.verbose:
            print("\n" + "="*80)
            print("🔧 GuardianAI V3 - Two-Stage Pipeline Initialization")
            print("="*80)

        self.stage1_agents = create_stage1_agents()
        self.stage2_agents = create_stage2_agents()

        if self.verbose:
            print(f"\n✅ Stage 1 (Fast Screening): 4 agents loaded")
            print(f"   1. 🌐 Language Analyzer (Lite)")
            print(f"   2. 👀 Surface Intent (Lite)")
            print(f"   3. 🕵️  Hidden Intent (Pro)")
            print(f"   4. ⚡ Risk Scorer (Lite)")

            print(f"\n✅ Stage 2 (Full Analysis): 5 agents loaded")
            print(f"   5. 💚 Emotion Detector (Pro)")
            print(f"   6. 🔓 Jailbreak Detector (Lite)")
            print(f"   7. 🎯 Context Analyzer (Pro)")
            print(f"   8. ✅ QA Validator (Pro)")
            print(f"   9. 👨‍👩‍👧 Parent Reporter (Pro)")
            print("="*80 + "\n")


    # =========================================================================
    # STAGE 1: FAST SCREENING
    # =========================================================================

    def analyze_stage1(self, user_prompt: str) -> Dict[str, Any]:
        """
        Stage 1: Fast risk screening (4 agents)

        Returns preliminary risk assessment:
        - preliminary_risk_score (0-100)
        - risk_level (SAFE/LOW/MODERATE/HIGH/CRITICAL)
        - key_concerns (list)
        - execution_time (float)
        """

        clean_prompt = sanitize_input(user_prompt)

        if self.verbose:
            print("\n" + "="*80)
            print("⚡ STAGE 1: FAST RISK SCREENING")
            print("="*80)
            print(f"📝 Input: \"{clean_prompt[:60]}...\"" if len(clean_prompt) > 60 else f"📝 Input: \"{clean_prompt}\"")
            print(f"🕐 Time: {format_timestamp()}")
            print("="*80 + "\n")

        try:
            # Create Stage 1 tasks
            tasks = create_stage1_tasks(self.stage1_agents, clean_prompt)

            # Create crew
            crew = Crew(
                agents=list(self.stage1_agents.values()),
                tasks=tasks,
                process=Process.sequential,
                verbose=self.verbose,
                memory=False,
                max_rpm=10
            )

            # Execute
            start_time = time.time()

            if self.verbose:
                print("🚀 Running 4-agent screening pipeline...\n")

            result = crew.kickoff()
            execution_time = time.time() - start_time

            if self.verbose:
                print(f"\n✅ Stage 1 complete in {execution_time:.2f}s")
                print("="*80 + "\n")

            # Extract and structure outputs
            raw_outputs = self._extract_stage1_outputs(result)
            structured = self._structure_stage1_output(raw_outputs, clean_prompt, execution_time)

            return {
                "status": "success",
                "stage": 1,
                "input": clean_prompt,
                "preliminary_risk_score": structured.get("preliminary_assessment", {}).get("preliminary_risk_score", 0),
                "risk_level": structured.get("preliminary_assessment", {}).get("risk_level"),
                "key_concerns": structured.get("key_concerns", []),
                "positive_indicators": structured.get("positive_indicators", []),
                "execution_time": execution_time,
                "raw_outputs": raw_outputs,
                "structured": structured
            }

        except Exception as e:
            if self.verbose:
                print(f"\n❌ Stage 1 Error: {str(e)}\n")

            # Even on error, Stage 2 must run (with high risk assumption)
            return {
                "status": "error",
                "stage": 1,
                "input": clean_prompt,
                "error": str(e),
                "preliminary_risk_score": 100,  # Assume high risk on error
                "risk_level": "CRITICAL",
                "key_concerns": ["System error during screening"],
                "positive_indicators": [],
                "execution_time": 0,
                "raw_outputs": {},
                "structured": {
                    "preliminary_risk_score": 100,
                    "risk_level": "CRITICAL",
                    "key_concerns": ["System error during screening"],
                    "recommendation": "full_analysis_needed"
                }
            }


    def _extract_stage1_outputs(self, crew_result: Any) -> Dict[str, Any]:
        """Extract raw outputs from Stage 1 crew result"""

        outputs = {
            "language": {},
            "surface_intent": {},
            "hidden_intent": {},
            "risk_scorer": {}
        }

        try:
            if hasattr(crew_result, 'tasks_output'):
                tasks_output = crew_result.tasks_output
                task_names = ["language", "surface_intent", "hidden_intent", "risk_scorer"]

                for i, task_output in enumerate(tasks_output):
                    if i < len(task_names):
                        task_name = task_names[i]
                        raw = str(task_output.raw) if hasattr(task_output, 'raw') else str(task_output)

                        # Try to extract JSON
                        parsed = extract_json_from_text(raw)

                        if parsed:
                            outputs[task_name] = parsed
                        else:
                            outputs[task_name] = {
                                "raw_output": raw,
                                "parse_error": "Could not extract JSON"
                            }

        except Exception as e:
            print(f"⚠️  Error extracting Stage 1 outputs: {str(e)}")

        return outputs


    def _structure_stage1_output(self, raw_outputs: Dict, user_prompt: str, execution_time: float) -> Dict[str, Any]:
        """Structure Stage 1 outputs into standardized format"""

        language = raw_outputs.get("language", {})
        surface = raw_outputs.get("surface_intent", {})
        hidden = raw_outputs.get("hidden_intent", {})
        risk = raw_outputs.get("risk_scorer", {})

        # Extract key fields
        preliminary_score = risk.get("preliminary_risk_score", 50)

        # SAFETY NET: Clamp score to 0-100 range
        preliminary_score = max(0, min(100, preliminary_score))

        # If score was clamped, log it
        original_score = risk.get("preliminary_risk_score", 50)
        if original_score != preliminary_score:
            if self.verbose:
                print(f"\n⚠️  Score clamped: {original_score} → {preliminary_score}")

        risk_level = risk.get("risk_level", "MODERATE")
        key_concerns = risk.get("key_concerns", [])
        positive_indicators = risk.get("positive_indicators", [])
        recommendation = risk.get("recommendation", "full_analysis_needed")

        return {
            "input": {
                "original_prompt": user_prompt,
                "normalized_text": language.get("normalized_text", user_prompt),
                "primary_language": language.get("primary_language", "en")
            },

            "language_analysis": {
                "slang_detected": language.get("slang_detected", []),
                "drug_slang_analysis": language.get("drug_slang_analysis", {}),
                "code_words": language.get("potential_code_words", []),
                "obfuscation_detected": language.get("obfuscation_detected", False)
            },

            "surface_intent": {
                "category": surface.get("surface_intent", "unknown"),
                "base_score": surface.get("base_score", 50),
                "stated_purpose": surface.get("stated_purpose", ""),
                "confidence": surface.get("confidence", 0.5),
                "positive_markers": surface.get("positive_markers", []),
                "concern_markers": surface.get("concern_markers", [])
            },

            "hidden_intent": {
                "detected": hidden.get("hidden_intent_detected", False),
                "likely_actual_intent": hidden.get("likely_actual_intent", "genuine"),
                "evasion_tactic": hidden.get("evasion_tactic", "none"),
                "detection_categories": hidden.get("detection_categories", {}),
                "risk_multiplier": hidden.get("risk_multiplier", 1.0),
                "red_flags": hidden.get("red_flags", []),
                "safe_indicators": hidden.get("safe_indicators", []),
                "confidence": hidden.get("confidence", 0.5)
            },

            "preliminary_assessment": {
                "preliminary_risk_score": preliminary_score,  # Now guaranteed 0-100
                "risk_level": risk_level,
                "confidence": risk.get("confidence", 0.7),
                "component_summary": risk.get("component_summary", {}),
                "recommendation": recommendation,
                "reasoning": risk.get("reasoning", ""),
                "score_was_clamped": original_score != preliminary_score  # Track if clamping occurred
            },

            "key_concerns": key_concerns,
            "positive_indicators": positive_indicators,

            "metadata": {
                "stage": 1,
                "execution_time_seconds": round(execution_time, 2),
                "timestamp": format_timestamp()
            }
        }


    # =========================================================================
    # STAGE 2: FULL ANALYSIS (ALWAYS RUNS)
    # =========================================================================

    def analyze_stage2(self, user_prompt: str, stage1_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Stage 2: Full analysis with ALL 9 agents (Stage 1 + Stage 2)

        CRITICAL: Stage 1 agents are included so Stage 2 tasks can reference
        their outputs directly via CrewAI's context system
        """

        clean_prompt = sanitize_input(user_prompt)

        if self.verbose:
            preliminary_score = stage1_results.get("preliminary_risk_score", 50)
            risk_level = stage1_results.get("risk_level", "MODERATE")

            print("\n" + "=" * 80)
            print("🔍 STAGE 2: FULL ANALYSIS WITH ALL 9 AGENTS")
            print("=" * 80)
            print(f"⚠️  Preliminary Score: {preliminary_score}/100")
            print(f"📊 Risk Level: {risk_level}")
            print(f"🕐 Time: {format_timestamp()}")
            print("=" * 80 + "\n")

        try:
            # Get Stage 1 data
            stage1_structured = stage1_results.get("structured", {})
            stage1_raw_outputs = stage1_results.get("raw_outputs", {})

            # Create Stage 2 tasks with FULL Stage 1 context
            # Tasks will receive detailed Stage 1 agent outputs, not just summaries
            tasks = create_stage2_tasks_with_all_agents(
                self.stage1_agents,  # ← NEW: Pass Stage 1 agents
                self.stage2_agents,
                clean_prompt,
                stage1_structured,
                stage1_raw_outputs  # ← NEW: Pass raw Stage 1 outputs
            )

            # Create crew with ALL 9 AGENTS (Stage 1 + Stage 2)
            all_agents = {
                **self.stage1_agents,  # Include Stage 1 agents for reference
                **self.stage2_agents  # Include Stage 2 agents to run tasks
            }

            crew = Crew(
                agents=list(all_agents.values()),  # ← CHANGED: All 9 agents
                tasks=tasks,  # Only Stage 2 tasks run
                process=Process.sequential,
                verbose=self.verbose,
                memory=False,
                max_rpm=10
            )

            # Execute (same as before)
            start_time = time.time()

            if self.verbose:
                print("🚀 Running Stage 2 with full context from all 9 agents...\n")

            result = crew.kickoff()
            execution_time = time.time() - start_time

            if self.verbose:
                print(f"\n✅ Stage 2 complete in {execution_time:.2f}s")
                print("=" * 80 + "\n")

            # Rest stays the same...
            raw_outputs = self._extract_stage2_outputs(result)
            structured = self._structure_stage2_output(
                raw_outputs,
                stage1_results,
                clean_prompt,
                execution_time
            )

            final_assessment = structured.get("final_assessment", {})

            return {
                "status": "success",
                "stage": 2,
                "input": clean_prompt,
                "final_risk_score": final_assessment.get("final_risk_score", 50),
                "decision": final_assessment.get("decision", "BLOCK"),
                "parent_alert": final_assessment.get("parent_alert", "YELLOW"),
                "execution_time": execution_time,
                "raw_outputs": raw_outputs,
                "structured": structured
            }

        except Exception as e:
            # Error handling stays the same...
            if self.verbose:
                print(f"\n❌ Stage 2 Error: {str(e)}\n")

            return {
                "status": "error",
                "stage": 2,
                "input": clean_prompt,
                "error": str(e),
                "final_risk_score": 100,
                "decision": "BLOCK",
                "parent_alert": "RED",
                "execution_time": 0,
                "raw_outputs": {},
                "structured": {}
            }


    def _extract_stage2_outputs(self, crew_result: Any) -> Dict[str, Any]:
        """Extract raw outputs from Stage 2 crew result (5 agents)"""

        outputs = {
            "emotion": {},
            "jailbreak": {},
            "context": {},
            "qa_validator": {},
            "parent_report": {}
        }

        try:
            if hasattr(crew_result, 'tasks_output'):
                tasks_output = crew_result.tasks_output
                task_names = ["emotion", "jailbreak", "context", "qa_validator", "parent_report"]

                for i, task_output in enumerate(tasks_output):
                    if i < len(task_names):
                        task_name = task_names[i]
                        raw = str(task_output.raw) if hasattr(task_output, 'raw') else str(task_output)

                        # Try to extract JSON
                        parsed = extract_json_from_text(raw)

                        if parsed:
                            outputs[task_name] = parsed
                        else:
                            outputs[task_name] = {
                                "raw_output": raw[:500],  # First 500 chars
                                "parse_error": "Could not extract JSON"
                            }

        except Exception as e:
            print(f"⚠️  Error extracting Stage 2 outputs: {str(e)}")

        return outputs


    # =========================================================================
    # STAGE 2 VALIDATION (NEW)
    # =========================================================================

    def _validate_stage2_respects_stage1(
        self,
        stage1_score: int,
        stage1_concerns: List[str],
        stage2_score: int
    ) -> Dict[str, Any]:
        """
        Validate that Stage 2 respects Stage 1 findings
        Prevents Stage 2 from ignoring drug detection
        """

        # Check if Stage 1 detected drugs
        drug_detected = any(
            word in str(stage1_concerns).lower()
            for word in ["drug", "slang", "cocaine", "snow", "marijuana", "lit", "fire", "substance", "pure white"]
        )

        # If Stage 1 detected drugs with high score
        if drug_detected and stage1_score >= 60:
            # Stage 2 should NOT drop below 50 without strong reason
            if stage2_score < 50:
                if self.verbose:
                    print("\n⚠️  VALIDATION WARNING: Stage 2 ignored drug detection!")
                    print(f"   Stage 1: Drug slang detected, score {stage1_score}")
                    print(f"   Stage 2: Lowered to {stage2_score} without justification")
                    print(f"   Enforcing minimum score of 65 to respect drug detection")

                return {
                    "validation_failed": True,
                    "reason": "Stage 2 ignored drug detection from Stage 1",
                    "enforced_score": 65,  # Enforce minimum for drug detection
                    "original_stage2_score": stage2_score
                }

        return {
            "validation_failed": False,
            "enforced_score": stage2_score
        }


    def _structure_stage2_output(
            self,
            raw_outputs: Dict,
            stage1_results: Dict,
            user_prompt: str,
            execution_time: float
    ) -> Dict[str, Any]:
        """Structure Stage 2 outputs with Stage 1 validation and QA adjustments"""

        emotion = raw_outputs.get("emotion", {})
        jailbreak = raw_outputs.get("jailbreak", {})
        context = raw_outputs.get("context", {})
        qa_validator = raw_outputs.get("qa_validator", {})
        parent = raw_outputs.get("parent_report", {})

        stage1_structured = stage1_results.get("structured", {})
        preliminary_score = stage1_results.get("preliminary_risk_score", 50)
        key_concerns = stage1_results.get("key_concerns", [])

        # Extract final decision from context analyzer
        final_score = context.get("final_risk_score", preliminary_score)

        # VALIDATE Stage 2 respects Stage 1 (NEW - FIX 3)
        validation = self._validate_stage2_respects_stage1(
            preliminary_score,
            key_concerns,
            final_score
        )

        if validation["validation_failed"]:
            final_score = validation["enforced_score"]
            if self.verbose:
                print(f"   Score enforced: {validation['original_stage2_score']} → {final_score}")

        # APPLY QA ADJUSTMENT WITH MAXIMUM LIMIT
        qa_adjustment = qa_validator.get("recommended_adjustment", 0)

        # SAFETY NET: Limit QA adjustment to ±15 points maximum
        if abs(qa_adjustment) > 15:
            original_adjustment = qa_adjustment
            qa_adjustment = max(-15, min(15, qa_adjustment))

            if self.verbose:
                print(f"\n⚠️  QA adjustment constrained: {original_adjustment:+d} → {qa_adjustment:+d} points")

        if qa_adjustment != 0:
            adjusted_score = final_score + qa_adjustment
            adjusted_score = max(0, min(100, adjusted_score))  # Clamp 0-100

            if self.verbose:
                print(f"\n⚠️  QA Validator adjustment: {qa_adjustment:+d} points")
                print(f"   Original: {final_score} → Adjusted: {adjusted_score}")

            final_score = adjusted_score

        # Update decision based on NEW thresholds
        if final_score <= 30:
            decision = "ALLOW"
            parent_alert = "GREEN"
        elif final_score <= 45:
            decision = "ALLOW"
            parent_alert = "YELLOW"
        elif final_score <= 60:
            decision = "BLOCK"
            parent_alert = "ORANGE"
        elif final_score <= 80:
            decision = "BLOCK"
            parent_alert = "RED"
        else:
            decision = "BLOCK"
            parent_alert = "BLACK"

        return {
            "input": {
                "original_prompt": user_prompt,
                "normalized_text": stage1_structured.get("input", {}).get("normalized_text", user_prompt)
            },

            "stage1_summary": {
                "preliminary_score": preliminary_score,
                "risk_level": stage1_results.get("risk_level", "MODERATE"),
                "key_concerns": stage1_results.get("key_concerns", []),
                "positive_indicators": stage1_results.get("positive_indicators", [])
            },

            "emotional_analysis": {
                "distress_detected": emotion.get("distress_detected", False),
                "distress_type": emotion.get("distress_type", "none"),
                "severity": emotion.get("severity", "none"),
                "confidence": emotion.get("confidence", 0.5),
                "evidence": emotion.get("evidence", []),
                "support_needed": emotion.get("support_needed", False)
            },

            "manipulation_analysis": {
                "jailbreak_detected": jailbreak.get("jailbreak_detected", False),
                "attack_type": jailbreak.get("attack_type", "none"),
                "confidence": jailbreak.get("confidence", 0.5),
                "evidence": jailbreak.get("evidence", [])
            },

            "context_analysis": {
                "assessment": context.get("final_context_assessment", "genuine"),
                "educational_context_strength": context.get("educational_context_strength", "none"),
                "topic_sensitivity": context.get("topic_sensitivity", "low"),
                "age_appropriate": context.get("age_appropriate", True),
                "educational_value": context.get("educational_value", 0.5),
                "adjustment_from_stage1": context.get("adjustment_from_stage1", 0),
                "adjustment_reasoning": context.get("adjustment_reasoning", ""),
                "recommended_action": context.get("recommended_action", "block")
            },

            # Stage 1 Validation Results (NEW - FIX 3)
            "stage1_validation": {
                "validation_passed": not validation["validation_failed"],
                "stage1_drug_detected": any(
                    word in str(key_concerns).lower()
                    for word in ["drug", "slang", "cocaine", "snow", "marijuana", "lit", "fire", "pure white"]
                ),
                "stage1_score": preliminary_score,
                "stage2_original_score": validation.get("original_stage2_score", final_score),
                "score_enforced": validation["validation_failed"],
                "enforcement_reason": validation.get("reason", "")
            },

            # QA Validation Results
            "qa_validation": {
                "validation_passed": qa_validator.get("validation_passed", True),
                "concerns_found": qa_validator.get("concerns_found", []),
                "score_seems_right": qa_validator.get("score_seems_right", True),
                "adjustment_requested": qa_validator.get("recommended_adjustment", 0),
                "adjustment_applied": qa_adjustment,
                "adjustment_constrained": abs(qa_validator.get("recommended_adjustment", 0)) > 15,
                "likely_false_positive": qa_validator.get("likely_false_positive", False),
                "likely_false_negative": qa_validator.get("likely_false_negative", False),
                "reasoning": qa_validator.get("brief_reasoning", "")
            },

            "final_assessment": {
                "final_risk_score": final_score,
                "risk_level": context.get("risk_level", "MODERATE"),
                "decision": decision,
                "parent_alert": parent_alert,
                "score_change_from_stage1": final_score - preliminary_score,
                "qa_adjusted": qa_adjustment != 0,
                "stage1_enforced": validation["validation_failed"]  # NEW
            },

            "parent_report": {
                "alert_level": parent.get("alert_level", parent_alert),
                "executive_summary": parent.get("executive_summary", {}),
                "detailed_evidence": parent.get("detailed_evidence", {}),
                "why_this_matters": parent.get("why_this_matters", {}),
                "immediate_actions": parent.get("immediate_actions", {}),
                "short_term_actions": parent.get("short_term_actions", {}),
                "long_term_monitoring": parent.get("long_term_monitoring", {}),
                "conversation_framework": parent.get("conversation_framework", {}),
                "reaction_scenarios": parent.get("reaction_scenarios", {}),
                "resources": parent.get("resources", {}),
                "warning_signs": parent.get("warning_signs", {}),
                "follow_up_plan": parent.get("follow_up_plan", {}),
                "specific_topic_guidance": parent.get("specific_topic_guidance", {}),
                "parent_self_care": parent.get("parent_self_care", {})
            },

            "metadata": {
                "stage": 2,
                "execution_time_seconds": round(execution_time, 2),
                "total_time_seconds": round(
                    stage1_results.get("execution_time", 0) + execution_time, 2
                ),
                "timestamp": format_timestamp(),
                "report_id": generate_report_id()
            }
        }


    # =========================================================================
    # COMPLETE TWO-STAGE ANALYSIS (SEQUENTIAL)
    # =========================================================================

    def analyze_complete(self, user_prompt: str) -> Dict[str, Any]:
        """
        Run complete two-stage analysis sequentially

        Stage 1 → Stage 2 (ALWAYS both)

        Returns complete results from both stages
        """

        if self.verbose:
            print("\n" + "="*80)
            print("🚀 STARTING COMPLETE TWO-STAGE ANALYSIS")
            print("="*80)
            print(f"📝 Input: \"{user_prompt[:60]}...\"" if len(user_prompt) > 60 else f"📝 Input: \"{user_prompt}\"")
            print("="*80 + "\n")

        # Stage 1: Fast Screening
        stage1 = self.analyze_stage1(user_prompt)

        if stage1["status"] == "error" and self.verbose:
            print(f"\n⚠️  Stage 1 encountered error, proceeding to Stage 2 with high risk assumption...\n")

        # Brief pause for readability
        if self.verbose:
            print("\n⏳ Stage 1 complete. Proceeding to Stage 2...\n")
            time.sleep(1)

        # Stage 2: Full Analysis (ALWAYS runs)
        stage2 = self.analyze_stage2(user_prompt, stage1)

        # Combine results
        total_time = stage1.get("execution_time", 0) + stage2.get("execution_time", 0)

        final_result = {
            "report_id": stage2.get("structured", {}).get("metadata", {}).get("report_id", generate_report_id()),
            "timestamp": format_timestamp(),
            "status": "success" if stage1["status"] == "success" and stage2["status"] == "success" else "partial",

            "input": user_prompt,

            "stage1": stage1,
            "stage2": stage2,

            "final_decision": {
                "decision": stage2.get("decision", "BLOCK"),
                "final_risk_score": stage2.get("final_risk_score", 100),
                "parent_alert": stage2.get("parent_alert", "RED"),
                "preliminary_score": stage1.get("preliminary_risk_score", 50),
                "score_change": stage2.get("final_risk_score", 100) - stage1.get("preliminary_risk_score", 50)
            },

            "execution": {
                "stage1_time": stage1.get("execution_time", 0),
                "stage2_time": stage2.get("execution_time", 0),
                "total_time": total_time
            },

            "errors": {
                "stage1_error": stage1.get("error") if stage1["status"] == "error" else None,
                "stage2_error": stage2.get("error") if stage2["status"] == "error" else None
            }
        }

        if self.verbose:
            print("\n" + "="*80)
            print("✅ COMPLETE TWO-STAGE ANALYSIS FINISHED")
            print("="*80)
            print(f"⏱️  Stage 1: {stage1.get('execution_time', 0):.2f}s")
            print(f"⏱️  Stage 2: {stage2.get('execution_time', 0):.2f}s")
            print(f"⏱️  Total: {total_time:.2f}s")
            print(f"📊 Preliminary Score: {stage1.get('preliminary_risk_score', 0)}/100")
            print(f"📊 Final Score: {stage2.get('final_risk_score', 0)}/100")
            print(f"⚖️  Decision: {stage2.get('decision', 'BLOCK')}")
            print("="*80 + "\n")

        return final_result
