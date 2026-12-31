"""Signal conversion, feedback transitions and a compiled tank process."""

import math

import numpy as np
import pytest

import otwin
from otwin.components.hydraulic import Atmosphere, FlowSource, Tank, Valve
from otwin.control import PID, PIDState, Relay
from otwin.instrumentation import Sensor, Transmitter

tx = Transmitter(0, 10)


@pytest.mark.parametrize(
    "value,current,quality",
    [(-1, 4, "low"), (0, 4, "good"), (5, 12, "good"), (10, 20, "good"), (11, 20, "high")],
)
def test_span(value, current, quality):
    reading = tx.transmit(value)
    assert reading.current_ma == current
    assert reading.quality == quality
    assert reading.value == min(10, max(0, value))


@pytest.mark.parametrize("value", [-20, -1, 0, 10, 20])
def test_bipolar(value):
    r = Transmitter(-20, 20).transmit(value)
    assert r.value == pytest.approx(value)
    assert r.quality == "good"


def test_adc_and_faults():
    adc = Transmitter(0, 3, bits=2)
    assert adc.transmit(0.4).value == 0
    assert adc.transmit(1.7).value == 2
    assert adc.decode(21).quality == "high"
    assert adc.decode(0).quality == "low"
    for bad in (None, float("nan"), float("inf")):
        assert adc.decode(bad).quality == "missing"
        assert adc.transmit(bad).value is None


def test_response():
    sensor = Sensor(tx, time_constant=2, bias=0.1, drift=0.01, gain=2, noise_std=0.05)
    x, r = sensor.sample(2, time=2, previous=0, dt=2, noise=-1)
    assert x == pytest.approx(2 * (1 - math.exp(-1)))
    assert r.value == pytest.approx(2 * x + 0.07)
    y, r = sensor.sample(2, time=4, previous=x, dt=2, dropout=True)
    assert y == pytest.approx(2 * (1 - math.exp(-2)))
    assert r.quality == "missing"
    with pytest.raises(ValueError):
        sensor.sample(2, time=2)


@pytest.mark.parametrize(
    "make",
    [
        lambda: Transmitter(1, 1),
        lambda: Transmitter(1, 2, bits=0),
        lambda: Sensor(tx, time_constant=-1),
        lambda: Sensor(tx, noise_std=-1),
        lambda: Sensor(tx).sample(1, time=-1),
        lambda: PID(kp=1, derivative_time=-1),
        lambda: PID(kp=1, upper=0),
        lambda: Relay(2, 1),
        lambda: PIDState(float("nan")),
        lambda: PID(1).update(tx.transmit(1), target=1, dt=0),
    ],
)
def test_bad_configuration(make):
    with pytest.raises(ValueError):
        make()


def test_windup_and_reversal():
    c = PID(0, ki=0.4)
    state = None
    for _ in range(100):
        state = c.update(tx.transmit(0), target=1, dt=1, state=state)
    assert state.integral == state.command == 1
    state = c.update(tx.transmit(2), target=1, dt=1, state=state)
    assert state.command == pytest.approx(0.6)
    state = c.update(tx.transmit(10), target=1, dt=1, state=state)
    assert state.integral == state.command == 0


def test_filtered_derivative_ignores_setpoint_step():
    c = PID(0, kd=1, bias=5, upper=10, derivative_time=1)
    a = c.update(tx.transmit(1), target=1, dt=1)
    b = c.update(tx.transmit(1), target=6, dt=1, state=a)
    assert a.command == b.command == 5
    d = c.update(tx.transmit(3), target=6, dt=1, state=b)
    assert d.command == pytest.approx(4)
    assert c.update(tx.transmit(3), target=6, dt=1, state=d).command == pytest.approx(4.5)


@pytest.mark.parametrize("fault", [None, -1, 11])
def test_tracking(fault):
    c = PID(0.2, ki=0.05, kd=0.01)
    with pytest.raises(ValueError):
        c.update(tx.transmit(fault), target=5, dt=1)
    a = c.update(tx.transmit(fault), target=5, dt=1, fallback=0.25)
    b = c.update(tx.transmit(4), target=5, dt=1, state=a)
    assert b.command == a.command == 0.25
    d = c.update(tx.transmit(4), target=5, dt=1, state=b)
    assert d.command == pytest.approx(0.3)
    manual = c.update(tx.transmit(5), target=5, dt=1, state=d, manual=0.75)
    assert c.update(tx.transmit(6), target=5, dt=1, state=manual).command == 0.75


@pytest.mark.parametrize("direction", [True, False])
def test_hysteresis(direction):
    c = Relay(2, 8, on_high=direction)
    status = not direction
    for value, expected in [
        (5, not direction),
        (8, direction),
        (6, direction),
        (2, not direction),
    ]:
        status = c.update(tx.transmit(value), running=status)
        assert status == expected
    with pytest.raises(ValueError):
        c.update(tx.decode(None), running=status)
    assert not c.update(tx.decode(None), running=status, fallback=False)


@pytest.mark.parametrize("seed", [17, 31])
def test_noise_replay(seed):
    s = Sensor(tx, noise_std=0.1)

    def readings():
        rng = np.random.default_rng(seed)
        return [s.sample(5, time=t, noise=rng.normal())[1].value for t in range(10)]

    assert readings() == readings()
    assert len(set(readings())) == 10


def test_closed_loop(backend):
    tank = Tank(level=1.2, name="tank")
    outlet = Valve(opening=None, name="outlet")
    inlet, atm = FlowSource(name="feed"), Atmosphere()
    system = tank >> outlet >> atm
    system.connect(tank.port, inlet.a).connect(inlet.b, atm.port)
    model = otwin.compile(system, backend=backend)
    sensor = Sensor(Transmitter(0, 2, bits=16), time_constant=1)
    controller = PID(kp=-3, ki=-0.08, bias=0.4)
    state = model.initial_state()
    memory = lag = None
    dt = 1.0
    for k in range(400):
        level = model.outputs(state)["tank.level"]
        lag, reading = sensor.sample(
            level, time=state.time, previous=lag, dt=dt, dropout=150 <= k < 155
        )
        memory = controller.update(reading, target=1, dt=dt, state=memory, fallback=0.4)
        inputs = {"feed": 0.01 if k < 100 else 0.015, "outlet.opening": memory.command}
        state = model.step(state, inputs, dt=dt, solver="rk4")
        assert 0 <= memory.command <= 1
        if 150 <= k <= 155:
            assert memory.command == 0.4
        if k == 120:
            assert level > 1.02
    assert model.outputs(state)["tank.level"] == pytest.approx(1, abs=1e-4)
    expected = 0.015 / (0.006 * math.sqrt(2 * 9.81))
    assert memory.command == pytest.approx(expected, abs=1e-4)
