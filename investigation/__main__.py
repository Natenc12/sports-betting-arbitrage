"""Run the publication audit from the repository root with python -m investigation."""

from .audit import report

if __name__ == "__main__":
    report()
