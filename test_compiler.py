import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent


def run(path):
    done = subprocess.run(
        [sys.executable, "main.py", str(path)], cwd=ROOT, capture_output=True, text=True, timeout=30
    )
    assert done.returncode == 0, done.stderr
    return done.stdout


def printed(output):
    return output.split("Output:")[1].split("Execution Finished.")[0].split()


@pytest.mark.parametrize(
    "program, expected",
    [("test1_basic.fin", ["175", "87.500000"]), ("test2_loops.fin", ["0", "1", "999", "3", "4"])],
)
def test_example_programs(program, expected):
    assert printed(run(program)) == expected


def test_undeclared_variable_is_reported():
    assert "Line 6: Variable 'c' not declared." in run("test3_error.fin")


def test_float_cannot_be_stored_in_int(tmp_path):
    source = tmp_path / "types.fin"
    source.write_text("int a = 1;\nfloat b = 2.5;\nint d = a + b;\n")
    output = run(source)
    assert "Semantic Error" in output
    assert "Output:" not in output
