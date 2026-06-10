@echo off
chcp 65001 >nul
echo ==============================
echo   像素番茄钟 - 安装依赖
echo ==============================
echo.
echo 正在安装 pywebview...
pip install pywebview
echo.
if %errorlevel% equ 0 (
    echo [OK] 安装成功！双击 像素番茄钟.py 即可启动
) else (
    echo [FAIL] 安装失败，请检查 Python 和 pip
)
echo.
pause
