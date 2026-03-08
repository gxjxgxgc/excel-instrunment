"""
使用Anaconda Python快速测试导入
"""
import sys
print("使用Anaconda Python测试导入")
print("=" * 60)

try:
    print("\n[1/3] 测试Flask导入...")
    from flask import Flask
    print("  ✓ Flask导入成功")
except Exception as e:
    print(f"  ✗ Flask导入失败: {e}")
    sys.exit(1)

try:
    print("\n[2/3] 测试openpyxl导入...")
    import openpyxl
    print("  ✓ openpyxl导入成功")
except Exception as e:
    print(f"  ✗ openpyxl导入失败: {e}")
    sys.exit(1)

try:
    print("\n[3/3] 测试OpenpyxlImage导入...")
    from openpyxl.drawing.image import Image as OpenpyxlImage
    print("  ✓ OpenpyxlImage导入成功")
except Exception as e:
    print(f"  ✗ OpenpyxlImage导入失败: {e}")
    sys.exit(1)

try:
    print("\n[4/4] 测试watermark_service模块导入...")
    from services.watermark_service import add_background_image_to_excel
    print("  ✓ watermark_service.add_background_image_to_excel导入成功")
except Exception as e:
    print(f"  ✗ watermark_service导入失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("✓✓✓ 所有导入测试通过 ✓✓✓")
print("=" * 60)
