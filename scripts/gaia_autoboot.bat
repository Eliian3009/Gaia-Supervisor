@echo off
REM Gaia-Opal V1700 — Auto-bootstrap services au login (zero UAC)
REM Lance mediamtx + ffmpeg push + docker start frigate
REM Trust=0 — aucun token
set "WB=C:\Users\sangoku\Documents\Gaia-Opal-Work"
set "MEDIAMTX=%USERPROFILE%\scrypted\mediamtx\mediamtx.exe"
set "RTSP_URL=rtsp://127.0.0.1:8554/usb"

echo [V1700] Auto-bootstrap mediamtx + frigate + ffmpeg...

if not exist "%MEDIAMTX%" (
    echo [ERROR] mediamtx.exe introuvable — installez via winget
    exit /b 1
)
start "" "%MEDIAMTX%" /config "%WB%\mediamtx.yaml"
timeout /t 2 >nul

echo [V1700] docker start frigate
docker start frigate-0.17 2>nul || echo [WARN] frigate non trouve

echo [V1700] ffmpeg push (USB cam -> RTSP)
start "" ffmpeg -f dshow -i video="UVC HD Camera" -c:v libx264 -f rtsp "%RTSP_URL%"

exit /b 0
