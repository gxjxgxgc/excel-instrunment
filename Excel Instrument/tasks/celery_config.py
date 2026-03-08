from celery import Celery
from config import Config
import pandas as pd
import openpyxl
from io import BytesIO
import tempfile
import os
from PIL import Image as PILImage
from openpyxl.drawing.image import Image as OpenpyxlImage

celery_app = Celery(
    'excel_tasks',
    broker=Config.CELERY_BROKER_URL,
    backend=Config.CELERY_RESULT_BACKEND
)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,
)

@celery_app.task(bind=True, name='tasks.process_excel_file')
def process_excel_file_task(self, file_data, watermark_text, user_id):
    try:
        self.update_state(state='PROGRESS', meta={'current': 10, 'total': 100, 'status': '保存文件中...'})
        
        temp_input = tempfile.mktemp(suffix='.xlsx')
        with open(temp_input, 'wb') as f:
            f.write(file_data)
        
        self.update_state(state='PROGRESS', meta={'current': 30, 'total': 100, 'status': '处理图片水印中...'})
        
        wb = openpyxl.load_workbook(temp_input)
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            for img in ws._images:
                pil_img = PILImage.open(BytesIO(img._data()))
                if pil_img.mode != 'RGBA':
                    pil_img = pil_img.convert('RGBA')
                
                draw = PILImage.ImageDraw.Draw(pil_img)
                try:
                    font = PILImage.ImageFont.truetype("arial.ttf", 24)
                except:
                    font = PILImage.ImageFont.load_default()
                
                draw.text((10, 10), watermark_text, font=font, fill=(0, 0, 0, 100))
                
                img_byte_arr = BytesIO()
                pil_img.save(img_byte_arr, format='PNG')
                img._data = lambda: img_byte_arr.getvalue()
        
        self.update_state(state='PROGRESS', meta={'current': 80, 'total': 100, 'status': '保存文件中...'})
        
        temp_output = tempfile.mktemp(suffix='.xlsx')
        wb.save(temp_output)
        
        self.update_state(state='PROGRESS', meta={'current': 95, 'total': 100, 'status': '读取结果中...'})
        
        with open(temp_output, 'rb') as f:
            result_data = f.read()
        
        os.unlink(temp_input)
        os.unlink(temp_output)
        
        self.update_state(state='PROGRESS', meta={'current': 100, 'total': 100, 'status': '完成'})
        
        return {
            'status': 'success',
            'result': result_data.hex(),
            'user_id': user_id
        }
    
    except Exception as e:
        return {'status': 'error', 'message': str(e)}

@celery_app.task(name='tasks.cleanup_temp_files')
def cleanup_temp_files():
    import glob
    temp_dir = tempfile.gettempdir()
    excel_temp_files = glob.glob(os.path.join(temp_dir, '*.xlsx'))
    for f in excel_temp_files:
        try:
            os.unlink(f)
        except:
            pass
    return {'cleaned': len(excel_temp_files)}

@celery_app.task(name='tasks.refresh_cache')
def refresh_cache():
    from cache import cache
    cache.clear_all()
    return {'status': 'cache_cleared'}
