#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速验证OpenpyxlImage导入修复
测试watermark_service.py是否能正确导入和使用
"""
import sys
import os

# 添加项目路径到sys.path
project_path = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_path)

def test_import():
    """测试导入是否成功"""
    print("="*60)
    print("测试1: 验证watermark_service模块导入")
    print("="*60)

    try:
        from services.watermark_service import (
            add_watermark_to_excel_images,
            add_background_image_to_excel,
            OpenpyxlImage,
            get_column_letter
        )
        print("✅ 模块导入成功")
        print("  - add_watermark_to_excel_images")
        print("  - add_background_image_to_excel")
        print("  - OpenpyxlImage (来自openpyxl.drawing.image)")
        print("  - get_column_letter (来自openpyxl.utils)")
        return True
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 未知错误: {e}")
        return False

def test_function_signature():
    """测试函数签名是否正确"""
    print("\n" + "="*60)
    print("测试2: 验证函数签名")
    print("="*60)

    try:
        from services.watermark_service import add_background_image_to_excel
        import inspect

        sig = inspect.signature(add_background_image_to_excel)
        params = list(sig.parameters.keys())

        expected_params = [
            'excel_path', 'image_path', 'position',
            'opacity', 'scale', 'offset_x', 'offset_y', 'output_path'
        ]

        if all(param in params for param in expected_params):
            print("✅ 函数签名正确")
            print(f"  参数: {', '.join(params)}")
            return True
        else:
            print("❌ 函数签名不完整")
            print(f"  期望: {expected_params}")
            print(f"  实际: {params}")
            return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

def test_helper_functions():
    """测试辅助函数是否能访问OpenpyxlImage"""
    print("\n" + "="*60)
    print("测试3: 验证辅助函数可访问性")
    print("="*60)

    try:
        from services.watermark_service import (
            _add_centered_background,
            _add_tiled_background,
            _add_stretched_background,
            _add_fitted_background
        )
        print("✅ 所有辅助函数可访问")
        print("  - _add_centered_background")
        print("  - _add_tiled_background")
        print("  - _add_stretched_background")
        print("  - _add_fitted_background")

        # 检查函数内部是否使用了OpenpyxlImage和get_column_letter
        import inspect
        for func_name, func in [
            ('_add_centered_background', _add_centered_background),
            ('_add_tiled_background', _add_tiled_background),
        ]:
            source = inspect.getsource(func)
            if 'OpenpyxlImage' in source:
                print(f"  ✅ {func_name} 使用 OpenpyxlImage")
            if 'get_column_letter' in source:
                print(f"  ✅ {func_name} 使用 get_column_letter")

        return True
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_openpyxl_availability():
    """测试openpyxl库是否可用"""
    print("\n" + "="*60)
    print("测试4: 验证openpyxl库可用性")
    print("="*60)

    try:
        import openpyxl
        from openpyxl.drawing.image import Image as OpenpyxlImage
        from openpyxl.utils import get_column_letter

        print(f"✅ openpyxl版本: {openpyxl.__version__}")
        print(f"  - OpenpyxlImage 类可用")
        print(f"  - get_column_letter 函数可用")

        # 快速功能测试
        test_col = get_column_letter(27)
        if test_col == 'AA':
            print(f"  ✅ get_column_letter(27) = 'AA' (正常)")
        else:
            print(f"  ⚠️  get_column_letter(27) = '{test_col}' (期望'AA')")

        return True
    except ImportError as e:
        print(f"❌ openpyxl导入失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("\n" + "="*60)
    print("  OpenpyxlImage导入修复验证")
    print("  修复日期: 2026-01-05")
    print("="*60)

    results = []
    results.append(("导入测试", test_import()))
    results.append(("函数签名", test_function_signature()))
    results.append(("辅助函数", test_helper_functions()))
    results.append(("库可用性", test_openpyxl_availability()))

    # 总结
    print("\n" + "="*60)
    print("  测试总结")
    print("="*60)
    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")

    print(f"\n总计: {passed}/{total} 测试通过")

    if passed == total:
        print("\n🎉 所有测试通过! OpenpyxlImage导入修复成功!")
        print("💡 可以安全启动服务器进行功能测试")
        return 0
    else:
        print(f"\n⚠️  有 {total-passed} 个测试失败,请检查错误信息")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
