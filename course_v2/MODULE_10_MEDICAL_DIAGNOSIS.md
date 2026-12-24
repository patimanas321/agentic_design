# Module 10: AI Hospital Medical Diagnosis

## Learning Objectives
- Understand medical diagnosis as an agentic task
- Implement diagnostic decision-making systems
- Design multi-stage diagnostic pipelines
- Handle medical data and evidence chains
- Build trustworthy diagnostic agents
- Evaluate medical AI systems responsibly

## Table of Contents
1. [Medical Diagnosis Challenge](#medical-diagnosis-challenge)
2. [Clinical Reasoning Patterns](#clinical-reasoning-patterns)
3. [Diagnostic Agent Architecture](#diagnostic-agent-architecture)
4. [Evidence Analysis](#evidence-analysis)
5. [Differential Diagnosis](#differential-diagnosis)
6. [Implementation Framework](#implementation-framework)
7. [Validation and Safety](#validation-and-safety)
8. [Key Takeaways](#key-takeaways)

## Medical Diagnosis Challenge

### Problem Definition
Medical diagnosis requires:
- **Data Integration**: Symptoms, labs, imaging, history
- **Domain Knowledge**: Medical terminology and relationships
- **Uncertainty Handling**: Multiple possible diagnoses with probabilities
- **Explainability**: Doctors need to understand reasoning
- **Safety**: High cost of errors, legal/ethical requirements
- **Context**: Patient history, environmental factors, comorbidities

### Real-World Example Flow
```
Patient Presentation
    │
    ├─ Chief Complaint: "Chest pain"
    ├─ Vital Signs: HR 92, BP 140/90, O2 98%
    ├─ History: Previous MI, smoker, diabetic
    └─ Exam: Reproducible with palpation
    
    ▼
Diagnostic Agent Processing
    │
    ├─ Differential Generation
    │  ├─ Acute Coronary Syndrome (ACS) - HIGH PRIORITY
    │  ├─ Musculoskeletal pain
    │  ├─ Gastroesophageal Reflux (GERD)
    │  └─ Pulmonary Embolism
    │
    ├─ Evidence Gathering
    │  ├─ Order ECG
    │  ├─ Check troponin levels
    │  └─ Get chest X-ray
    │
    ├─ Analysis & Reasoning
    │  ├─ ECG: Normal (reduces ACS likelihood)
    │  ├─ Troponin: Negative (reduces ACS)
    │  ├─ Palpation reproducibility (suggests MSK)
    │  └─ Update probabilities
    │
    └─ Final Assessment
       └─ Likely musculoskeletal; rule out serious pathology
```

## Clinical Reasoning Patterns

### Pattern 1: Rule-In / Rule-Out
```python
class RuleInRuleOut:
    """Classic diagnostic approach"""
    
    async def analyze(self, patient_data: Dict) -> Dict:
        """
        For each differential:
        1. Rule-in criteria: What MUST be present?
        2. Rule-out criteria: What MUST NOT be present?
        3. Test value: Which test best discriminates?
        """
        
        differentials = [
            {
                'diagnosis': 'Acute Coronary Syndrome',
                'rule_in': [
                    'Chest pain radiating to arm',
                    'ST elevation on ECG',
                    'Elevated troponin'
                ],
                'rule_out': [
                    'Pain completely reproducible',
                    'Normal ECG at high-risk time',
                    'Normal troponin x2 (high-sensitivity)'
                ],
                'best_test': 'High-sensitivity troponin',
                'negative_likelihood_ratio': 0.01  # Very powerful if negative
            },
            {
                'diagnosis': 'Musculoskeletal Pain',
                'rule_in': [
                    'Pain reproducible with palpation',
                    'Movement-related onset',
                    'Localized to chest wall'
                ],
                'rule_out': [
                    'Systemic symptoms',
                    'Cardiac risk factors present'
                ],
                'best_test': 'Reproducibility on exam'
            }
        ]
        
        # Assess each differential
        results = []
        for diff in differentials:
            likelihood = await self.assess_likelihood(
                patient_data,
                diff
            )
            results.append({
                'diagnosis': diff['diagnosis'],
                'likelihood': likelihood,
                'next_test': diff['best_test']
            })
            
        return sorted(results, key=lambda x: x['likelihood'], reverse=True)
```

### Pattern 2: Bayesian Reasoning
```python
class BayesianDiagnostics:
    """Statistical approach to diagnosis"""
    
    def calculate_post_test_probability(
        self,
        pre_test_prob: float,
        sensitivity: float,
        specificity: float,
        test_result: str  # 'positive' or 'negative'
    ) -> float:
        """
        Update probability based on test result using Bayes' theorem
        
        P(D|T) = P(T|D) × P(D) / P(T)
        
        where:
        - P(D|T) = post-test probability (what we want)
        - P(T|D) = test sensitivity (if disease present)
        - P(D) = pre-test probability
        - P(T) = overall test positive rate
        """
        
        if test_result == 'positive':
            # Positive Likelihood Ratio = Sensitivity / (1 - Specificity)
            likelihood_ratio = sensitivity / (1 - specificity)
        else:
            # Negative Likelihood Ratio = (1 - Sensitivity) / Specificity
            likelihood_ratio = (1 - sensitivity) / specificity
            
        # Convert probability to odds
        pre_odds = pre_test_prob / (1 - pre_test_prob)
        
        # Apply likelihood ratio
        post_odds = pre_odds * likelihood_ratio
        
        # Convert back to probability
        post_prob = post_odds / (1 + post_odds)
        
        return post_prob
```

### Pattern 3: Pattern Recognition
```python
class PatternRecognition:
    """Learn and recognize diagnostic patterns"""
    
    async def identify_syndromes(self, patient_data: Dict) -> List[str]:
        """
        Recognize patterns that suggest specific diagnoses
        
        Example patterns:
        - Triad: Chest pain + dyspnea + hypotension → Pulmonary embolism alert
        - Tetrad: Fever + rigors + jaundice + RUQ pain → Cholangitis
        """
        
        recognized_patterns = []
        
        # Check for critical patterns
        if self._has_pe_pattern(patient_data):
            recognized_patterns.append('Pulmonary Embolism - HIGH RISK')
            
        if self._has_sepsis_pattern(patient_data):
            recognized_patterns.append('Sepsis - CRITICAL')
            
        if self._has_stroke_pattern(patient_data):
            recognized_patterns.append('Acute Stroke - TIME CRITICAL')
            
        return recognized_patterns
        
    def _has_pe_pattern(self, data: Dict) -> bool:
        """Detect PE triad/risk factors"""
        return (
            'dyspnea' in data.get('symptoms', []) and
            'chest_pain' in data.get('symptoms', []) and
            (data.get('tachycardia') or data.get('hypotension')) and
            any(rf in data.get('risk_factors', []) for rf in
                ['immobility', 'surgery', 'malignancy'])
        )
```

## Diagnostic Agent Architecture

### System Design
```
┌───────────────────────────────────────────────────────────┐
│          AI Diagnostic Agent System                        │
├───────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  Input Processing                                   │  │
│  │  - Patient demographics                             │  │
│  │  - Chief complaint                                  │  │
│  │  - Vital signs                                      │  │
│  │  - Exam findings                                    │  │
│  │  - Lab/imaging results                              │  │
│  └──────────────────┬──────────────────────────────────┘  │
│                     │                                      │
│                     ▼                                      │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  Differential Generator                             │  │
│  │  - Initial broad differential                       │  │
│  │  - Prioritize by severity                           │  │
│  │  - Identify life-threatening conditions             │  │
│  └──────────────────┬──────────────────────────────────┘  │
│                     │                                      │
│                     ▼                                      │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  Evidence Analyzer                                  │  │
│  │  - Rule-in/rule-out each diagnosis                  │  │
│  │  - Calculate likelihoods                            │  │
│  │  - Identify supporting/contradicting evidence       │  │
│  └──────────────────┬──────────────────────────────────┘  │
│                     │                                      │
│                     ▼                                      │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  Test Recommender                                   │  │
│  │  - Which test best discriminates?                   │  │
│  │  - What's the diagnostic value?                     │  │
│  │  - Cost-benefit analysis                            │  │
│  └──────────────────┬──────────────────────────────────┘  │
│                     │                                      │
│                     ▼                                      │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  Decision Support                                   │  │
│  │  - Suggest treatment plan                           │  │
│  │  - Flag urgent interventions                        │  │
│  │  - Provide evidence references                      │  │
│  │  - Explain reasoning chain                          │  │
│  └──────────────────┬──────────────────────────────────┘  │
│                     │                                      │
│                     ▼                                      │
│  ┌─────────────────────────────────────────────────────┐  │
│  │  Output Presentation                                │  │
│  │  - Differential diagnosis ranking                   │  │
│  │  - Confidence levels                                │  │
│  │  - Recommended next steps                           │  │
│  │  - Clinical reasoning explanation                   │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                             │
└───────────────────────────────────────────────────────────┘
```

## Evidence Analysis

### Structured Evidence Representation

```python
class MedicalEvidence:
    """Represent and analyze medical evidence"""
    
    def __init__(self):
        self.findings = []
        self.labs = {}
        self.imaging = []
        self.patient_factors = {}
        
    def add_finding(self, finding: str, severity: str, timing: str):
        """Add clinical finding"""
        self.findings.append({
            'finding': finding,
            'severity': severity,  # mild, moderate, severe
            'timing': timing,       # acute, subacute, chronic
            'timestamp': datetime.now()
        })
        
    def add_lab_result(self, test_name: str, value: float, unit: str, reference_range: tuple):
        """Add laboratory result"""
        is_abnormal = not (reference_range[0] <= value <= reference_range[1])
        
        self.labs[test_name] = {
            'value': value,
            'unit': unit,
            'abnormal': is_abnormal,
            'reference_range': reference_range
        }
        
    def assess_evidence_for_diagnosis(self, diagnosis: str) -> Dict:
        """
        Score how well evidence supports diagnosis
        
        Returns: {
            'supporting': [evidence items],
            'contradicting': [evidence items],
            'neutral': [evidence items],
            'score': float (-1 to 1)
        }
        """
        
        diagnostic_criteria = self.get_criteria(diagnosis)
        
        assessment = {
            'supporting': [],
            'contradicting': [],
            'neutral': [],
            'score': 0.0
        }
        
        # Check findings
        for finding in self.findings:
            if finding['finding'] in diagnostic_criteria['features']:
                assessment['supporting'].append(finding)
            elif finding['finding'] in diagnostic_criteria['against']:
                assessment['contradicting'].append(finding)
                
        # Calculate score
        support = len(assessment['supporting'])
        against = len(assessment['contradicting'])
        
        if support + against > 0:
            assessment['score'] = (support - against) / (support + against)
            
        return assessment
```

### Diagnostic Value Calculation

```python
def calculate_diagnostic_value(test_name: str, diagnosis: str):
    """
    How much does this test help?
    Based on sensitivity, specificity, pre-test probability
    """
    
    test_params = {
        'ECG': {
            'sensitivity': 0.90,      # Detects 90% of STEMIs
            'specificity': 0.95,      # Correctly excludes 95% of non-MIs
            'cost': 10,
            'time': 2  # minutes
        },
        'High-Sensitivity Troponin': {
            'sensitivity': 0.99,      # Detects 99% of MIs
            'specificity': 0.95,
            'cost': 50,
            'time': 30
        },
        'Chest X-ray': {
            'sensitivity': 0.60,      # Only 60% sensitive for PE
            'specificity': 0.90,
            'cost': 150,
            'time': 15
        }
    }
    
    params = test_params[test_name]
    
    # Positive likelihood ratio = Sens / (1 - Spec)
    positive_lr = params['sensitivity'] / (1 - params['specificity'])
    
    # Negative likelihood ratio = (1 - Sens) / Spec
    negative_lr = (1 - params['sensitivity']) / params['specificity']
    
    # Diagnostic value: how much it changes probability
    # Higher LR+ = stronger evidence when positive
    # Lower LR- = stronger evidence when negative
    
    diagnostic_value = {
        'positive_lr': positive_lr,
        'negative_lr': negative_lr,
        'cost_per_diagnostic_value': params['cost'] / max(positive_lr, 1/negative_lr),
        'recommended': negative_lr < 0.1  # Very powerful if negative
    }
    
    return diagnostic_value
```

## Differential Diagnosis

### Generating and Ranking Differentials

```python
class DifferentialDiagnosisGenerator:
    """Generate ranked list of possible diagnoses"""
    
    async def generate(self, chief_complaint: str, patient_data: Dict) -> List[Dict]:
        """
        Generate differential diagnosis
        
        Steps:
        1. Broad differential by chief complaint
        2. Filter by patient factors (age, comorbidities)
        3. Prioritize by severity (life-threatening first)
        4. Calculate pre-test probabilities
        """
        
        # Step 1: Chief complaint differential
        base_differentials = self.get_chief_complaint_differentials(chief_complaint)
        
        # Step 2: Filter by patient factors
        filtered = []
        for diff in base_differentials:
            if self._fits_patient_profile(diff, patient_data):
                filtered.append(diff)
                
        # Step 3: Prioritize by severity
        filtered.sort(key=lambda x: self._severity_score(x), reverse=True)
        
        # Step 4: Calculate pre-test probabilities
        ranked_differentials = []
        for diff in filtered[:10]:  # Top 10
            pre_test_prob = self._estimate_pretest_probability(diff, patient_data)
            
            ranked_differentials.append({
                'diagnosis': diff['name'],
                'icd_code': diff['icd_code'],
                'severity': diff['severity'],
                'pre_test_prob': pre_test_prob,
                'typical_presentation': diff['presentation'],
                'tests_to_order': diff['diagnostic_tests']
            })
            
        return ranked_differentials
        
    def _severity_score(self, diagnosis: Dict) -> float:
        """Higher score for life-threatening diagnoses"""
        severity_map = {
            'critical': 100,
            'emergent': 50,
            'urgent': 10,
            'routine': 1
        }
        return severity_map.get(diagnosis['severity'], 1)
        
    def _fits_patient_profile(self, diagnosis: Dict, patient_data: Dict) -> bool:
        """Check if diagnosis fits patient's age, comorbidities, etc."""
        
        age = patient_data.get('age')
        comorbidities = patient_data.get('comorbidities', [])
        
        # Age filter
        if diagnosis.get('age_range'):
            min_age, max_age = diagnosis['age_range']
            if not (min_age <= age <= max_age):
                return False
                
        # Risk factor filter
        required_factors = diagnosis.get('risk_factors', [])
        if required_factors:
            has_factor = any(rf in comorbidities for rf in required_factors)
            if not has_factor:
                return False
                
        return True
```

## Implementation Framework

### Core Diagnostic Loop

```python
class DiagnosticAgent:
    """Main diagnostic reasoning agent"""
    
    async def diagnose(
        self,
        patient_data: Dict,
        max_iterations: int = 5
    ) -> Dict:
        """
        Diagnostic reasoning loop
        """
        
        iteration = 0
        diagnosis_history = []
        
        while iteration < max_iterations:
            # Step 1: Generate differentials
            differentials = await self.diff_generator.generate(
                patient_data.get('chief_complaint'),
                patient_data
            )
            
            # Step 2: Analyze evidence for top differentials
            for diff in differentials[:3]:  # Focus on top 3
                evidence = self.evidence_analyzer.assess_evidence_for_diagnosis(
                    diff['diagnosis']
                )
                diff['evidence_score'] = evidence['score']
                diff['supporting_findings'] = evidence['supporting']
                
            # Step 3: Determine next best test
            if iteration < max_iterations - 1:
                next_test = self.select_next_test(differentials, patient_data)
                
                if next_test:
                    # Simulate/request test result
                    result = await self.order_test(next_test)
                    patient_data['lab_results'] = result
                    
                    # Update differentials based on result
                    differentials = await self.update_differentials(
                        differentials,
                        next_test,
                        result
                    )
            
            diagnosis_history.append({
                'iteration': iteration,
                'differentials': differentials,
                'next_test': next_test if iteration < max_iterations - 1 else None
            })
            
            # Step 4: Check if confident enough
            top_diagnosis = differentials[0]
            if top_diagnosis['confidence'] > 0.8:  # 80% confident
                break
                
            iteration += 1
            
        # Final assessment
        return self.format_assessment(
            differentials,
            diagnosis_history,
            patient_data
        )
        
    def select_next_test(self, differentials: List[Dict], patient_data: Dict) -> str:
        """
        Select test that best discriminates between top differentials
        """
        
        top_diffs = differentials[:3]
        
        # Find test that has highest LR+ for one and highest LR- for others
        best_test = None
        best_score = 0
        
        for test in self.available_tests:
            score = 0
            
            for diff in top_diffs:
                # Positive if test supports this diagnosis
                lr = calculate_lr(test, diff['diagnosis'])
                score += lr
                
            if score > best_score:
                best_score = score
                best_test = test
                
        return best_test
```

## Validation and Safety

### Safety Considerations

```python
class SafetyValidator:
    """Ensure diagnostic safety"""
    
    async def validate_recommendation(self, recommendation: Dict) -> Dict:
        """
        Check recommendation for safety issues
        """
        
        issues = []
        
        # Check 1: Life-threatening condition missed?
        if not self._covers_critical_diagnoses(recommendation):
            issues.append({
                'severity': 'critical',
                'issue': 'Did not rule out serious conditions',
                'examples': ['Myocardial infarction', 'Pulmonary embolism']
            })
            
        # Check 2: Drug interactions?
        if self._has_interactions(recommendation['treatment']):
            issues.append({
                'severity': 'high',
                'issue': 'Potential drug interactions',
                'details': self._get_interaction_details(recommendation)
            })
            
        # Check 3: Contraindications?
        if self._has_contraindications(recommendation, patient_data):
            issues.append({
                'severity': 'high',
                'issue': 'Contraindicated for this patient'
            })
            
        return {
            'is_safe': len(issues) == 0,
            'issues': issues,
            'confidence': recommendation.get('confidence', 0.0)
        }
        
    def _covers_critical_diagnoses(self, recommendation: Dict) -> bool:
        """Did we adequately rule out serious conditions?"""
        
        critical_diagnoses = [
            'Acute Coronary Syndrome',
            'Pulmonary Embolism',
            'Acute Stroke',
            'Sepsis'
        ]
        
        ruled_out = []
        for diagnosis in critical_diagnoses:
            # Check if this diagnosis appears in differential
            # and has strong evidence against it
            if self._adequately_ruled_out(diagnosis, recommendation):
                ruled_out.append(diagnosis)
                
        # Must adequately rule out critical conditions
        return len(ruled_out) == len(critical_diagnoses)
```

## Key Takeaways

### Design Principles
✓ **Safety First**: Always rule out life-threatening conditions
✓ **Explanation Required**: Doctors need to understand reasoning
✓ **Probabilistic**: Express uncertainty, not false certainty
✓ **Evidence-Based**: Ground in medical literature and data
✓ **Iterative**: Refine diagnosis with new evidence

### Clinical Decision Support Approach
1. Generate broad differential
2. Use high-value tests to discriminate
3. Update probabilities with Bayes' theorem
4. Identify red flags that change management
5. Provide evidence-based recommendations

### Critical Limitations
⚠ AI supplements, not replaces, clinician judgment
⚠ Requires domain expertise to implement safely
⚠ Training data biases affect performance
⚠ Rare diseases underrepresented
⚠ Medico-legal considerations

### Validation Metrics
- Sensitivity: Catch true cases
- Specificity: Avoid false alarms
- Negative Predictive Value: Safety of ruling out
- Calibration: Confidence matches actual accuracy

---

**Module 10 Complete** | AI Hospital demonstrates medical diagnosis as a complex agentic reasoning task requiring safety, transparency, and evidence-based decision making.
