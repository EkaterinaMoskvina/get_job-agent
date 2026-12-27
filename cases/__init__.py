"""Make modules under the hyphenated case directories importable as cases.<module>."""

from pathlib import Path

for case in ("job-search", "job-application", "interview-preparation"):
    __path__.append(str(Path(__file__).parent / case))
