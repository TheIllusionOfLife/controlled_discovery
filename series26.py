"""New studies use the pinned local Gemma 4 26B Ollama profile."""

import active
import adaptation
import composition
import counterexamples
import delayed
import growth
import longitudinal
import peers
import specialties
from discovery import discover, run
from replication import MODEL, RUNTIME, VERSION

STUDIES = {
    "discovery": discover,
    "adaptation": adaptation.study,
    "growth": growth.study,
    "longitudinal": longitudinal.study,
    "peers": peers.study,
    "counterexamples": counterexamples.study,
    "specialties": specialties.study,
    "readout": specialties.readout,
    "composition": composition.study,
    "active": active.study,
    "delayed": delayed.study,
}

if __name__ == "__main__":
    run(STUDIES, profile=(MODEL, VERSION, RUNTIME))
