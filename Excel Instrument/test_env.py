import sys
print("Python路径:", sys.executable)
print("Python版本:", sys.version)

try:
    import matplotlib
    print("Matplotlib版本:", matplotlib.__version__)
except ImportError:
    print("Matplotlib未安装")

try:
    from PIL import Image
    print("Pillow版本:", Image.__version__)
except ImportError:
    print("Pillow未安装")
