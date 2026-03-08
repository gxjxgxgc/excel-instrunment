@echo off
echo Starting simple test...
cd /d "c:\Users\Administrator\Desktop\Excel Instrument 2.7.10.3 (2) (2)\Excel Instrument"
python -c "import matplotlib; print('Matplotlib installed:', matplotlib.__version__)"
python -c "from server import text_to_watermark_image_fixed; print('Function imported successfully')"
python -c "from server import text_to_watermark_image_fixed; img = text_to_watermark_image_fixed('TEST', 36, '#888888', 0.5, 45); open('test_output.png', 'wb').write(img); print('Generated:', len(img), 'bytes')"
echo.
echo Test completed. Check test_output.png
pause
