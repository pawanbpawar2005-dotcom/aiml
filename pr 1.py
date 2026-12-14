from dataclasses import dataclass


@dataclass
class RoomState:
    temp_c: float
    occupied: bool
    lux: float
    hvac: str = "idle"
    lights: str = "off"

    def sense(self) -> tuple[float, bool, float]:
        return (self.temp_c, self.occupied, self.lux)


class SmartHomeAgent:
    def __init__(self, target_temp: float = 22.0, lux_threshold: float = 150.0, grace_steps: int = 1):
        self.target_temp = target_temp
        self.lux_threshold = lux_threshold
        self.grace_steps = grace_steps
        self._empty_steps = 0

    def step(self, reading: tuple[float, bool, float]) -> tuple[str, str]:
        temp_c, occupied, lux = reading

        # Safety guardrails regardless of occupancy
        if temp_c < 10.0:
            return ("heat", "on" if lux < self.lux_threshold else "off")
        if temp_c > 35.0:
            return ("cool", "off")

        self._empty_steps = 0 if occupied else self._empty_steps + 1

        # Eco mode after grace period of vacancy
        if not occupied and self._empty_steps > self.grace_steps:
            return ("eco", "off")

        if temp_c < self.target_temp - 1.0:
            hvac = "heat"
        elif temp_c > self.target_temp + 1.0:
            hvac = "cool"
        else:
            hvac = "idle"

        lights = "on" if lux < self.lux_threshold else "off"
        return (hvac, lights)


def simulate(room: RoomState, agent: SmartHomeAgent, timeline: list[tuple[float, bool, float]]) -> None:
    for tick, (temp, occ, lux) in enumerate(timeline, start=1):
        room.temp_c, room.occupied, room.lux = temp, occ, lux
        room.hvac, room.lights = agent.step(room.sense())
        print(
            f"tick={tick} | temp={temp:4.1f}C occ={str(occ):5s} lux={lux:5.1f} "
            f"-> hvac={room.hvac:4s} lights={room.lights}"
        )


if __name__ == "__main__":
    room = RoomState(temp_c=20.0, occupied=True, lux=120.0)
    agent = SmartHomeAgent(grace_steps=1)
    timeline = [
        (18.5, True, 80.0),    # Cold + dark + occupied -> heat, lights on
        (22.0, False, 80.0),   # Steps out (grace tick 1) -> keeps comfort/lights
        (22.0, False, 80.0),   # Still empty (grace tick 2) -> eco, lights off
        (36.5, False, 400.0),  # Extreme heat safety override -> cool, lights off
    ]
    simulate(room, agent, timeline)
