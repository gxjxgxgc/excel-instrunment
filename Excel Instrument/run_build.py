#!/usr/bin/env python
# -*- coding: utf-8 -*-
import subprocess
import sys

# 直接执行打包命令
cmd = 'cd /d "c:\Users\Administrator\Desktop\Excel Instrument 2.7.10.3 (2) (2)\Excel Instrument" && python build_exe.py'

print("开始执行打包...")
print(f"命令: {cmd}")
print("-" * 80)

try:
    result = subprocess.run(cmd, shell=True, check=True, text=True)
    print(result.stdout)
    print("\n" + "=" * 80)
    print("打包完成!")
    print("=" * 80)
except subprocess.CalledProcessError as e:
    print(f"\n错误: 打包失败 (返回码 {e.returncode})")
    if e.stderr:
        print(f"错误输出: {e.stderr}")
    sys.exit(1)
except Exception as e:
    print(f"\n错误: {str(e)}")
    sys.exit(1)
