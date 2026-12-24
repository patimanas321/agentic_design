# Module 8.2: 🏥 Multi-Agent Medical Diagnosis System

---

## 🎯 Complex Medical Reasoning

Medical diagnosis requires reasoning across multiple specialties. A patient might present with symptoms that involve cardiology, neurology, and gastroenterology. A multi-agent system can coordinate specialists to reach accurate diagnosis.

---

## 🎯 Specialist Agents

---

```python
import asyncio
from typing import Dict, Any, List
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class MedicalDiagnosisSystemMAF:
    """Medical multi-specialist diagnosis system using MAF."""
    
    def __init__(self) -> None:
        # Specialist agents for different domains
        self.cardiologist = Agent(
            client=OpenAIChatClient(),
            name="Cardiologist",
            instructions="You are a cardiology specialist. Analyze cases from a cardiac perspective.",
        )
        
        self.neurologist = Agent(
            client=OpenAIChatClient(),
            name="Neurologist",
            instructions="You are a neurology specialist. Analyze cases for neurological conditions.",
        )
        
        self.gastroenterologist = Agent(
            client=OpenAIChatClient(),
            name="Gastroenterologist",
            instructions="You are a GI specialist. Analyze cases from gastrointestinal perspective.",
        )
        
        self.coordinator = Agent(
            client=OpenAIChatClient(),
            name="DiagnosisCoordinator",
            instructions="Coordinate specialist analyses and find consensus diagnosis.",
        )
    
    async def diagnose(self, case_data: str) -> Dict[str, Any]:
        """Coordinate specialists for diagnosis."""
        # Analyze from cardiology perspective
        cardio_analysis = await self.cardiologist.chat(
            f"Case: {case_data}\nProvide cardiology perspective and differential diagnoses."
        )
        
        # Analyze from neurology perspective
        neuro_analysis = await self.neurologist.chat(
            f"Case: {case_data}\nProvide neurology perspective and differential diagnoses."
        )
        
        # Analyze from gastroenterology perspective
        gastro_analysis = await self.gastroenterologist.chat(
            f"Case: {case_data}\nProvide gastroenterology perspective and differential diagnoses."
        )
        
        # Coordinator finds consensus
        consensus_diagnosis = await self.coordinator.chat(
            f"Cardiology: {cardio_analysis}\n\n"
            f"Neurology: {neuro_analysis}\n\n"
            f"Gastroenterology: {gastro_analysis}\n\n"
            "Find consensus diagnosis that explains all findings."
        )
        
        return {
            "case": case_data,
            "cardiology": cardio_analysis,
            "neurology": neuro_analysis,
            "gastroenterology": gastro_analysis,
            "consensus_diagnosis": consensus_diagnosis
        }

async def main() -> None:
    # Example
    system = MedicalDiagnosisSystemMAF()
    result = await system.diagnose("Patient: 45yo, chest pain, shortness of breath, elevated troponin")
    print(f"Diagnosis: {result['consensus_diagnosis']}")

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🚀 Consensus Building

```python
import asyncio
from typing import Dict, Any, List
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class DiagnosisCoordinator:
    """Find consensus diagnosis from specialist analyses."""
    
    def __init__(self) -> None:
        self.coordinator = Agent(
            client=OpenAIChatClient(),
            name="Coordinator",
            instructions="Synthesize specialist analyses into consensus diagnosis.",
        )
    
    async def find_consensus(self, specialist_analyses: Dict[str, str]) -> str:
        """Find diagnosis that explains all specialists' findings."""
        
        analysis_text = "\n\n".join([
            f"{specialty}: {analysis}"
            for specialty, analysis in specialist_analyses.items()
        ])
        
        consensus = await self.coordinator.chat(
            f"Specialist analyses:\n{analysis_text}\n\n"
            "Find the diagnosis that best explains all specialist findings."
            # Overall score: how many specialists agree?
            scores[diagnosis] = sum(explanation_quality) / len(explanation_quality)
        
        # Rank by score
        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        
        return {
            "primary_diagnosis": ranked[0][0],
            "confidence": ranked[0][1],
            "differential": [d for d, _ in ranked[:3]],
            "reasoning": self.explain_decision(specialist_analyses, ranked[0][0])
        }
    
    def explain_decision(self, analyses, chosen_diagnosis):
        """Explain why this diagnosis was chosen"""
        
        explanation = {}
        
        for specialty, analysis in analyses.items():
            if chosen_diagnosis in analysis["differential"]:
                position = analysis["differential"].index(chosen_diagnosis)
                explanation[specialty] = f"Ranked #{position+1} by {specialty}"
            else:
                explanation[specialty] = f"Unlikely according to {specialty}"
        
        return explanation
```

---

## 🔒 Safety Mechanisms

Medical diagnosis has high stakes. Systems need safety guardrails:

```python
class MedicalSafetyManager:
    def __init__(self):
        self.min_confidence_for_action = 0.7
        self.dangerous_diagnoses = ["MI", "stroke", "sepsis"]  # Urgent cases
    
    def check_diagnosis_safety(self, diagnosis, confidence):
        """Ensure diagnosis is safe to act on"""
        
        # Is confidence high enough?
        if confidence < self.min_confidence_for_action:
            return "ESCALATE_TO_HUMAN"
        
        # Is this a dangerous diagnosis requiring immediate action?
        if diagnosis["primary"] in self.dangerous_diagnoses:
            return "URGENT_ALERT_CLINICIAN"
        
        # Is this contradicted by important findings?
        if self.contradicts_critical_finding(diagnosis):
            return "CONTRADICTS_FINDING_REVIEW"
        
        return "ACCEPTABLE"
    
    def contradicts_critical_finding(self, diagnosis):
        """Check for red flags"""
        
        # Example: diagnosis says no cardiac involvement
        # but EKG is abnormal
        
        return False  # Placeholder
```

---

## 🎯 Continuous Improvement

```python
class DiagnosisLearner:
    def __init__(self, coordinator):
        self.coordinator = coordinator
        self.case_outcomes = []
    
    def record_outcome(self, predicted_diagnosis, actual_diagnosis, case):
        """Learn from each case"""
        
        self.case_outcomes.append({
            "predicted": predicted_diagnosis,
            "actual": actual_diagnosis,
            "case": case
        })
        
        if predicted_diagnosis != actual_diagnosis:
            # Learn from error
            self.learn_from_error(case, predicted_diagnosis, actual_diagnosis)
    
    def learn_from_error(self, case, predicted, actual):
        """Update system based on misdiagnosis"""
        
        # What symptoms should have pointed to actual diagnosis?
        # Update specialist knowledge bases
        
        # Retrain with this case
        for agent in self.coordinator.specialists.values():
            agent.learn_case(case, actual)
```

---

## 🎯 Key Takeaways

✅ **Multi-agent coordination** handles complex reasoning across domains

✅ **Specialist agents** provide focused expertise

✅ **Coordinator finds consensus** across specialist opinions

✅ **Safety mechanisms** ensure high-confidence or escalation

✅ **Continuous learning** from outcomes improves future diagnoses

✅ **Transparent reasoning** enables clinician review and override
