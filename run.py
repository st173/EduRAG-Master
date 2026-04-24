"""
启动脚本
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

import uvicorn
from src.core.config import settings

if __name__ == "__main__":
    print(f"""
╔══════════════════════════════════════════════════════════╗
║                    EduRAG-Master                         ║
║            企业级 RAG 智能辅导系统                        ║
╚══════════════════════════════════════════════════════════╝

配置信息:
  - API Base URL: {settings.base_url}
  - Model: {settings.model_name}
  - Host: {settings.host}:{settings.port}

启动服务...
""")

    uvicorn.run(
        "src.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
