"""Parser and AST transformer for Variant 33 configuration language."""

from typing import Any, Dict
from lark import Lark, Transformer, exceptions
from src.grammar import GRAMMAR


class ConfigError(Exception):
    """Exception raised for syntax or semantic configuration errors."""


class ConfigTransformer(Transformer):
    """Transforms Lark parse tree into Python objects."""

    def __init__(self) -> None:
        """Initialize transformer with an empty constant table."""
        super().__init__()
        self.constants: Dict[str, Any] = {}

    def number(self, items: list) -> int:
        """Convert hexadecimal token to integer."""
        return int(str(items[0]), 16)

    def string(self, items: list) -> str:
        """Strip [[ and ]] delimiters from string token."""
        raw = str(items[0])
        return raw[2:-2]

    def pair(self, items: list) -> tuple:
        """Return a key-value pair tuple."""
        return (str(items[0]), items[1])

    def dict(self, items: list) -> Dict[str, Any]:
        """Construct a dictionary from key-value pairs."""
        return dict(items)

    def dictionary(self, items: list) -> Dict[str, Any]:
        """Unwrap dictionary value."""
        return items[0]

    def const_decl(self, items: list) -> None:
        """Register a compile-time constant."""
        name = str(items[0])
        self.constants[name] = items[1]
        return None

    def const_ref(self, items: list) -> Any:
        """Resolve a compile-time constant reference."""
        name = str(items[0])
        if name not in self.constants:
            raise ConfigError(f"Undefined constant: '{name}'")
        return self.constants[name]

    def statement(self, items: list) -> None:
        """Ignore statement return values."""
        return None

    def start(self, items: list) -> Any:
        """Return the root configuration value."""
        values = [item for item in items if item is not None]
        if not values:
            return {}
        return values[-1]


def parse_config(text: str) -> Any:
    """Parse configuration text and return Python data structure."""
    parser = Lark(GRAMMAR, parser="lalr")
    try:
        tree = parser.parse(text)
    except exceptions.LarkError as err:
        raise ConfigError(f"Syntax error: {err}") from err

    transformer = ConfigTransformer()
    try:
        return transformer.transform(tree)
    except exceptions.VisitError as err:
        if isinstance(err.orig_exc, ConfigError):
            raise err.orig_exc from err
        raise ConfigError(str(err)) from err