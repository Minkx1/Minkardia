from pathlib import Path
from typing import Literal

import typer
from rich import print as rprint

from src.lexer import Lexer


app = typer.Typer()

@app.command()
def main(input: str, analyzer_level: Literal["lexic", "syntax", "semantic"]) -> None:
    lexer = Lexer(Path(input).read_text(encoding='utf-8'))
    tokens = lexer.tokenize()
    
    match analyzer_level:
        case "lexic":
            rprint(tokens)
        case _:
            print("Unkown analyzer value.")

if __name__ == "__main__":
    app()