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

---

```python
import asyncio
from typing import Dict, Any
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class SmartParkingSystemMAF:
    """Smart parking system using MAF."""
    
    def __init__(self) -> None:
        # Lot monitoring agent
        self.lot_monitor = Agent(
            client=OpenAIChatClient(),
            name="LotMonitor",
            instructions="Monitor parking lot occupancy. Track available spots and their characteristics.",
        )
        
        # Routing agent
        self.router = Agent(
            client=OpenAIChatClient(),
            name="RoutingAgent",
            instructions="Route drivers to optimal parking spots based on location, cost, and preferences.",
        )
        
        # Coordinator manages reservations
        self.coordinator = Agent(
            client=OpenAIChatClient(),
            name="Coordinator",
            instructions="Coordinate parking reservations and allocate spots.",
        )
        
        # Payment agent
        self.payment_agent = Agent(
            client=OpenAIChatClient(),
            name="PaymentAgent",
            instructions="Calculate and process parking payments.",
        )
    
    async def handle_parking_request(self, driver_id: str, location: str, duration_hours: int) -> Dict[str, Any]:
        """Handle parking request through multi-agent coordination."""
        # Monitor lot availability
        availability = await self.lot_monitor.chat(
            f"Check parking availability in {location} for {duration_hours} hours"
        )
        
        # Route driver to best spot
        routing = await self.router.chat(
            f"Driver {driver_id} needs parking. Available spots: {availability}\n"
            "Recommend best route and spot."
        )
        
        # Coordinate reservation
        reservation = await self.coordinator.chat(
            f"Driver {driver_id} selected: {routing}\nMake reservation and confirm."
        )
        
        # Calculate and process payment
        payment = await self.payment_agent.chat(
            f"Duration: {duration_hours} hours\nLocation: {location}\n"
            "Calculate parking fees and process payment."
        )
        
        return {
            "driver_id": driver_id,
            "availability": availability,
            "routing": routing,
            "reservation": reservation,
            "payment": payment
        }

async def main() -> None:
    # Example
    parking_system = SmartParkingSystemMAF()
    result = await parking_system.handle_parking_request("driver_123", "downtown", 2)
    print(f"Reservation: {result['reservation']}")
    print(f"Payment: {result['payment']}")

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🎯 Optimization

Parking systems optimize for different objectives:

```python
import asyncio
from typing import Dict, Any, List
from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

class RoutingAgent:
    """Smart routing for parking spot selection."""
    
    def __init__(self) -> None:
        self.router = Agent(
            client=OpenAIChatClient(),
            name="Router",
            instructions="Optimize parking routes based on objectives.",
        )
    
    async def select_best_spot(self, driver_id: str, available_spots: List[Dict], 
                               optimize_for: str = "time") -> Dict[str, Any]:
        """Select spot based on optimization objectives."""
        
        spots_description = "\n".join([f"Spot {s['id']}: {s['distance']}m away, ${s['cost']}/hr" 
                                       for s in available_spots])
        
        if optimize_for == "time":
            response = await self.router.chat(
                f"Available spots:\n{spots_description}\n"
                "Driver wants shortest travel time. Which spot?"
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
