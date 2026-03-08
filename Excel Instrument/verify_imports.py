"""
依赖验证脚本 - 验证OpenpyxlImage相关导入
"""
import sys

def check_import(name, import_statement, description=""):
    """检查单个导入是否成功"""
    print(f"\n检查 {description or name}:")
    try:
        exec(import_statement)
        print(f"  ✓ {name} 导入成功")
        return True
    except ImportError as e:
        print(f"  ✗ {name} 导入失败: {e}")
        return False
    except Exception as e:
        print(f"  ✗ {name} 执行异常: {e}")
        return False

def main():
    print("="*60)
    print("OpenpyxlImage 相关依赖验证")
    print("="*60)

    results = []

    # 基础模块检查
    results.append(check_import("Flask", "import flask", "Flask框架"))
    results.append(check_import("openpyxl", "import openpyxl", "openpyxl库"))
    results.append(check_import("Pillow", "from PIL import Image", "Pillow图像库"))

    # OpenpyxlImage 特定导入检查
    print("\n" + "="*60)
    print("OpenpyxlImage 专项导入检查")
    print("="*60)

    # 方式1: 直接导入
    result1 = check_import(
        "OpenpyxlImage (直接方式)",
        "from openpyxl.drawing.image import Image as OpenpyxlImage",
        "从openpyxl.drawing.image导入"
    )
    results.append(result1)

    # 方式2: 验证watermark_service模块导入
    print("\n" + "="*60)
    print("watermark_service 模块导入验证")
    print("="*60)

    try:
        from services.watermark_service import add_background_image_to_excel
        print("  ✓ watermark_service.add_background_image_to_excel 导入成功")
        results.append(True)
    except Exception as e:
        print(f"  ✗ watermark_service 模块导入失败: {e}")
        import traceback
        print("\n详细错误堆栈:")
        traceback.print_exc()
        results.append(False)

    # 总结
    print("\n" + "="*60)
    print("验证总结")
    print("="*60)
    total = len(results)
    passed = sum(results)
    failed = total - passed

    print(f"总计: {total} 项检查")
    print(f"通过: {passed} 项")
    print(f"失败: {failed} 项")

    if all(results):
        print("\n✓ 所有依赖验证通过 - CP1检查点达成")
        return 0
    else:
        print("\n✗ 存在依赖问题 - CP1检查点未达成")
        return 1

if __name__ == "__main__":
    sys.exit(main())
