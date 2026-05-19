"""
RepoLens 入口点 / RepoLens Entry Point

支持通过 python -m repolens 运行。
Supports running via python -m repolens.
"""

import sys
from .cli import main

if __name__ == "__main__":
    sys.exit(main())
