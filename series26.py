"""New studies use the pinned local Gemma 4 26B Ollama profile."""

from discovery import discover, run
from replication import MODEL, RUNTIME, VERSION

STUDIES = {"discovery": discover}

if __name__ == "__main__":
    run(STUDIES, profile=(MODEL, VERSION, RUNTIME))
