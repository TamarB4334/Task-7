import typer
from pathlib import Path
from client.src.client.main import start_client

app = typer.Typer(help="Asset Catalog Client CLI")

@app.command()
def watch(path: str):
    watch_dir = Path(path)
    start_client(watch_dir)

if __name__ == "__main__":
    app()