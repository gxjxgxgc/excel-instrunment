#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# test_matplotlib_watermark.py

import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_watermark_generation():
    """测试Matplotlib水印生成"""
    try:
        from server import text_to_watermark_image_fixed
    except ImportError as e:
        print(f"错误: 无法导入server模块 - {e}")
        print("请确保server.py文件存在且无语法错误")
        return False
    
    test_cases = [
        {"text": "CONFIDENTIAL", "font_size": 36, "color": "#888888", "opacity": 0.3, "rotation": 45},
        {"text": "草稿", "font_size": 48, "color": "#FF0000", "opacity": 0.5, "rotation": 0},
        {"text": "内部使用", "font_size": 24, "color": "#0000FF", "opacity": 0.7, "rotation": -30},
        {"text": "TEST123", "font_size": 60, "color": "#00FF00", "opacity": 0.2, "rotation": 90},
    ]
    
    print("🧪 开始测试Matplotlib水印生成...")
    print("=" * 60)
    
    success_count = 0
    fail_count = 0
    
    for i, params in enumerate(test_cases, 1):
        try:
            print(f"\n测试用例 {i}: {params['text']}")
            
            # 生成水印图片
            img_data = text_to_watermark_image_fixed(**params)
            
            # 验证结果
            print(f"  ✅ 生成成功")
            print(f"  📊 图片大小: {len(img_data):,} 字节")
            print(f"  📝 参数: 字体大小={params['font_size']}, "
                  f"颜色={params['color']}, 透明度={params['opacity']}, "
                  f"旋转={params['rotation']}°")
            
            # 保存示例图片
            if i == 1:
                filename = "test_output_matplotlib.png"
                with open(filename, "wb") as f:
                    f.write(img_data)
                print(f"  💾 示例图片已保存: {filename}")
            
            success_count += 1
                
        except Exception as e:
            print(f"  ❌ 生成失败: {str(e)}")
            fail_count += 1
    
    print("\n" + "=" * 60)
    print(f"🎯 测试完成！成功: {success_count}/{len(test_cases)}, 失败: {fail_count}")
    
    if success_count == len(test_cases):
        print("✅ 所有测试通过，Matplotlib方案工作正常！")
        return True
    else:
        print("⚠️  部分测试失败，请检查错误日志")
        return False

def test_image_validation():
    """验证生成的图片是否有效"""
    try:
        from PIL import Image
        img_path = "test_output_matplotlib.png"
        
        if not os.path.exists(img_path):
            print(f"⚠️  未找到测试图片: {img_path}")
            return False
        
        img = Image.open(img_path)
        print(f"\n📋 图片验证:")
        print(f"   尺寸: {img.size}")
        print(f"   模式: {img.mode}")
        print(f"   格式: {img.format}")
        print(f"   ✅ 图片格式正确，可以被PIL识别")
        return True
        
    except Exception as e:
        print(f"❌ 图片验证失败: {str(e)}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Matplotlib水印生成测试脚本")
    print("=" * 60)
    
    # 运行测试
    test_passed = test_watermark_generation()
    
    # 验证图片
    if test_passed:
        image_valid = test_image_validation()
        if image_valid:
            print("\n🎉 所有测试和验证通过！可以安全使用新方案。")
        else:
            print("\n⚠️  虽然生成成功，但图片验证失败")
    else:
        print("\n❌ 测试失败，请检查错误并修复")
