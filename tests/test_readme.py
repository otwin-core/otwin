"""Run the actual public example, also from CI outside an editable checkout."""

import re
from pathlib import Path


def test_readme():
    readme = (Path(__file__).resolve().parents[1] / "README.md").read_text(
        encoding="utf-8"
    )
    (example,) = re.findall(r"^```python\n(.*?)^```", readme, re.M | re.S)
    ns = {}
    exec(compile(example, "README.md", "exec"), ns)
    run = ns["run"]
    assert f"Tower level: {run['tower.level'][-1]:.3f} m" in readme
    assert abs(run["tower.level"][-1] - 2.827) < 0.0005
    volume = 400 * run["reservoir.level"] + 300 * run["tower.level"]
    assert abs(volume - volume[0]).max() < 1e-6


if __name__ == "__main__":
    test_readme()
