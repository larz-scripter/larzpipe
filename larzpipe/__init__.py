"""larzpipe - lazy, composable data pipelines. Pure Python, zero dependencies.

    from larzpipe import pipe
    pipe(range(100)).filter(lambda x: x % 2 == 0).map(lambda x: x*x).take(5).to_list()

Part of the Larz stack - https://github.com/larz-scripter/larzpipe
"""

from .pipe import Pipe, pipe

__version__ = "0.1.0"
__all__ = ["pipe", "Pipe", "__version__"]
