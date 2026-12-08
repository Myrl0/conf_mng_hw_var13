"""Tests for the configuration language translator."""
import pytest
from src.translator import translate


def test_basic_types():
    """Test numbers and strings."""
    src = '+12.5 @"hello" -0.5'
    expected = (
        "<config><number>+12.5</number>"
        "<string>hello</string>"
        "<number>-0.5</number></config>"
    )
    assert translate(src) == expected


def test_array_and_nesting():
    """Test arrays and nested arrays."""
    src = '#( 1.0, #( 2.0 ), 3.0 )'
    expected = (
        "<config><array><number>1.0</number>"
        "<array><number>2.0</number></array>"
        "<number>3.0</number></array></config>"
    )
    assert translate(src) == expected


def test_dictionary_and_comments():
    """Test dictionaries with single and multi-line comments."""
    src = """
    NB. single line
    begin
        /+ multi
        line +/
        a := 1.0;
        b := @"text";
    end
    """
    expected = (
        "<config><dictionary>"
        '<entry name="a"><number>1.0</number></entry>'
        '<entry name="b"><string>text</string></entry>'
        "</dictionary></config>"
    )
    assert translate(src) == expected


def test_constants_and_eval():
    """Test constant declaration and evaluation."""
    src = """
    pi is 3.14;
    arr is #( 1.0, 2.0 );
    [pi]
    [arr]
    """
    expected = (
        "<config>"
        '<constant name="pi"><number>3.14</number></constant>'
        '<constant name="arr"><array><number>1.0</number>'
        '<number>2.0</number></array></constant>'
        "<number>3.14</number>"
        "<array><number>1.0</number><number>2.0</number></array>"
        "</config>"
    )
    assert translate(src) == expected


def test_undefined_constant_error():
    """Test error on undefined constant."""
    with pytest.raises(ValueError, match="Undefined constant"):
        translate("[unknown]")


def test_syntax_error():
    """Test syntax error handling."""
    with pytest.raises(ValueError, match="Syntax error"):
        translate("#( 1.0, 2.0")