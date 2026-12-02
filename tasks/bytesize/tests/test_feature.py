import click
from click.testing import CliRunner

def invoke(raw):
    seen = []
    @click.command()
    @click.option("--setting", type=click.ByteSize(), required=True)
    def command(setting):
        seen.append(setting)
    result = CliRunner().invoke(command, ["--setting", raw])
    return result, seen

def test_valid_0():
    result, seen = invoke('0B')
    assert result.exit_code == 0, result.output
    assert seen == [0]
    assert type(seen[0]) is int

def test_valid_1():
    result, seen = invoke('2KiB')
    assert result.exit_code == 0, result.output
    assert seen == [2048]
    assert type(seen[0]) is int

def test_valid_2():
    result, seen = invoke('3MiB')
    assert result.exit_code == 0, result.output
    assert seen == [3145728]
    assert type(seen[0]) is int

def test_invalid_0():
    result, seen = invoke('4')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen

def test_invalid_1():
    result, seen = invoke('-1B')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen

def test_invalid_2():
    result, seen = invoke('1.5MiB')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen

def test_invalid_3():
    result, seen = invoke(' 1B')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen

def test_invalid_4():
    result, seen = invoke('2KB')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen
