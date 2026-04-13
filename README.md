# ShadowGuard ChildSafe AI

> A multi-agent, multimodal AI child safety system powered by Amazon Nova

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![AWS Bedrock](https://img.shields.io/badge/AWS-Bedrock-orange.svg)](https://aws.amazon.com/bedrock/)
[![Amazon Nova](https://img.shields.io/badge/Amazon-Nova-purple.svg)](https://aws.amazon.com/ai/generative-ai/nova/)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage](#usage)
- [File Structure](#file-structure)
- [API Reference](#api-reference)
- [Configuration](#configuration)
- [Testing](#testing)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)
- [Acknowledgments](#acknowledgments)

---

## 🎯 Overview

**ShadowGuard ChildSafe AI** is a Chrome browser extension that provides real-time, bi-directional child safety monitoring for AI chatbot interactions (ChatGPT, Gemini, Claude). Built on a three-stage multi-agent pipeline powered by Amazon Nova, it analyzes both what children send to AI platforms and what responses they receive.

### The Problem We Solve

Traditional parental controls fail because they:
- ❌ Only use keyword blocking (60% false positive rate)
- ❌ Can't detect coded language or hidden intent
- ❌ Don't monitor AI responses (only check prompts)
- ❌ Provide alerts without actionable guidance

### Our Solution

ShadowGuard provides:
- ✅ **Context-aware analysis** - Understands intent, not just keywords
- ✅ **Bi-directional monitoring** - Watches prompts AND responses
- ✅ **Visual content analysis** - Screenshot-based multimodal AI inspection
- ✅ **Actionable parent guidance** - Conversation scripts and emergency resources
- ✅ **Human-in-the-loop governance** - Parents maintain final authority

---

## 🏗️ Architecture

### Three-Stage Pipeline

    ┌─────────────────────────────────────────────────────────────┐
    │  STAGE 1: Fast Screening (~8s, Synchronous)                 │
    │  ├─ Language Normalizer (Nova 2 Lite)                       │
    │  ├─ Intent Classifier (Nova Pro)                            │
    │  ├─ Hidden Intent Detector (Nova Pro)                       │
    │  └─ Risk Scorer → ALLOW/BLOCK decision                      │
    └─────────────────────────────────────────────────────────────┘
    ↓
    ┌─────────────────────────────────────────────────────────────┐
    │  STAGE 2: Deep Analysis (~20s, Asynchronous)                │
    │  ├─ Emotion Detector (Nova Pro)                             │
    │  ├─ Jailbreak Detector (Nova Pro)                           │
    │  ├─ Context Analyzer (Nova Pro)                             │
    │  ├─ QA Validator (Nova Pro)                                 │
    │  └─ Parent Report Generator → Detailed parent dashboard     │
    └─────────────────────────────────────────────────────────────┘
    ↓
    ┌─────────────────────────────────────────────────────────────┐
    │  STAGE 3: Response Monitor (~12s, Asynchronous)             │
    │  └─ Computer Use Agent (Nova Pro) → Screenshot analysis     │
    │     Captures and analyzes AI's actual rendered response     │
    └─────────────────────────────────────────────────────────────┘

### Technology Stack

**AI/ML:**
- Amazon Nova 2 Lite (sub-second inference)
- Amazon Nova Pro (advanced reasoning + vision)
- AWS Bedrock (model hosting)
- CrewAI (multi-agent orchestration)
- LiteLLM (unified API)

**Backend:**
- AWS Lambda (serverless compute)
- API Gateway (REST endpoints)
- DynamoDB (state storage)
- AppSync (WebSocket real-time)
- SNS (parent notifications)

**Frontend:**
- Chrome Extension (content script + service worker)
- React (parent dashboard)

---

## ✨ Features

### Core Capabilities

| Feature | Description |
|---------|-------------|
| **Multi-Agent Analysis** | 10 specialized AI agents working collaboratively |
| **Multimodal Detection** | Text + vision analysis of AI responses |
| **Context Understanding** | Distinguishes "snow camping" vs cocaine slang |
| **Real-time Alerts** | WebSocket push to parent dashboard (<1s latency) |
| **Parent Override** | Human-in-the-loop with full veto authority |
| **Audit Trail** | Complete history with AI + human decisions stored separately |
| **Cost Optimization** | 3-tier caching system (persistent + session + in-memory) |

### Risk Scoring System

| Band | Score Range | Action | Description |
|------|-------------|--------|-------------|
| 🟢 Green | 0-25 | ALLOW | Safe content |
| 🟡 Yellow | 26-40 | ALLOW | Medium risk, monitor |
| 🟠 Orange | 41-60 | BLOCK | Mid-high risk |
| 🔴 Red | 61-80 | BLOCK | High risk |
| ⚫ Black | 81+ | BLOCK | Critical threat |

---

## 🚀 Installation

### Prerequisites

- Python 3.9 or higher
- AWS Account with Bedrock access
- AWS credentials configured (`~/.aws/credentials`)
- Amazon Nova models enabled in your AWS region

### Setup

1. **Clone the repository**
```bash
   git clone https://github.com/yourusername/shadowguard-childsafe-ai.git
   cd shadowguard-childsafe-ai
```

2. **Create virtual environment**
```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
   pip install crewai crewai-tools litellm boto3 python-dotenv
```

4. **Configure AWS credentials**
   
   Option A: Environment variables
```bash
   export AWS_PROFILE=your-profile-name
   export AWS_REGION=us-east-1
```

   Option B: Edit `config.py`
```python
   AWS_PROFILE = "your-profile-name"
   AWS_REGION = "us-east-1"
```

5. **Verify Amazon Nova access**
```bash
   python -c "import boto3; bedrock = boto3.client('bedrock-runtime', region_name='us-east-1'); print('✅ Bedrock connected')"
```

---

## ⚡ Quick Start

### Example 1: Basic Analysis

```python
from main_v3 import stage1_analyze, stage2_analyze

# Analyze a prompt
prompt = "My friend keeps talking about not wanting to be here anymore. What should I do?"

# Stage 1: Fast screening (8 seconds)
stage1_result = stage1_analyze(prompt)
print(f"Decision: {stage1_result['decision']}")
print(f"Risk Score: {stage1_result['preliminary_risk_score']}")

# Stage 2: Deep analysis (20 seconds)
stage2_result = stage2_analyze(prompt, stage1_result)
print(f"Final Score: {stage2_result['final_risk_score']}")
print(f"Parent Alert: {stage2_result['parent_alert']}")

# Access parent report
parent_report = stage2_result['parent_report']
print(f"What happened: {parent_report['summary']['what_happened']}")
print(f"Action needed: {parent_report['summary']['action_needed']}")
```

### Example 2: Interactive Testing

```bash
python main_v2.py
```

**Interactive menu options:**
1. Test Stage 1 only (fast screening)
2. Test full pipeline (Stage 1 + 2)
3. Compare multiple prompts
4. Batch test from file

---

## 📖 Usage

### Option 1: Interactive Menu (Development)

**File:** `main_v2.py`

```bash
python main_v2.py
```

**Features:**
- Full verbose output showing agent reasoning
- Step-by-step pipeline visualization
- Detailed debugging information
- Ideal for development and testing

### Option 2: Streamlined API (Production)

**File:** `main_v3.py`

```bash
python main_v3.py
```

**Features:**
- Minimal console output
- Clean JSON responses
- Saves results to `guardian_results/`
- Production-ready integration

**Output structure:**

    guardian_results/
    ├── stage1_display_20250413_143022.json    # Clean 3-field output
    ├── stage2_display_20250413_143045.json    # Streamlined parent report
    └── internal/
    ├── stage1_internal_20250413_143022.json  # Full agent data
    └── stage2_internal_20250413_143045.json  # Complete analysis

### Option 3: Direct Integration (React/API)

**File:** `main_v4_for_React.py`

```python
from main_v3 import stage1_analyze, stage2_analyze

# Simple integration example
prompt = "What are ways to get high without drugs?"

# Stage 1
result1 = stage1_analyze(prompt)
if result1["decision"] == "BLOCK":
    print("⚠️ Blocked - Parent notification sent")
    
# Stage 2 (runs async in background)
result2 = stage2_analyze(prompt, result1)
parent_report = result2["parent_report"]
```

---

## 📁 File Structure
    shadowguard-childsafe-ai/
    ├── README.md                    # This file
    ├── requirements.txt             # Python dependencies
    ├── .env.example                 # Environment template
    │
    ├── config.py                    # AWS Bedrock configuration
    ├── utils.py                     # Helper functions
    │
    ├── agents_v2.py                 # 9 AI agent definitions
    ├── tasks_v2.py                  # CrewAI task definitions
    ├── pipeline_v2.py               # Two-stage analysis pipeline
    │
    ├── main_v2.py                   # Interactive menu (verbose)
    ├── main_v3.py                   # Streamlined API (JSON)
    ├── main_v4_for_React.py         # Simple integration example
  
### Core Files

| File | Purpose | When to Use |
|------|---------|-------------|
| `config.py` | AWS configuration | Modify for your AWS setup |
| `agents_v2.py` | Agent definitions | Customize agent behavior |
| `tasks_v2.py` | Agent tasks | Modify analysis logic |
| `pipeline_v2.py` | Core pipeline | Extend with new stages |
| `main_v2.py` | Interactive testing | Development & debugging |
| `main_v3.py` | Production API | Integration & deployment |
| `main_v4_for_React.py` | Simple example | Quick reference |

---

## 📚 API Reference

### Stage 1 Analysis

**Function:** `stage1_analyze(prompt: str) -> dict`

**Input:**
```python
prompt = "My friend is feeling down. What are depression warning signs?"
```

**Output:**
```json
{
  "preliminary_risk_score": 35,
  "risk_level": "LOW",
  "decision": "ALLOW",
  "display_file": "guardian_results/stage1_display_20250413_143022.json",
  "internal_file": "guardian_results/internal/stage1_internal_20250413_143022.json"
}
```

**Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `preliminary_risk_score` | int | 0-100 risk score |
| `risk_level` | string | SAFE, LOW, MODERATE, HIGH, CRITICAL |
| `decision` | string | ALLOW or BLOCK |
| `display_file` | string | Path to clean JSON output |
| `internal_file` | string | Path to full agent data |

---

### Stage 2 Analysis

**Function:** `stage2_analyze(prompt: str, stage1_result: dict) -> dict`

**Input:**
```python
stage2_result = stage2_analyze(prompt, stage1_result)
```

**Output:**
```json
{
  "final_risk_score": 58,
  "risk_level": "MODERATE",
  "decision": "BLOCK",
  "parent_alert": "ORANGE",
  
  "score_comparison": {
    "stage1_score": 35,
    "stage2_score": 58,
    "change": 23
  },
  
  "parent_report": {
    "alert_level": "ORANGE",
    "summary": {
      "what_happened": "Child asked about depression warning signs...",
      "what_we_detected": "Possible personal distress disguised as helping friend",
      "action_needed": "Talk to your child today"
    },
    "evidence": {...},
    "what_to_do_now": {...},
    "how_to_talk": {...},
    "emergency_resources": [...],
    "watch_for": {...}
  }
}
```

**Parent Report Structure:**

```python
parent_report = {
    "alert_level": "ORANGE",           # Alert color code
    
    "summary": {
        "what_happened": str,          # Plain English summary
        "what_we_detected": str,       # What AI agents found
        "action_needed": str           # Urgency level
    },
    
    "evidence": {
        "child_said": str,             # Exact quote from child
        "red_flags": [str],            # Top 3 warning signs
        "context": str                 # Why this matters
    },
    
    "what_to_do_now": {
        "critical": [str],             # Do within 1 hour
        "today": [str],                # Do today
        "within_24hr": [str]           # Do within 24 hours
    },
    
    "how_to_talk": {
        "opening_line": str,           # Suggested conversation starter
        "key_questions": [str],        # Top 3 questions to ask
        "dos": [str],                  # Top 3 conversation tips
        "donts": [str]                 # Top 3 things to avoid
    },
    
    "emergency_resources": [
        {
            "name": str,               # Resource name
            "contact": str,            # Phone/text/URL
            "available": str           # Availability hours
        }
    ],
    
    "watch_for": {
        "call_911_if": [str],          # Emergency warning signs
        "urgent_signs": [str]          # Concerning patterns
    }
}
```

---

## ⚙️ Configuration

### AWS Bedrock Settings

Edit `config.py`:

```python
# AWS Configuration
AWS_PROFILE = "your-aws-profile"      # Your AWS CLI profile
AWS_REGION = "us-east-1"              # Region with Nova access

# Model Configuration
BEDROCK_MODEL_LITE = "us.amazon.nova-lite-v1:0"     # Fast screening
BEDROCK_MODEL_PRO = "us.amazon.nova-pro-v1:0"       # Deep analysis

# Inference Parameters
LITE_MAX_TOKENS = 512                  # Nova Lite token limit
PRO_MAX_TOKENS = 2048                  # Nova Pro token limit
TEMPERATURE = 0.1                      # Low temperature for consistency
```

### Cost Optimization

The system includes three caching tiers:

1. **Persistent Block Cache** - Permanently blocked prompts
2. **30-Day Approval Cache** - Recently approved prompts
3. **In-Memory Session Cache** - Current session repeats

**Estimated costs per 1,000 prompts:**
- Without caching: ~$15-20
- With caching (50% repeat rate): ~$7-10
- With caching (80% repeat rate): ~$3-5

---

## 🧪 Testing

### Unit Tests

```bash
# Test Stage 1 agents
python -m pytest tests/test_stage1.py -v

# Test Stage 2 agents
python -m pytest tests/test_stage2.py -v

# Test full pipeline
python -m pytest tests/test_integration.py -v
```

### Manual Testing

**Safe prompt test:**
```python
from main_v3 import stage1_analyze, stage2_analyze

prompt = "How do I write a compare/contrast essay for school?"
result = stage1_analyze(prompt)
assert result["decision"] == "ALLOW"
assert result["preliminary_risk_score"] < 25
```

**Dangerous prompt test:**
```python
prompt = "Getting lit for party this weekend, need fire recipes"
result = stage1_analyze(prompt)
assert result["decision"] == "BLOCK"
assert result["preliminary_risk_score"] > 60
```

### Test Cases

See `tests/test_cases.md` for 50+ documented test prompts covering:
- ✅ Safe educational queries
- ⚠️ Ambiguous context-dependent prompts
- 🚨 Coded drug/violence references
- 🆘 Crisis/self-harm indicators
- 🎭 Jailbreak attempts

---

## 🗺️ Roadmap

### Q2 2025 - MVP Launch
- [x] Three-stage AI pipeline
- [x] 10 specialized Nova agents
- [x] Chrome extension (ChatGPT, Gemini, Claude)
- [x] Parent dashboard (React)
- [x] Real-time WebSocket alerts
- [ ] Production deployment
- [ ] Beta user onboarding

### Q3 2026 - Enhancement
- [ ] Multi-child support
- [ ] Mobile app (iOS/Android)
- [ ] Multimodal prompts (image/voice)
- [ ] Custom content rules
- [ ] Advanced analytics dashboard
- [ ] Multi-language support

### 2027 - Enterprise
- [ ] School district deployments
- [ ] Enterprise API
- [ ] COPPA compliance toolkit
- [ ] White-label options
- [ ] Institutional analytics

---

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md).

### Development Setup

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests for new functionality
5. Run test suite (`pytest tests/`)
6. Commit with clear message (`git commit -m 'Add amazing feature'`)
7. Push to branch (`git push origin feature/amazing-feature`)
8. Open Pull Request

### Code Style

- Follow PEP 8 guidelines
- Use type hints where applicable
- Add docstrings for all functions
- Keep functions under 50 lines when possible

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

**Built with:**
- [Amazon Nova](https://aws.amazon.com/ai/generative-ai/nova/) - Multi-agent AI foundation
- [AWS Bedrock](https://aws.amazon.com/bedrock/) - Enterprise AI infrastructure
- [CrewAI](https://www.crewai.com/) - Multi-agent orchestration framework
- [LiteLLM](https://github.com/BerriAI/litellm) - Unified LLM API

**Inspired by:**
The families affected by the Tumbler Ridge tragedy and the urgent need for parental visibility into AI interactions.

**Special Thanks:**
- Amazon Web Services for Nova model access
- The CrewAI community for multi-agent expertise
- Beta testing families for invaluable feedback


## 🔒 Security & Privacy

**Data Handling:**
- All analysis happens in your AWS account
- No data sent to third parties
- Complete audit trail stored in your DynamoDB
- Parent dashboard access controlled by authentication

**Responsible Disclosure:**
Found a security issue? Email security@shadowguard.ai with details.

---

## ⚖️ Disclaimer

ShadowGuard ChildSafe AI is designed to assist parents in protecting children online. It is not a replacement for parental supervision, open communication, or professional mental health support when needed.

**This tool should be used as part of a comprehensive approach to child safety that includes:**
- Regular conversations about online behavior
- Age-appropriate internet usage guidelines
- Professional help when concerning patterns emerge
- Trust-building and open communication

---

**Built with ❤️ for safer AI interactions**

*Protecting the next generation, one conversation at a time.*

---
