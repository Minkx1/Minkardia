from typing import Literal

import typer
from rich import print as rprint

from src.lexer import tokenize


app = typer.Typer()

@app.command()
def main(source_file: str, analyzer_level: Literal["lexic", "syntax", "semantic"]) -> None:
    tokens = tokenize(source_file)
    
    match analyzer_level:
        case "lexic":
            rprint(tokens)
        case _:
            print("Unkown analyzer value.")

if __name__ == "__main__":
    app()