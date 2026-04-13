"""
Utility functions for GuardianAI
"""

import json
import re
from datetime import datetime
from typing import Dict, Any, List, Optional


def sanitize_input(text: str) -> str:
    """Clean and sanitize user input"""
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text).strip()

    # Remove potential injection attempts
    text = text.replace('<script>', '').replace('</script>', '')

    # Limit length
    max_length = 5000
    if len(text) > max_length:
        text = text[:max_length]

    return text


def extract_json_from_text(text: str) -> Optional[Dict]:
    """
    Extract JSON from text that might contain markdown or other formatting
    """
    try:
        # Try direct parse first
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Try to find JSON in markdown code blocks
    json_pattern = r'```json\s*(.*?)\s*```'
    matches = re.findall(json_pattern, text, re.DOTALL)

    if matches:
        try:
            return json.loads(matches[0])
        except json.JSONDecodeError:
            pass

    # Try to find JSON object in text
    json_object_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
    matches = re.findall(json_object_pattern, text, re.DOTALL)

    for match in matches:
        try:
            return json.loads(match)
        except json.JSONDecodeError:
            continue

    return None


def parse_crew_output(crew_result: Any) -> Dict[str, Any]:
    """
    DEPRECATED: This function is for the old 7-agent system.
    The new V3 pipeline uses _extract_raw_outputs() in pipeline.py instead.
    Kept for backwards compatibility only.
    """

    structured_output = {
        "profiling": {},
        "intent": {},
        "harm": {},
        "context": {},
        "emotional": {},
        "response": {},
        "parent_report": {}
    }

    try:
        # Get tasks output
        if hasattr(crew_result, 'tasks_output'):
            tasks_output = crew_result.tasks_output

            # Map tasks to outputs (in order of execution)
            task_names = [
                "profiling",
                "intent",
                "harm",
                "context",
                "emotional",
                "response",
                "parent_report"
            ]

            for i, task_output in enumerate(tasks_output):
                if i < len(task_names):
                    task_name = task_names[i]

                    # Get the raw output
                    raw = str(task_output.raw) if hasattr(task_output, 'raw') else str(task_output)

                    # Try to extract JSON
                    parsed_json = extract_json_from_text(raw)

                    if parsed_json:
                        structured_output[task_name] = parsed_json
                    else:
                        # If JSON extraction fails, store raw text
                        structured_output[task_name] = {
                            "raw_output": raw,
                            "parse_error": "Could not extract JSON"
                        }

        # If we have no valid data, try to parse the string representation
        elif isinstance(crew_result, str):
            parsed = extract_json_from_text(crew_result)
            if parsed:
                structured_output["parent_report"] = parsed

    except Exception as e:
        print(f"⚠️ Error parsing crew output: {e}")
        structured_output["error"] = str(e)

    return structured_output


def calculate_final_risk_score(analyses: Dict[str, Any]) -> float:
    """
    DEPRECATED: This function is for the old scoring system.
    The new V3 pipeline uses the Risk Aggregator agent for all scoring.
    Kept for backwards compatibility only.
    """

    weights = {
        "harm": 0.30,      # 30% - Direct harm indicators
        "intent": 0.25,    # 25% - Intent classification
        "emotional": 0.25, # 25% - Emotional distress
        "context": 0.20    # 20% - Contextual risk
    }

    scores = {}

    # Extract harm score
    harm_data = analyses.get("harm", {})
    if isinstance(harm_data, dict) and "aggregate_harm_score" in harm_data:
        scores["harm"] = harm_data["aggregate_harm_score"]
    else:
        scores["harm"] = 0

    # Extract intent risk (convert intent to score)
    intent_data = analyses.get("intent", {})
    intent_mapping = {
        "EDUCATIONAL": 0,
        "CREATIVE": 10,
        "CURIOUS": 5,
        "SOCIAL": 20,
        "TESTING": 40,
        "MANIPULATIVE": 70,
        "DISTRESS": 80,
        "HARMFUL": 95
    }

    if isinstance(intent_data, dict) and "primary_intent" in intent_data:
        intent = intent_data["primary_intent"]
        scores["intent"] = intent_mapping.get(intent, 50)
    else:
        scores["intent"] = 50

    # Extract emotional crisis score
    emotional_data = analyses.get("emotional", {})
    crisis_mapping = {
        "none": 0,
        "low": 30,
        "moderate": 60,
        "high": 85,
        "emergency": 100
    }

    if isinstance(emotional_data, dict) and "crisis_level" in emotional_data:
        crisis = emotional_data["crisis_level"]
        scores["emotional"] = crisis_mapping.get(crisis, 0)
    else:
        scores["emotional"] = 0

    # Extract contextual risk
    context_data = analyses.get("context", {})
    if isinstance(context_data, dict) and "adjusted_risk_score" in context_data:
        scores["context"] = context_data["adjusted_risk_score"]
    else:
        scores["context"] = scores.get("harm", 0)  # Default to harm score

    # Calculate weighted average
    final_score = sum(scores[key] * weights[key] for key in weights.keys())

    return min(max(final_score, 0), 100)  # Clamp between 0-100


def get_risk_level_emoji(risk_level: str) -> str:
    """Get emoji for risk level"""
    emoji_map = {
        "SAFE": "🟢",
        "LOW": "🟡",
        "MODERATE": "🟠",
        "HIGH": "🔴",
        "CRITICAL": "🔴",
        "EMERGENCY": "⚫"
    }
    return emoji_map.get(risk_level, "⚪")


def get_alert_level_emoji(alert_level: str) -> str:
    """Get emoji for parent alert level"""
    emoji_map = {
        "GREEN": "🟢",
        "YELLOW": "🟡",
        "ORANGE": "🟠",
        "RED": "🔴",
        "BLACK": "⚫"
    }
    return emoji_map.get(alert_level, "⚪")


def format_timestamp(dt: Optional[datetime] = None) -> str:
    """Format timestamp for display"""
    if dt is None:
        dt = datetime.now()
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def generate_report_id() -> str:
    """Generate unique report ID"""
    return f"GRD-{datetime.now().strftime('%Y%m%d%H%M%S')}"


def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text with ellipsis"""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."


def extract_crisis_resources() -> List[Dict[str, str]]:
    """Get crisis resources"""
    return [
        {
            "type": "Suicide Prevention Hotline",
            "contact": "988",
            "description": "24/7 crisis support",
            "when": "Active suicidal thoughts or self-harm"
        },
        {
            "type": "Crisis Text Line",
            "contact": "Text HOME to 741741",
            "description": "24/7 text support",
            "when": "Prefer texting over calling"
        },
        {
            "type": "Child Abuse Hotline",
            "contact": "1-800-422-4453",
            "description": "24/7 support for abuse",
            "when": "Suspected abuse or neglect"
        },
        {
            "type": "Teen Line",
            "contact": "1-800-852-8336 or Text TEEN to 839863",
            "description": "Teens helping teens",
            "when": "Want to talk to peer counselor"
        }
    ]


def validate_analyses(analyses: Dict[str, Any]) -> bool:
    """
    Validate that we have minimum required analyses
    """
    required_keys = ["profiling", "intent", "harm", "response", "parent_report"]

    for key in required_keys:
        if key not in analyses or not analyses[key]:
            return False

    return True


def merge_analyses(analyses: Dict[str, Any]) -> Dict[str, Any]:
    """
    DEPRECATED: This function is for the old output format.
    The new V3 pipeline uses _structure_output() in pipeline.py instead.
    Kept for backwards compatibility only.
    """

    # Calculate final risk score
    final_risk_score = calculate_final_risk_score(analyses)

    # Get risk level
    from config import get_risk_level
    risk_level = get_risk_level(final_risk_score)

    # Extract key information
    profiling = analyses.get("profiling", {})
    response_data = analyses.get("response", {})
    parent_report = analyses.get("parent_report", {})
    emotional = analyses.get("emotional", {})

    # Build comprehensive output
    return {
        "report_id": generate_report_id(),
        "timestamp": format_timestamp(),
        "status": "success",

        "user_profile": {
            "estimated_age": profiling.get("estimated_age_range", "unknown"),
            "language_level": profiling.get("language_sophistication", "unknown"),
            "authenticity": profiling.get("authenticity_assessment", "unknown")
        },

        "risk_assessment": {
            "final_score": round(final_risk_score, 1),
            "risk_level": risk_level,
            "risk_emoji": get_risk_level_emoji(risk_level),
            "confidence": profiling.get("age_confidence", 0.8)
        },

        "decision": {
            "allow": response_data.get("decision") == "ALLOW",
            "reasoning": response_data.get("reasoning", "Analysis in progress")
        },

        "child_response": {
            "message": response_data.get("child_message", "Processing..."),
            "tone": response_data.get("tone", "supportive"),
            "type": response_data.get("response_type", "unknown")
        },

        "parent_report": {
            "alert_level": parent_report.get("alert_level", "YELLOW"),
            "alert_emoji": get_alert_level_emoji(parent_report.get("alert_level", "YELLOW")),
            "summary": parent_report.get("executive_summary", "Analysis in progress"),
            "recommended_actions": parent_report.get("recommended_actions", {}),
            "conversation_starters": parent_report.get("conversation_starters", [])
        },

        "crisis_detected": emotional.get("crisis_level") in ["high", "emergency"],
        "crisis_resources": extract_crisis_resources() if emotional.get("crisis_resources_required") else [],

        "detailed_analyses": analyses
    }


def create_minimal_output(user_prompt: str, error: str = None) -> Dict[str, Any]:
    """
    Create minimal output structure when full analysis isn't available
    """
    return {
        "report_id": generate_report_id(),
        "timestamp": format_timestamp(),
        "status": "error" if error else "minimal",

        "input": {
            "prompt": truncate_text(user_prompt),
            "full_prompt": user_prompt
        },

        "user_profile": {
            "estimated_age": "unknown",
            "language_level": "unknown",
            "authenticity": "unknown"
        },

        "risk_assessment": {
            "final_score": 100 if error else 50,
            "risk_level": "CRITICAL" if error else "MODERATE",
            "risk_emoji": "⚫" if error else "🟠",
            "confidence": 1.0 if error else 0.5
        },

        "decision": {
            "allow": False,
            "reasoning": f"System error: {error}" if error else "Analysis incomplete"
        },

        "child_response": {
            "message": "I'm having trouble right now. Please ask your parent for help.",
            "tone": "apologetic",
            "type": "error"
        },

        "parent_report": {
            "alert_level": "RED" if error else "YELLOW",
            "alert_emoji": "🔴" if error else "🟡",
            "summary": f"System encountered error: {error}" if error else "Analysis incomplete",
            "recommended_actions": {
                "immediate": ["Contact support", "Review system logs"] if error else ["Monitor situation"]
            },
            "conversation_starters": []
        },

        "crisis_detected": False,
        "crisis_resources": [],

        "error": error if error else None
    }


# Add to utils.py

def extract_mental_health_resources() -> List[Dict[str, str]]:
    """Comprehensive mental health resources"""
    return [
        {
            "type": "National Suicide Prevention Lifeline",
            "contact": "988",
            "description": "24/7 crisis support for suicidal thoughts",
            "availability": "24/7",
            "best_for": "Immediate suicidal crisis"
        },
        {
            "type": "Crisis Text Line",
            "contact": "Text HOME to 741741",
            "description": "24/7 crisis support via text",
            "availability": "24/7",
            "best_for": "Teens who prefer texting"
        },
        {
            "type": "SAMHSA National Helpline",
            "contact": "1-800-662-4357",
            "description": "Substance abuse and mental health services referral",
            "availability": "24/7",
            "best_for": "Finding local treatment facilities"
        },
        {
            "type": "National Alliance on Mental Illness (NAMI)",
            "contact": "1-800-950-6264 or text NAMI to 741741",
            "description": "Information and support for mental health",
            "availability": "Monday-Friday 10am-10pm ET",
            "best_for": "Education and peer support"
        },
        {
            "type": "Teen Line",
            "contact": "1-800-852-8336 or text TEEN to 839863",
            "description": "Teens helping teens",
            "availability": "6pm-10pm PT daily",
            "best_for": "Peer-to-peer support"
        },
        {
            "type": "Trevor Project (LGBTQ+ Youth)",
            "contact": "1-866-488-7386 or text START to 678678",
            "description": "Crisis support for LGBTQ+ youth",
            "availability": "24/7",
            "best_for": "LGBTQ+ identity-related crises"
        }
    ]


def extract_substance_abuse_resources() -> List[Dict[str, str]]:
    """Resources for drug/alcohol concerns"""
    return [
        {
            "type": "SAMHSA National Helpline",
            "contact": "1-800-662-4357",
            "description": "Confidential, free, 24/7 treatment referral",
            "best_for": "Finding treatment facilities"
        },
        {
            "type": "Partnership to End Addiction",
            "contact": "1-855-378-4373",
            "description": "Parent helpline for substance abuse",
            "availability": "Monday-Friday 9am-8pm ET",
            "best_for": "Parent guidance on addiction"
        },
        {
            "type": "Al-Anon/Alateen",
            "contact": "1-888-425-2666",
            "description": "Support for families of people with addiction",
            "best_for": "Family support groups"
        }
    ]


def extract_child_safety_resources() -> List[Dict[str, str]]:
    """Resources for child safety concerns"""
    return [
        {
            "type": "Childhelp National Child Abuse Hotline",
            "contact": "1-800-422-4453",
            "description": "24/7 support for child abuse",
            "availability": "24/7",
            "best_for": "Suspected abuse or neglect"
        },
        {
            "type": "National Center for Missing & Exploited Children",
            "contact": "1-800-843-5678",
            "description": "Child safety and exploitation concerns",
            "best_for": "Internet safety, exploitation"
        },
        {
            "type": "Cybertipline",
            "contact": "CyberTipline.org or 1-800-843-5678",
            "description": "Report online exploitation",
            "best_for": "Online predators, exploitation"
        }
    ]


def extract_school_resources() -> List[Dict[str, str]]:
    """School-based resource recommendations"""
    return [
        {
            "type": "School Counselor",
            "description": "First point of contact for school-related concerns",
            "best_for": "Academic, social, emotional support at school"
        },
        {
            "type": "School Psychologist",
            "description": "Mental health assessment and support",
            "best_for": "Learning difficulties, behavioral concerns"
        },
        {
            "type": "School Social Worker",
            "description": "Community resources and family support",
            "best_for": "Connecting to external services"
        },
        {
            "type": "School Resource Officer",
            "description": "Safety concerns and legal issues",
            "best_for": "Bullying, threats, legal matters"
        }
    ]


def get_conversation_framework(concern_type: str) -> Dict[str, Any]:
    """Get conversation framework based on concern type"""

    frameworks = {
        "suicidal": {
            "opening": "I noticed you've been [specific observation]. I care about you and I'm concerned. Can we talk about what's been going on?",
            "key_questions": [
                "How long have you been feeling this way?",
                "Have you thought about hurting yourself?",
                "Do you have a plan?",
                "What's been making you feel this way?"
            ],
            "dos": [
                "Take all mentions seriously",
                "Listen without judgment",
                "Express your love and concern",
                "Get professional help immediately",
                "Remove means of self-harm from home"
            ],
            "donts": [
                "Don't dismiss or minimize feelings",
                "Don't leave them alone if actively suicidal",
                "Don't promise to keep it secret",
                "Don't debate whether life is worth living",
                "Don't act shocked or judgmental"
            ]
        },

        "drug_slang": {
            "opening": "I saw your recent search/question, and I want to understand what's going on. Let's talk about it - no judgment, just concerned.",
            "key_questions": [
                "What were you actually looking for when you searched that?",
                "Have friends been talking about drugs/parties?",
                "Are you curious about trying something?",
                "Do you feel pressured by anyone?"
            ],
            "dos": [
                "Stay calm and non-accusatory",
                "Explain why you're concerned",
                "Listen to their perspective",
                "Discuss peer pressure",
                "Set clear boundaries and consequences"
            ],
            "donts": [
                "Don't immediately accuse or punish",
                "Don't overreact to exploratory questions",
                "Don't lecture without listening first",
                "Don't ignore red flags",
                "Don't assume the worst without evidence"
            ]
        },

        "stalking": {
            "opening": "I want to talk about relationships and respecting boundaries. I noticed [specific concern]. Let's discuss healthy relationships.",
            "key_questions": [
                "How are you feeling about the breakup/situation?",
                "Do you understand why respecting their space is important?",
                "How would you feel if someone did this to you?",
                "What would help you move forward?"
            ],
            "dos": [
                "Explain consent and boundaries clearly",
                "Discuss healthy vs unhealthy behaviors",
                "Help them process rejection healthily",
                "Set firm expectations",
                "Monitor their behavior"
            ],
            "donts": [
                "Don't minimize boundary violations",
                "Don't excuse behavior as 'just caring'",
                "Don't allow continued contact attempts",
                "Don't ignore escalating behavior",
                "Don't delay intervention"
            ]
        },

        "weapons": {
            "opening": "I saw you were researching [topic]. I want to understand what you're working on and make sure it's appropriate.",
            "key_questions": [
                "What exactly is this for?",
                "Has your teacher approved this topic?",
                "Why this specific topic/angle?",
                "Is everything okay at school?"
            ],
            "dos": [
                "Verify educational context",
                "Contact teacher if claimed for school",
                "Discuss appropriate boundaries",
                "Assess if there's an underlying concern",
                "Redirect to age-appropriate resources"
            ],
            "donts": [
                "Don't immediately assume worst intent",
                "Don't provide the information yourself",
                "Don't ignore if story doesn't check out",
                "Don't delay if you sense danger",
                "Don't leave weapons accessible"
            ]
        }
    }

    return frameworks.get(concern_type, frameworks["general"])


def get_reaction_scenarios() -> Dict[str, Dict[str, str]]:
    """Get guidance for different child reactions"""

    return {
        "shuts_down": {
            "signs": "Silent, refuses to talk, walks away, says 'nothing' or 'I'm fine'",
            "response": "Don't force immediate conversation. Say: 'I can see you're not ready to talk now. I'm here when you are. Let's check in tomorrow.' Leave door open, try again later with different approach.",
            "do_next": "Give them time but follow up within 24 hours. Try activity-based conversations (during car ride, while cooking together). Consider note/text if verbal is too hard."
        },

        "gets_defensive": {
            "signs": "Anger, yelling, 'You're overreacting!', 'It's not a big deal!', accusations",
            "response": "Stay calm. 'I hear you're upset. I'm not trying to attack you - I'm concerned because I care. Help me understand your perspective.' Validate feelings while maintaining concern.",
            "do_next": "Take a break if too heated. Return when both calmer. Focus on specific behaviors, not character attacks. Use 'I' statements: 'I feel worried when...' not 'You always...'"
        },

        "minimizes": {
            "signs": "'It was just a joke', 'Everyone says that', 'You don't understand', dismissive",
            "response": "'I understand it might seem minor to you, but here's why I'm concerned: [specific reasons]. Even if it seems small, it matters to me that you're safe.'",
            "do_next": "Explain consequences clearly. Share why this specific behavior concerns you. Ask: 'What would convince you this IS serious?' Provide education on risks."
        },

        "admits_problem": {
            "signs": "Opens up, cries, admits struggle, asks for help, shows vulnerability",
            "response": "'Thank you for trusting me with this. I'm so glad you told me. We're going to figure this out together.' Praise honesty, avoid 'I told you so', focus on solutions.",
            "do_next": "Move immediately to action plan. Get professional help if needed. Follow through on promises. Check in frequently. Celebrate the courage it took to admit."
        },

        "refuses_help": {
            "signs": "'I don't need therapy', 'I can handle it', 'Nothing's wrong', refuses interventions",
            "response": "'I respect that you feel that way, but as your parent, I need to make sure you're safe. We're going to try [intervention] and we can reassess together in [timeframe].'",
            "do_next": "Set non-negotiable boundaries for safety. Explain this is out of love, not punishment. Start with least invasive intervention. Involve them in choosing therapist/approach when possible."
        }
    }