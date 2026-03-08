# Python代码导入规范

**版本**: 1.0
**创建日期**: 2026-01-05
**适用范围**: Excel Instrument项目所有Python代码

---

## 📋 目录

1. [基本原则](#基本原则)
2. [导入位置规则](#导入位置规则)
3. [导入顺序规范](#导入顺序规范)
4. [命名规范](#命名规范)
5. [常见错误与正确示例](#常见错误与正确示例)
6. [特殊情况处理](#特殊情况处理)
7. [检查工具](#检查工具)

---

## 基本原则

### 1. **模块级导入优先**
所有导入应放在文件顶部,确保在整个模块中都可访问。

### 2. **避免函数内导入**
除非有特殊需求(如条件导入、延迟加载),否则不要在函数或方法内部导入。

### 3. **清晰明确**
导入语句应清晰易懂,避免使用通配符导入(`from module import *`)。

---

## 导入位置规则

### ✅ 正确做法

```python
"""
模块文档字符串
"""
# 标准库导入
import os
import sys
from io import BytesIO

# 第三方库导入
import openpyxl
from PIL import Image, ImageDraw
import pandas as pd
from flask import Flask, request, jsonify

# 本地模块导入
from services import watermark_service
from config import Config
from auth.models import db

# 常量和全局变量
logger = logging.getLogger(__name__)

def my_function():
    # 直接使用已导入的模块
    df = pd.DataFrame()
    img = Image.open(BytesIO(data))
    # ...
```

### ❌ 错误做法

```python
def my_function():
    # ❌ 不要在函数内导入(无特殊原因)
    import pandas as pd
    from openpyxl import Workbook

    # ❌ 不要在函数内导入重复依赖
    import os  # 已在顶部导入

    df = pd.DataFrame()
```

---

## 导入顺序规范

按照以下顺序组织导入,每组之间空一行:

```python
# 1. 标准库导入
import os
import sys
import logging
from io import BytesIO
from typing import Optional, List, Dict

# 2. 第三方库导入
import openpyxl
import pandas as pd
from flask import Flask, request, jsonify
from PIL import Image, ImageDraw, ImageFont
from openpyxl.drawing.image import Image as OpenpyxlImage
from openpyxl.utils import get_column_letter

# 3. 本地模块导入
from services import watermark_service
from services.watermark_service import add_background_to_excel
from config import Config
from auth.models import db, bcrypt
from auth.routes import auth_bp
```

### 分组规则

1. **标准库**: Python内置模块
2. **第三方库**: 需要pip安装的包
3. **本地模块**: 项目内的模块

### 排序规则

- 每组内按字母顺序排列
- 每组之间空一行
- 避免跨组混乱

---

## 命名规范

### 模块别名

```python
# ✅ 使用清晰、标准的别名
import os
import sys
import pandas as pd
import numpy as np
from PIL import Image as PILImage
from openpyxl.drawing.image import Image as OpenpyxlImage
from openpyxl.utils import get_column_letter

# ❌ 避免使用模糊的别名
import pandas as p  # 太短,不明确
import numpy as n   # 太短,容易冲突
from PIL import Image as img  # 太通用
```

### 避免名称冲突

```python
# ✅ 当名称可能冲突时使用别名
from PIL import Image as PILImage
from openpyxl.drawing.image import Image as OpenpyxlImage

# 使用时明确区分
pil_img = PILImage.open("file.png")
excel_img = OpenpyxlImage(BytesIO(data))
```

---

## 常见错误与正确示例

### 错误1: 函数内导入

```python
# ❌ 错误: 在函数内导入
def process_excel(file_path):
    import openpyxl  # ❌ 应该在顶部
    from openpyxl.drawing.image import Image  # ❌ 应该在顶部

    wb = openpyxl.load_workbook(file_path)
    return wb

# ✅ 正确: 在顶部导入
import openpyxl
from openpyxl.drawing.image import Image

def process_excel(file_path):
    wb = openpyxl.load_workbook(file_path)
    return wb
```

### 错误2: 重复导入

```python
# ❌ 错误: 重复导入
import os
import sys

def my_function():
    import os  # ❌ 已经在顶部导入了
    return os.getcwd()

# ✅ 正确: 只导入一次
import os
import sys

def my_function():
    return os.getcwd()
```

### 错误3: 通配符导入

```python
# ❌ 错误: 通配符导入(污染命名空间)
from PIL import *
from openpyxl import *

# ✅ 正确: 显式导入
from PIL import Image, ImageDraw, ImageFont
from openpyxl import load_workbook, Workbook
```

### 错误4: 作用域问题

```python
# ❌ 错误: 辅助函数无法访问导入
def main_function():
    import openpyxl  # ❌ 局部作用域
    from openpyxl.drawing.image import Image

    # 调用辅助函数
    result = helper_function()  # ❌ helper_function无法访问OpenpyxlImage

def helper_function():
    img = Image(data)  # ❌ NameError: name 'Image' is not defined

# ✅ 正确: 所有函数共享模块级导入
import openpyxl
from openpyxl.drawing.image import Image

def main_function():
    result = helper_function()

def helper_function():
    img = Image(data)  # ✅ 可以正常使用
```

---

## 特殊情况处理

### 1. 条件导入

当导入仅在特定条件下需要时,可以在函数内导入:

```python
def export_to_excel(data, format='xlsx'):
    """根据格式选择不同的导出库"""

    if format == 'xlsx':
        import openpyxl  # ✅ 条件导入,可以在函数内
        wb = openpyxl.Workbook()
    elif format == 'xls':
        import xlwt  # ✅ 条件导入,避免不必要依赖
        wb = xlwt.Workbook()
    else:
        raise ValueError(f"不支持的格式: {format}")

    return wb
```

### 2. 延迟加载

当模块启动慢或循环依赖时,可以使用延迟加载:

```python
def expensive_operation():
    """只在需要时导入重型库"""

    # 延迟导入大型库
    import tensorflow as tf  # ✅ 延迟加载,提升启动速度

    model = tf.keras.models.load_model('model.h5')
    return model.predict(data)
```

### 3. 类型注解导入

Python 3.7+可以使用字符串形式的类型注解:

```python
# ✅ 类型注解在运行时不评估
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from my_module import MyClass

def process(item: 'MyClass') -> 'MyClass':
    # 类型注解不会在运行时导入MyClass
    # ...
```

---

## 检查工具

### 1. Linter检查

使用pylint或flake8检查导入:

```bash
# 安装
pip install pylint flake8

# 检查
pylint services/watermark_service.py
flake8 services/watermark_service.py --select=E4,E5,W6
```

### 2. isort自动格式化

自动整理导入顺序:

```bash
# 安装
pip install isort

# 检查
isort --check-only services/watermark_service.py

# 自动修复
isort services/watermark_service.py
```

### 3. 配置示例

项目根目录创建`.isort.cfg`:

```ini
[settings]
multi_line_output=3
include_trailing_comma=True
force_grid_wrap=0
use_parentheses=True
line_length=88
```

---

## 项目特定规范

### Excel Instrument项目规则

1. **openpyxl导入**:
   ```python
   import openpyxl
   from openpyxl.drawing.image import Image as OpenpyxlImage
   from openpyxl.utils import get_column_letter
   ```

2. **PIL导入**:
   ```python
   from PIL import Image as PILImage, ImageDraw, ImageFont
   ```

3. **Flask导入**:
   ```python
   from flask import Flask, request, send_file, jsonify
   from flask_cors import CORS
   ```

4. **本地模块导入**:
   ```python
   from services import get_processor, get_business_service
   from services.watermark_service import (
       add_watermark_to_excel_images,
       add_background_image_to_excel
   )
   ```

---

## 总结

遵循这些规范可以:

✅ **提高代码可读性**: 导入清晰,易于理解
✅ **避免作用域问题**: 防止NameError
✅ **提升性能**: 减少不必要的导入
✅ **便于维护**: 统一的代码风格
✅ **降低Bug风险**: 避免循环依赖和冲突

---

**维护人员**: AI Assistant
**最后更新**: 2026-01-05
**版本**: 1.0
