from openpyxl import Workbook

# 创建测试Excel文件
wb = Workbook()
ws = wb.active
ws.title = "测试工作表"

# 添加一些测试数据
ws['A1'] = "姓名"
ws['B1'] = "年龄"
ws['C1'] = "城市"

ws['A2'] = "张三"
ws['B2'] = 25
ws['C2'] = "北京"

ws['A3'] = "李四"
ws['B3'] = 30
ws['C3'] = "上海"

ws['A4'] = "王五"
ws['B4'] = 28
ws['C4'] = "广州"

# 保存文件
wb.save("test_watermark.xlsx")
print("测试文件已创建: test_watermark.xlsx")
