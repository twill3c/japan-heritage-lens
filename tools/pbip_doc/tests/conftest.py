"""pbip_doc は独立パッケージのため、インストール不要で src を import 可能にする。"""

import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
