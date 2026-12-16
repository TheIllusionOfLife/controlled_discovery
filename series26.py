"""New studies use the pinned local Gemma 4 26B Ollama profile."""

import adaptation
import counterexamples
import growth
import longitudinal
import peers
from discovery import discover, run
from replication import MODEL, RUNTIME, VERSION

STUDIES = {
    "discovery": discover,
    "adaptation": adaptation.study,
    "growth": growth.study,
    "longitudinal": longitudinal.study,
    "peers": peers.study,
    "counterexamples": counterexamples.study,
}

if __name__ == "__main__":
    run(STUDIES, profile=(MODEL, VERSION, RUNTIME))
