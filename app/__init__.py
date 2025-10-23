"""app 包的初始化模块。

- 标记 `app/` 为 Python 包，便于清晰的模块导入。
- 导出 FastAPI 实例 `app`，这样可以使用 `uvicorn app:app` 启动。
- 暴露版本号等包级信息。
"""

from .main import app  # 允许 `uvicorn app:app` 直接启动

__version__ = "0.1.0"
__all__ = ["app", "__version__"]