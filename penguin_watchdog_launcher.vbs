' [RK47] Lanca o watchdog do penguin em modo oculto (sem janela), no logon.
Set sh = CreateObject("WScript.Shell")
sh.Run "powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File ""C:\Users\Equipe Lions\Documents\penguin-trade\run_penguin_watchdog.ps1""", 0, False
