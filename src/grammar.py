"""Lark grammar definition for Variant 33 configuration language."""

GRAMMAR = r"""
start: statement* value?

statement: const_decl

const_decl: "(" "def" NAME value ")"

?value: NUMBER        -> number
      | STRING        -> string
      | dict          -> dictionary
      | const_ref     -> const_ref

const_ref: "$" NAME "$"

dict: "{" [pair ("," pair)* ","?] "}"
pair: NAME "=" value

NAME: /[a-zA-Z][a-zA-Z0-9]*/
NUMBER: /0[xX][0-9a-fA-F]+/
STRING: /\[\[(?:(?!\]\]).)*\]\]/s

COMMENT: /\(\*(?:(?!\*\)).)*\*\)/s

%import common.WS
%ignore WS
%ignore COMMENT
"""