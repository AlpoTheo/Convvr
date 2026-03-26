import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.application import Application


def main():
    app = Application()
    app.mainloop()


if __name__ == "__main__":
    main()
