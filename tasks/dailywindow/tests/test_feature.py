import click
from click.testing import CliRunner

def invoke(raw):
    seen = []
    @click.command()
    @click.option("--setting", type=click.DailyWindow(), required=True)
    def command(setting):
        seen.append(setting)
    result = CliRunner().invoke(command, ["--setting", raw])
    return result, seen

def test_valid_0():
    result, seen = invoke('23:45-00:15')
    assert result.exit_code == 0, result.output
    assert seen == [(1425, 30)]
    assert type(seen[0]) is tuple

def test_valid_1():
    result, seen = invoke('00:00-23:59')
    assert result.exit_code == 0, result.output
    assert seen == [(0, 1439)]
    assert type(seen[0]) is tuple

def test_valid_2():
    result, seen = invoke('09:00-10:00')
    assert result.exit_code == 0, result.output
    assert seen == [(540, 60)]
    assert type(seen[0]) is tuple

def test_invalid_0():
    result, seen = invoke('24:00-01:00')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen

def test_invalid_1():
    result, seen = invoke('09:60-10:00')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen

def test_invalid_2():
    result, seen = invoke('10:00-10:00')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen

def test_invalid_3():
    result, seen = invoke('9:00-10:00')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen
