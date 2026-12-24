# Module 8.3: Smart Parking Agent System

## Autonomous Parking Solutions

Smart parking systems use autonomous agents to solve the problem of finding, reserving, and managing parking. This demonstrates agents operating in a physical domain with real-world constraints.

## System Components

**Sensor Agents**: Monitor parking availability in real-time.

**Routing Agents**: Direct drivers to available spots, optimizing travel time and parking cost.

**Coordination Agents**: Manage traffic flow and prevent conflicts.

**Payment Agents**: Handle transactions and enforcement.

```python
class ParkingSystem:
    def __init__(self):
        self.lot_monitor = LotMonitoringAgent()
        self.router = RoutingAgent()
        self.coordinator = CoordinationAgent()
        self.payment = PaymentAgent()
    
    def handle_parking_request(self, driver_id, location, duration):
        """Coordinate parking for driver"""
        
        # 1. Find available spots
        available = self.lot_monitor.find_available_spots(location)
        
        if not available:
            return self.handle_no_spots(driver_id)
        
        # 2. Route to best spot
        best_spot = self.router.select_best_spot(
            driver_id,
            available,
            optimize_for="time" or "cost"
        )
        
        # 3. Reserve
        reservation = self.coordinator.reserve_spot(best_spot, driver_id, duration)
        
        # 4. Guide driver
        route = self.router.generate_route(driver_id, best_spot)
        
        # 5. Setup payment
        payment_plan = self.payment.create_plan(best_spot, duration)
        
        return {
            "spot": best_spot,
            "route": route,
            "cost": payment_plan,
            "reservation": reservation
        }

class LotMonitoringAgent:
    def __init__(self):
        self.sensors = {}  # Camera and occupancy sensors
        self.lot_state = {}
    
    def monitor_lot(self):
        """Continuously monitor parking availability"""
        
        while True:
            # Update from sensors
            for sensor_id, sensor in self.sensors.items():
                spot_id = sensor.spot_id
                occupied = sensor.is_occupied()
                
                self.lot_state[spot_id] = {
                    "occupied": occupied,
                    "last_checked": time.time()
                }
            
            # Publish state
            self.publish_lot_state()
            
            time.sleep(5)  # Update every 5 seconds
    
    def find_available_spots(self, location):
        """Find open spots in area"""
        
        available = []
        for spot_id, state in self.lot_state.items():
            if spot_id.startswith(location) and not state["occupied"]:
                available.append(spot_id)
        
        return available
```

## Optimization

Parking systems optimize for different objectives:

```python
class RoutingAgent:
    def select_best_spot(self, driver_id, available_spots, optimize_for="time"):
        """Select spot based on objectives"""
        
        driver_location = get_driver_location(driver_id)
        
        if optimize_for == "time":
            # Pick closest
            distances = [calculate_distance(driver_location, spot) 
                        for spot in available_spots]
            best_idx = distances.index(min(distances))
            return available_spots[best_idx]
        
        elif optimize_for == "cost":
            # Pick cheapest
            costs = [get_spot_cost(spot) for spot in available_spots]
            best_idx = costs.index(min(costs))
            return available_spots[best_idx]
        
        elif optimize_for == "balanced":
            # Balance time and cost
            scores = []
            for spot in available_spots:
                distance = calculate_distance(driver_location, spot)
                cost = get_spot_cost(spot)
                score = distance * 0.5 + cost * 0.5
                scores.append(score)
            
            best_idx = scores.index(min(scores))
            return available_spots[best_idx]
```

## Coordination and Conflict Resolution

```python
class CoordinationAgent:
    def __init__(self):
        self.reservations = {}  # spot_id -> (driver_id, end_time)
        self.pending_reservations = {}  # (driver_id, spot_id) -> time
    
    def reserve_spot(self, spot_id, driver_id, duration):
        """Reserve spot, handle conflicts"""
        
        # Check if spot is still available
        if spot_id in self.reservations:
            # Someone got here first
            # Offer alternative
            alternative = self.find_alternative_spot(driver_id)
            
            if alternative:
                return self.reserve_spot(alternative, driver_id, duration)
            else:
                return None  # No spots available
        
        # Reserve
        end_time = time.time() + duration
        self.reservations[spot_id] = (driver_id, end_time)
        
        return {
            "spot": spot_id,
            "driver": driver_id,
            "end_time": end_time,
            "confirmation": str(uuid.uuid4())
        }
    
    def enforce_reservation(self):
        """Check for violations"""
        
        for spot_id, (driver_id, end_time) in list(self.reservations.items()):
            if time.time() > end_time:
                # Time expired
                # Check if still there
                if is_still_occupied(spot_id):
                    # Issue penalty
                    self.issue_penalty(driver_id, spot_id)
                else:
                    # Clean up
                    del self.reservations[spot_id]
```

## Real-World Constraints

```python
class RealWorldConstraints:
    def apply_constraints(self, parking_plan):
        """Apply real-world rules to plan"""
        
        constraints = [
            self.check_accessible_spots(),
            self.check_time_restrictions(),
            self.check_fire_lanes(),
            self.check_compact_vs_regular()
        ]
        
        for constraint in constraints:
            parking_plan = constraint(parking_plan)
        
        return parking_plan
    
    def check_accessible_spots(self):
        """Ensure ADA compliance"""
        
        def filter_accessible(parking_plan):
            if parking_plan.get("driver_disability"):
                # Must be accessible spot
                spot = parking_plan["spot"]
                if not is_accessible_spot(spot):
                    return None  # Invalid plan
            
            return parking_plan
        
        return filter_accessible
    
    def check_fire_lanes(self):
        """Never park in fire lanes"""
        
        def filter_fire_lanes(parking_plan):
            spot = parking_plan["spot"]
            if is_fire_lane(spot):
                return None
            return parking_plan
        
        return filter_fire_lanes
```

## Key Takeaways

- Smart parking demonstrates agents in physical/real-time domain
- Multiple specialized agents (monitoring, routing, coordination, payment)
- Optimization balances multiple objectives
- Conflict resolution handles competing demands
- Real-world constraints and regulations must be respected
- Continuous monitoring and enforcement ensures compliance
- System benefits all users through better utilization

## See Also

- Module 1.4: Orchestration Patterns - Coordination
- Module 3.2: Multi-Agent Systems - System design
- Module 1.5: Design Strategies - Real-world considerations
