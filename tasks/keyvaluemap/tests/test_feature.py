import click
from click.testing import CliRunner

def invoke(raw):
    seen = []
    @click.command()
    @click.option("--setting", type=click.KeyValueMap(), required=True)
    def command(setting):
        seen.append(setting)
    result = CliRunner().invoke(command, ["--setting", raw])
    return result, seen

def test_valid_0():
    result, seen = invoke('a=,B_2=x')
    assert result.exit_code == 0, result.output
    assert seen == [{'a': '', 'B_2': 'x'}]
    assert type(seen[0]) is dict

def test_valid_1():
    result, seen = invoke('k=a=b')
    assert result.exit_code == 0, result.output
    assert seen == [{'k': 'a=b'}]
    assert type(seen[0]) is dict

def test_valid_2():
    result, seen = invoke('k= a ')
    assert result.exit_code == 0, result.output
    assert seen == [{'k': ' a '}]
    assert type(seen[0]) is dict

def test_invalid_0():
    result, seen = invoke('x')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen

def test_invalid_1():
    result, seen = invoke('a=1,a=2')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen

def test_invalid_2():
    result, seen = invoke('1x=y')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen

def test_invalid_3():
    result, seen = invoke('a=1,')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen

def test_invalid_4():
    result, seen = invoke('=v')
    assert result.exit_code == 2
    assert "--setting" in result.output
    assert not seen
