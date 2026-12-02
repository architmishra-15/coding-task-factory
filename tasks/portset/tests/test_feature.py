import click
from click.testing import CliRunner

def invoke(raw):
    seen = []
    @click.command()
    @click.option("--setting", type=click.PortSet(), required=True)
    def command(setting):
        seen.append(setting)
    result = CliRunner().invoke(command, ["--setting", raw])
    return result, seen

def test_valid_0():
    result, seen = invoke('1,65535')
    assert result.exit_code == 0, result.output
    assert seen == [(1, 65535)]
    assert type(seen[0]) is tuple

def test_valid_1():
    result, seen = invoke('9,7-9,8')
    assert result.exit_code == 0, result.output
    assert seen == [(7, 8, 9)]
    assert type(seen[0]) is tuple

def test_valid_2():
    result, seen = invoke('2-2')
    assert result.exit_code == 0, result.output
    assert seen == [(2,)]
    assert type(seen[0]) is tuple

def test_invalid_0():
    result, seen = invoke('0')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen

def test_invalid_1():
    result, seen = invoke('65536')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen

def test_invalid_2():
    result, seen = invoke('4-2')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen

def test_invalid_3():
    result, seen = invoke('1,')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen

def test_invalid_4():
    result, seen = invoke('2, 3')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen
