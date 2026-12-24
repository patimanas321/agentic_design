# Module 5: Smart Parking Exercise

## Learning Objectives
- Understand real-world applications of agentic systems in IoT/Smart City contexts
- Design and implement a parking management agent system
- Apply agent patterns to handle vehicle detection, space allocation, and pricing
- Implement multi-agent coordination for parking lot optimization
- Evaluate system performance metrics

## Table of Contents
1. [Smart Parking Problem Definition](#smart-parking-problem-definition)
2. [System Architecture](#system-architecture)
3. [Agent Design](#agent-design)
4. [Implementation Details](#implementation-details)
5. [Performance Metrics](#performance-metrics)
6. [Key Takeaways](#key-takeaways)

## Smart Parking Problem Definition

### Challenge Statement
Design an intelligent parking management system that:
- Detects available parking spaces in real-time
- Guides drivers to optimal parking spots
- Dynamically adjusts pricing based on demand
- Optimizes utilization rates
- Reduces search time for drivers

### Real-World Context
Smart parking systems solve several urban challenges:
- **Congestion**: 30% of urban traffic is vehicles searching for parking
- **Pollution**: Emissions from circling for parking spots
- **Time Waste**: Average driver spends 15+ minutes finding parking
- **Resource Inefficiency**: Underutilized parking facilities

## System Architecture

### High-Level Design
```
┌─────────────────────────────────────────────────────┐
│          Smart Parking System                       │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ┌──────────────┐  ┌──────────────┐               │
│  │ Detection    │  │ Driver Agent │               │
│  │ Agent        │  │ Interface    │               │
│  └──────────────┘  └──────────────┘               │
│       ▲                   │                        │
│       │ Updates           │ Requests               │
│       │                   ▼                        │
│  ┌────────────────────────────────┐               │
│  │  Parking Lot Manager Agent     │               │
│  │  - Space allocation            │               │
│  │  - Dynamic pricing             │               │
│  │  - Optimization                │               │
│  └────────────────────────────────┘               │
│       │                   ▲                        │
│       │ Space updates     │ State                  │
│       ▼                   │                        │
│  ┌────────────────────────────────┐               │
│  │  Parking Lot State Database    │               │
│  │  - Space availability          │               │
│  │  - Occupancy history           │               │
│  │  - Pricing info                │               │
│  └────────────────────────────────┘               │
│                                                     │
└─────────────────────────────────────────────────────┘
```

## Agent Design

### 1. Detection Agent
**Responsibilities:**
- Monitor parking space occupancy via sensors/cameras
- Update space availability in real-time
- Detect vehicle arrivals and departures
- Predict space availability patterns

**Key Methods:**
```python
class DetectionAgent:
    def __init__(self):
        self.parking_lot_id = ""
        self.sensor_data = {}
        
    def detect_space_status(self, space_id):
        """Determine if space is occupied or empty"""
        pass
        
    def broadcast_updates(self, lot_state):
        """Send updates to management agent"""
        pass
        
    def predict_availability(self, hour, day):
        """Predict space availability patterns"""
        pass
```

### 2. Driver Interface Agent
**Responsibilities:**
- Receive parking requests from drivers
- Recommend optimal parking spaces
- Provide navigation instructions
- Handle payment processing
- Track reservation status

**Key Methods:**
```python
class DriverInterfaceAgent:
    def __init__(self):
        self.driver_id = ""
        self.current_location = None
        
    def request_parking(self, lot_id, duration):
        """Request parking space"""
        pass
        
    def receive_recommendation(self, space_info):
        """Get recommended parking spot"""
        pass
        
    def process_payment(self, amount):
        """Handle parking payment"""
        pass
```

### 3. Parking Lot Manager Agent (Core)
**Responsibilities:**
- Manage overall lot state and space allocation
- Optimize space allocation using constraints
- Adjust dynamic pricing based on demand
- Coordinate with detection and driver agents
- Maintain occupancy statistics

**Key Methods:**
```python
class ParkingLotManagerAgent:
    def __init__(self, lot_id, total_spaces):
        self.lot_id = lot_id
        self.total_spaces = total_spaces
        self.occupied_spaces = {}
        self.space_pricing = {}
        
    def allocate_space(self, driver_id, duration, preferences):
        """Allocate optimal parking space"""
        pass
        
    def calculate_price(self, space_location, demand_level, duration):
        """Calculate dynamic pricing"""
        pass
        
    def optimize_lot_utilization(self):
        """Maximize space utilization"""
        pass
        
    def handle_space_update(self, space_id, status):
        """Process sensor updates"""
        pass
```

## Implementation Details

### Space Allocation Algorithm
```python
def allocate_space(driver_id, lot_config, available_spaces, driver_prefs):
    """
    Allocate optimal parking space using multi-criteria optimization
    
    Factors:
    1. Distance to destination (minimize)
    2. Price (minimize or acceptable)
    3. Space characteristics (covered, charging, accessible)
    4. Predicted duration accuracy
    """
    
    # Score each available space
    scored_spaces = []
    for space in available_spaces:
        score = (
            0.4 * normalize_distance(space['distance']) +
            0.3 * normalize_price(space['price']) +
            0.2 * normalize_convenience(space['features']) +
            0.1 * normalize_safety(space['security_rating'])
        )
        scored_spaces.append((space, score))
    
    # Sort by score and assign best match
    best_space = sorted(scored_spaces, key=lambda x: x[1])[0]
    return best_space[0]
```

### Dynamic Pricing Model
```python
def calculate_dynamic_price(base_price, occupancy_rate, peak_hours, demand_factor):
    """
    Calculate price based on demand signals
    
    Pricing Formula:
    Price = Base × (1 + occupancy_multiplier) × (1 + peak_multiplier) × demand_factor
    """
    
    if occupancy_rate < 0.5:
        occupancy_multiplier = -0.3  # Discount for low occupancy
    elif occupancy_rate < 0.8:
        occupancy_multiplier = 0.0   # Normal pricing
    else:
        occupancy_multiplier = 0.5 + (occupancy_rate - 0.8) * 2.5  # Premium pricing
    
    peak_multiplier = 1.5 if peak_hours else 0.0
    
    final_price = base_price * (1 + occupancy_multiplier) * (1 + peak_multiplier) * demand_factor
    return max(final_price, base_price * 0.5)  # Floor at 50% of base
```

### Message Flow Example
```
Driver arrives → DriverInterfaceAgent.request_parking()
                 ↓
         ParkingLotManagerAgent.allocate_space()
                 ↓
         Query available_spaces + constraints
                 ↓
         Calculate prices and scores
                 ↓
         Return recommended space
                 ↓
         DriverInterfaceAgent.receive_recommendation()
                 ↓
         Driver navigates to space
                 ↓
         DetectionAgent detects occupancy change
                 ↓
         ParkingLotManagerAgent.handle_space_update()
                 ↓
         Payment processed
                 ↓
         Space marked as reserved
```

## Performance Metrics

### Key Performance Indicators (KPIs)

#### 1. Efficiency Metrics
- **Average Search Time**: Time driver spends searching (Target: < 5 min)
- **Space Utilization Rate**: % of spaces occupied (Target: 85%)
- **System Response Time**: Time from request to recommendation (Target: < 2 sec)

#### 2. User Experience Metrics
- **Driver Satisfaction Score**: User ratings (Target: > 4.5/5)
- **Recommendation Acceptance Rate**: % of recommended spaces taken (Target: > 80%)
- **Average Walking Distance**: Distance from parking to destination (Target: < 300m)

#### 3. Revenue Metrics
- **Revenue per Space**: Average daily revenue (Track)
- **Peak Hour Premium Effectiveness**: Price elasticity (Target: 20% increase)
- **Dynamic Pricing Optimization**: % increase vs. fixed pricing (Target: 15-20%)

#### 4. System Metrics
- **Detection Accuracy**: % of correctly detected spaces (Target: > 98%)
- **System Availability**: Uptime % (Target: > 99.9%)
- **Agent Response Latency**: P95 response time (Target: < 1 sec)

### Evaluation Framework

```python
def evaluate_system_performance(day_data):
    """Calculate daily performance metrics"""
    
    metrics = {
        'avg_search_time': calculate_avg_search_time(day_data),
        'utilization_rate': calculate_utilization(day_data),
        'revenue': calculate_total_revenue(day_data),
        'driver_satisfaction': calculate_satisfaction(day_data),
        'detection_accuracy': calculate_detection_accuracy(day_data),
        'response_latency_p95': calculate_p95_latency(day_data),
    }
    
    return metrics
```

## Key Takeaways

### Design Patterns Applied
1. **Multi-Agent Coordination**: Detection, Interface, and Manager agents working together
2. **Constraint Satisfaction**: Space allocation as optimization problem
3. **Dynamic Configuration**: Prices and policies adapt to demand
4. **Real-time Updates**: Event-driven architecture for sensor data
5. **Hierarchical Control**: Manager agent coordinates multiple specialized agents

### Scalability Considerations
- **Distributed Detection**: Multiple agents per large lot
- **Hierarchical Management**: Zone managers coordinating with lot manager
- **Caching Strategy**: Predict future availability patterns
- **Load Balancing**: Distribute recommendations across lots

### Real-World Challenges Addressed
✓ Sensor reliability and failure handling
✓ False occupancy detection (shadows, etc.)
✓ Price wars and competition with other lots
✓ Peak hour surge handling
✓ Dynamic driver preferences and behavior

### Extension Opportunities
- Integration with autonomous vehicle systems
- EV charging station management
- Handicap space compliance automation
- Predictive pricing based on events/weather
- Integration with public transportation

---

**Module 5 Complete** | Smart Parking Exercise demonstrates practical agent coordination in real-world IoT scenarios.
