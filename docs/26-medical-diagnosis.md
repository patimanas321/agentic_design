# Module 8.2: Multi-Agent Medical Diagnosis System

## Complex Medical Reasoning

Medical diagnosis requires reasoning across multiple specialties. A patient might present with symptoms that involve cardiology, neurology, and gastroenterology. A multi-agent system can coordinate specialists to reach accurate diagnosis.

## Specialist Agents

```python
class MedicalSpecialistAgent:
    def __init__(self, specialty, knowledge_base):
        self.specialty = specialty  # cardiology, neurology, etc.
        self.knowledge_base = knowledge_base
        self.reasoning_path = []
    
    def analyze_case(self, case_data):
        """Analyze case from specialist perspective"""
        
        # Symptoms presented
        symptoms = case_data["symptoms"]
        
        # Labs and imaging
        tests = case_data["tests"]
        
        # Reason within specialty
        analysis = self.reason_about_case(symptoms, tests)
        
        # Return differential diagnosis from specialist POV
        return {
            "specialty": self.specialty,
            "differential": analysis["differentials"],
            "confidence": analysis["confidence"],
            "reasoning": self.reasoning_path
        }
    
    def reason_about_case(self, symptoms, tests):
        """Specialist reasoning"""
        
        # Use decision trees, guidelines, knowledge base
        # Return ranked list of possibilities
        
        return {
            "differentials": ["diagnosis_A", "diagnosis_B", "diagnosis_C"],
            "confidence": [0.6, 0.3, 0.1]
        }

class MedicalDiagnosisSystem:
    def __init__(self):
        self.specialists = {
            "cardiology": MedicalSpecialistAgent("cardiology", cardio_kb),
            "neurology": MedicalSpecialistAgent("neurology", neuro_kb),
            "gastroenterology": MedicalSpecialistAgent("gastroenterology", gastro_kb),
            "primary_care": GeneralistAgent(),
        }
        self.coordinator = DiagnosisCoordinator()
    
    def diagnose(self, case):
        """Coordinate specialist analysis"""
        
        # Present case to all specialists
        specialist_analyses = {}
        
        for specialty, agent in self.specialists.items():
            analysis = agent.analyze_case(case)
            specialist_analyses[specialty] = analysis
        
        # Coordinate to find consensus
        diagnosis = self.coordinator.find_consensus(specialist_analyses)
        
        return diagnosis
```

## Consensus Building

```python
class DiagnosisCoordinator:
    def find_consensus(self, specialist_analyses):
        """Find diagnosis that explains all specialists' findings"""
        
        # Collect all possibilities
        all_diagnoses = set()
        for analysis in specialist_analyses.values():
            all_diagnoses.update(analysis["differential"])
        
        # Score each diagnosis
        scores = {}
        
        for diagnosis in all_diagnoses:
            # How well does this explain findings from each specialty?
            explanation_quality = []
            
            for specialty, analysis in specialist_analyses.items():
                if diagnosis in analysis["differential"]:
                    # Specialist considers this plausible
                    idx = analysis["differential"].index(diagnosis)
                    confidence = analysis["confidence"][idx]
                    explanation_quality.append(confidence)
                else:
                    # Specialist doesn't think this fits
                    explanation_quality.append(0.1)
            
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

## Safety Mechanisms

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

## Continuous Improvement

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

## Key Takeaways

- Multi-agent coordination handles complex reasoning across domains
- Specialist agents provide focused expertise
- Coordinator finds consensus across specialist opinions
- Safety mechanisms ensure high-confidence or escalation
- Continuous learning from outcomes improves future diagnoses
- Transparent reasoning enables clinician review and override

## See Also

- Module 1.4: Orchestration Patterns - Coordination strategies
- Module 3.2: Multi-Agent Systems - System design
- Module 2: Building Trustworthy Agents - Safety and oversight
