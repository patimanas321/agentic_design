# Module 8.3: 🅿️ Smart Parking Agent System

---

## 🎯 Autonomous Parking Solutions

Smart parking systems use autonomous agents to solve the problem of finding, reserving, and managing parking. This demonstrates agents operating in a physical domain with real-world constraints.

---

## 🏗️ System Components

**Sensor Agents**: Monitor parking availability in real-time.

**Routing Agents**: Direct drivers to available spots, optimizing travel time and parking cost.

**Coordination Agents**: Manage traffic flow and prevent conflicts.

**Payment Agents**: Handle transactions and enforcement.

```python
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

# Smart parking system using MAF
class SmartParkingSystemMAF:
    def __init__(self):
        # Lot monitoring agent
        self.lot_monitor = AssistantAgent(
            name="LotMonitor",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Monitor parking lot occupancy. Track available spots and their characteristics."
        )
        
        # Routing agent
        self.router = AssistantAgent(
            name="RoutingAgent",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Route drivers to optimal parking spots based on location, cost, and preferences."
        )
        
        # Coordinator manages reservations
        self.coordinator = AssistantAgent(
            name="Coordinator",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Coordinate parking reservations and allocate spots."
        )
        
        # Payment agent
        self.payment_agent = AssistantAgent(
            name="PaymentAgent",
            llm_config={"model": "gpt-4", "api_key": "YOUR_API_KEY"},
            system_message="Calculate and process parking payments."
        )
    
    def handle_parking_request(self, driver_id: str, location: str, duration_hours: int):
        # Create multi-agent coordination system
        groupchat = GroupChat(
            agents=[self.lot_monitor, self.router, self.coordinator, self.payment_agent],
            messages=[],
            max_round=6,
        )
        
        manager = GroupChatManager(groupchat=groupchat, llm_config={"model": "gpt-4"})
        
        # Start parking coordination - all agents' chat_messages track process
        self.lot_monitor.initiate_chat(
            manager,
            message=f"Driver {driver_id} requesting parking in {location} for {duration_hours} hours.\n"
                   f"Find available spot, route driver, reserve, and setup payment."
        )
        
        return {
            "monitoring_history": self.lot_monitor.chat_messages,
            "routing_history": self.router.chat_messages,
            "coordination_history": self.coordinator.chat_messages,
            "payment_info": self.payment_agent.chat_messages[-1]['content'] if self.payment_agent.chat_messages else None
        }

# Example
parking_system = SmartParkingSystemMAF()
result = parking_system.handle_parking_request("driver_123", "downtown", 2)
```

---

## 🎯 Optimization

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

---

## 🎯 Coordination and Conflict Resolution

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

---

## 🔒 Real-World Constraints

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

---

## 🎯 Key Takeaways

✅ **Smart parking** demonstrates agents in physical/real-time domain

✅ **Multiple specialized agents** (monitoring, routing, coordination, payment)

✅ **Optimization** balances multiple objectives

✅ **Conflict resolution** handles competing demands

✅ **Real-world constraints** and regulations must be respected

✅ **Continuous monitoring** and enforcement ensures compliance

✅ **System benefits** all users through better utilization
