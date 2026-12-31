# Sampled instrumentation and control

A tank starts at 1.2 m. A PI loop adjusts a discharge valve to maintain
1 m. At 100 s the feed rises from 10 to 15 L/s. The transmitter loses
five samples starting at 150 s. A simulated operator has specified a
40% valve command during that outage.

```python
import otwin
from otwin.components.hydraulic import Atmosphere, FlowSource, Tank, Valve
from otwin.instrumentation import Sensor, Transmitter
from otwin.control import PID

tank = Tank(level=1.2, name="tank")
outlet = Valve(opening=None, name="outlet")
inlet, atm = FlowSource(name="feed"), Atmosphere()
system = tank >> outlet >> atm
system.connect(tank.port, inlet.a).connect(inlet.b, atm.port)
model = otwin.compile(system)
sensor = Sensor(Transmitter(0, 2, bits=16), time_constant=1)
controller = PID(kp=-3, ki=-0.08, bias=0.4)
state = model.initial_state()
memory = lag = None
dt = 1.0
for k in range(400):
    level = model.outputs(state)["tank.level"]
    lag, reading = sensor.sample(level, time=state.time, previous=lag, dt=dt,
                                 dropout=150 <= k < 155)
    memory = controller.update(reading, target=1, dt=dt, state=memory, fallback=0.4)
    inputs = {"feed": 0.01 if k < 100 else 0.015, "outlet.opening": memory.command}
    state = model.step(state, inputs, dt=dt, solver="rk4")
assert abs(model.outputs(state)["tank.level"] - 1) < 0.001
```

The Python loop samples at the start of each interval and holds the
command during the plant step. Carry the lag and controller memory
separately from plant state. Reset all three for independent runs. The
same code runs on the NumPy and Rust plant backends.

## Measurement

The sensor initializes at the first process value. For later samples
the lag uses the exact exponential response to a held input. The output
is gain times lagged value plus bias, linear drift since calibration
and scaled noise. Use a seeded NumPy generator and pass one standard
normal draw as `noise` at each step when noise is enabled. Dropout
continues to update lag. No sensor draws from global random state.

The transmitter clips to 4–20 mA. With ADC bits specified, the decoded
value uses the nearest of 2^bits codes including both endpoints. Raw
current is recorded before quantization. Transmit retains a simulated
overrange flag that cannot be recovered from clipped current alone.
Decoding an external current outside 4–20 mA always marks it invalid.

## Operating strategy

The parallel PID uses error = target minus measurement. Negative gains
open the outlet when level rises. Gain units are output per input for
kp, that ratio per second for ki, and that ratio times seconds for kd.
The derivative acts on measurement, filtered by backward Euler. The
integral increments only into available actuator range. Use ki = kd = 0
for P, or kd = 0 for PI. For manual operation pass `manual` on each scan.
PI and PID with integral action track the forced command on the first
valid automatic scan. P and PD resume immediately.

For two-position operation retain the previous relay command inside
the hysteresis band. This example starts a fill pump below the low limit.

```python
from otwin.control import Relay

fill = Relay(low=0.8, high=1.2, on_high=False)
running = False
for level in (0.7, 1.0, 1.3):
    running = fill.update(sensor.transmitter.transmit(level), running=running)
assert not running
```

An invalid reading requires an explicit fallback or manual override.
The example fallback is specific to this simulated experiment. These
laws do not write to plant hardware or implement protective interlocks.
