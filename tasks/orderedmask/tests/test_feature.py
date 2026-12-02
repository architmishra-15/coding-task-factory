import click
from click.testing import CliRunner

def invoke(raw):
    seen = []
    @click.command()
    @click.option("--setting", type=click.OrderedMask(), required=True)
    def command(setting):
        seen.append(setting)
    result = CliRunner().invoke(command, ["--setting", raw])
    return result, seen

def test_valid_0():
    result, seen = invoke('+read,-read,+write')
    assert result.exit_code == 0, result.output
    assert seen == [frozenset({'write'})]
    assert type(seen[0]) is frozenset

def test_valid_1():
    result, seen = invoke('-x,+x')
    assert result.exit_code == 0, result.output
    assert seen == [frozenset({'x'})]
    assert type(seen[0]) is frozenset

def test_valid_2():
    result, seen = invoke('-gone')
    assert result.exit_code == 0, result.output
    assert seen == [frozenset()]
    assert type(seen[0]) is frozenset

def test_invalid_0():
    result, seen = invoke('read')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen

def test_invalid_1():
    result, seen = invoke('+A')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen

def test_invalid_2():
    result, seen = invoke('+x,')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen

def test_invalid_3():
    result, seen = invoke('+')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen

def test_invalid_4():
    result, seen = invoke(' +read')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen
