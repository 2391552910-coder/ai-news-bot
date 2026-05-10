#!/usr/bin/env python
"""
AI News Bot - 启动脚本
"""
import sys
import os

def main():
    print("=" * 60)
    print("🤖 AI News Bot 启动中...")
    print("=" * 60)

    try:
        from app.models.news import init_db
        from app.config import settings

        print("\n📋 配置检查:")
        print(f"  数据库: {settings.database_url}")
        print(f"  SMTP服务器: {settings.smtp_host}:{settings.smtp_port}")
        print(f"  发送邮箱: {settings.smtp_user}")
        print(f"  收件人: {settings.get_recipient_list()}")
        print(f"  新闻限制: {settings.news_limit_per_day}")

        print("\n🗄️ 初始化数据库...")
        init_db()
        print("✅ 数据库初始化完成")

        print("\n🚀 启动Web服务器...")
        print("📍 访问地址: http://localhost:8000")
        print("📍 API文档: http://localhost:8000/docs")
        print("📍 Web界面: http://localhost:8000/api/")
        print("\n按 Ctrl+C 停止服务")
        print("=" * 60)

        import uvicorn
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=8000,
            reload=False,
            log_level="info"
        )

    except ImportError as e:
        print(f"\n❌ 导入错误: {e}")
        print("\n请先安装依赖:")
        print("  pip install -r requirements.txt")
        sys.exit(1)

    except Exception as e:
        print(f"\n❌ 启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
