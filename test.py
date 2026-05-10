"""
测试脚本 - 验证AI News Bot基本功能
"""
import sys
import os

def test_imports():
    """测试所有模块导入"""
    print("\n1️⃣ 测试模块导入...")
    try:
        from app.config import settings
        from app.models.news import News, Base, engine
        from app.services.crawler_service import CrawlerService
        from app.services.storage_service import StorageService
        from app.services.email_service import EmailService
        from app.scheduler.tasks import start_scheduler
        from app.api.news import router
        print("✅ 所有模块导入成功")
        return True
    except Exception as e:
        print(f"❌ 模块导入失败: {e}")
        return False


def test_database():
    """测试数据库初始化"""
    print("\n2️⃣ 测试数据库初始化...")
    try:
        from app.models.news import init_db, SessionLocal, News
        init_db()
        print("✅ 数据库初始化成功")
        return True
    except Exception as e:
        print(f"❌ 数据库初始化失败: {e}")
        return False


def test_storage_service():
    """测试存储服务"""
    print("\n3️⃣ 测试存储服务...")
    try:
        from app.services.storage_service import StorageService
        with StorageService() as storage:
            news_list = storage.get_news_list(limit=5)
            stats = storage.get_statistics()
            print(f"✅ 存储服务正常 - 当前新闻数: {stats['total']}")
        return True
    except Exception as e:
        print(f"❌ 存储服务测试失败: {e}")
        return False


def test_config():
    """测试配置加载"""
    print("\n4️⃣ 测试配置加载...")
    try:
        from app.config import settings
        print(f"✅ 配置加载成功")
        print(f"  - 数据库: {settings.database_url}")
        print(f"  - SMTP: {settings.smtp_host}:{settings.smtp_port}")
        print(f"  - 新闻限制: {settings.news_limit_per_day}")
        return True
    except Exception as e:
        print(f"❌ 配置加载失败: {e}")
        return False


def test_crawler_service():
    """测试爬虫服务（不实际爬取）"""
    print("\n5️⃣ 测试爬虫服务初始化...")
    try:
        from app.services.crawler_service import CrawlerService
        crawler = CrawlerService()
        print("✅ 爬虫服务初始化成功")
        return True
    except Exception as e:
        print(f"❌ 爬虫服务测试失败: {e}")
        return False


def test_email_service():
    """测试邮件服务初始化"""
    print("\n6️⃣ 测试邮件服务初始化...")
    try:
        from app.services.email_service import EmailService
        email_service = EmailService()
        print("✅ 邮件服务初始化成功")
        return True
    except Exception as e:
        print(f"❌ 邮件服务测试失败: {e}")
        return False


def main():
    print("=" * 60)
    print("🧪 AI News Bot - 功能测试")
    print("=" * 60)

    tests = [
        ("模块导入", test_imports),
        ("配置加载", test_config),
        ("数据库", test_database),
        ("存储服务", test_storage_service),
        ("爬虫服务", test_crawler_service),
        ("邮件服务", test_email_service),
    ]

    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ {name}测试异常: {e}")
            results.append((name, False))

    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)

    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{status} - {name}")

    passed = sum(1 for _, result in results if result)
    total = len(results)

    print(f"\n总计: {passed}/{total} 测试通过")

    if passed == total:
        print("\n🎉 所有测试通过！可以正常运行程序。")
        print("\n启动程序:")
        print("  python run.py")
        return 0
    else:
        print("\n⚠️ 部分测试失败，请检查错误信息。")
        return 1


if __name__ == "__main__":
    sys.exit(main())
