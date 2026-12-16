"""New studies use the pinned local Gemma 4 26B Ollama profile."""

import adaptation
from discovery import discover, run
from replication import MODEL, RUNTIME, VERSION

STUDIES = {"discovery": discover, "adaptation": adaptation.study}

if __name__ == "__main__":
    run(STUDIES, profile=(MODEL, VERSION, RUNTIME))
