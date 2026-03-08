import base64
from io import BytesIO
from PIL import Image

# 验证预渲染水印
base64_png = "iVBORw0KGgoAAAANSUhEUgAAAFAAAAAUCAYAAAAa2LrXAAAACXBIWXMAAAsTAAALEwEAmpwYAAAAB3RJTUUH6AIHCA8a6vW4LgAAABl0RVh0Q29tbWVudABDcmVhdGVkIHdpdGggR0lNUFeBDhcAAACbSURBVHja7djBDcAgDETRl4bY/wr8pKZ0mQzJYg3gxq6uW+1Z7D3fKv4Zx3Ef7cZzRgAAAABJRU5ErkJggg=="
print("预渲染水印验证:")
print(f"Base64长度: {len(base64_png)}")

try:
    data = base64.b64decode(base64_png)
    print(f"解码大小: {len(data)}字节")
    print(f"文件头: {data[:8].hex()}")

    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        print("✅ PNG格式有效")
    else:
        print("❌ PNG格式无效")

    img = Image.open(BytesIO(data))
    print(f"✅ PIL可识别 - 尺寸: {img.size}, 模式: {img.mode}")
except Exception as e:
    print(f"❌ 验证失败: {e}")

# 验证最小PNG
minimal_png = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAACklEQVR4nGMAAQAABQABDQottAAAAABJRU5ErkJggg=="
print("\n最小PNG验证:")
print(f"Base64长度: {len(minimal_png)}")

try:
    data = base64.b64decode(minimal_png)
    print(f"解码大小: {len(data)}字节")
    print(f"文件头: {data[:8].hex()}")

    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        print("✅ PNG格式有效")
    else:
        print("❌ PNG格式无效")

    img = Image.open(BytesIO(data))
    print(f"✅ PIL可识别 - 尺寸: {img.size}, 模式: {img.mode}")
except Exception as e:
    print(f"❌ 验证失败: {e}")
