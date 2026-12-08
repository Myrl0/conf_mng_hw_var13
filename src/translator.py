"""Translator module for Variant 13 configuration language."""
from lark import Lark, Transformer, exceptions

GRAMMAR = r"""
    start: statement*
    ?statement: declaration | value
    
    declaration: NAME "is" value ";"
    
    ?value: number | string | array | dictionary | constant_eval
    
    number: SIGNED_FLOAT
    string: STRING
    array: "#(" [value ("," value)*] ")"
    dictionary: "begin" dict_entry* "end"
    dict_entry: NAME ":=" value ";"
    constant_eval: "[" NAME "]"
    
    SIGNED_FLOAT: /[+-]?\d+\.\d+/
    NAME: /[_a-z]+/
    STRING: /@"[^"]*"/
    
    COMMENT: /NB\..*/
    MULTILINE_COMMENT: /\/\+[\s\S]*?\+\//
    
    %import common.WS
    %ignore WS
    %ignore COMMENT
    %ignore MULTILINE_COMMENT
"""


class ConfigTransformer(Transformer):
    """Transforms AST into an XML string."""

    def __init__(self):
        """Initialize the constants dictionary."""
        super().__init__()
        self.constants = {}

    def start(self, items):
        """Wrap everything in the root config tag."""
        return f"<config>{''.join(items)}</config>"

    def number(self, items):
        """Convert a number to an XML tag."""
        return f"<number>{items[0]}</number>"

    def string(self, items):
        """Convert a string to an XML tag, stripping @ and quotes."""
        raw_val = str(items[0])
        clean_val = raw_val[2:-1]
        return f"<string>{clean_val}</string>"

    def array(self, items):
        """Convert an array to an XML tag."""
        return f"<array>{''.join(items)}</array>"

    def dict_entry(self, items):
        """Convert a dictionary entry to an XML tag."""
        name = str(items[0])
        return f'<entry name="{name}">{items[1]}</entry>'

    def dictionary(self, items):
        """Convert a dictionary to an XML tag."""
        return f"<dictionary>{''.join(items)}</dictionary>"

    def declaration(self, items):
        """Save constant and convert declaration to XML."""
        name = str(items[0])
        val = str(items[1])
        self.constants[name] = val
        return f'<constant name="{name}">{val}</constant>'

    def constant_eval(self, items):
        """Evaluate constant and return its saved XML representation."""
        name = str(items[0])
        if name not in self.constants:
            raise ValueError(f"Undefined constant: '{name}'")
        return self.constants[name]


PARSER = Lark(GRAMMAR, parser="lalr")


def translate(text: str) -> str:
    """Parse config text and return translated XML string."""
    if not text.strip():
        raise ValueError("Input text is empty")

    try:
        tree = PARSER.parse(text)
        transformer = ConfigTransformer()
        return transformer.transform(tree)
    except exceptions.UnexpectedInput as e:
        raise ValueError(f"Syntax error: {e}")
    except exceptions.VisitError as e:
        if isinstance(e.orig_exc, ValueError):
            raise e.orig_exc
        raise ValueError(f"Transform error: {e.orig_exc}")