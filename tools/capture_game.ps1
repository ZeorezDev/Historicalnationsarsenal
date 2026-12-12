# Captures the dev Minecraft window's client area (works while the window is covered).
param([string]$Out = "D:\Historicalnationsarsenal\build\ingame.png")
Add-Type -AssemblyName System.Drawing
Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public class HnaCap { [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r); [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint f); public struct RECT { public int L, T, R, B; } }'
$p = Get-Process java | Where-Object { $_.MainWindowTitle -like 'Minecraft*' } | Select-Object -First 1
$r = New-Object HnaCap+RECT; [HnaCap]::GetClientRect($p.MainWindowHandle, [ref]$r) | Out-Null
$bmp = New-Object System.Drawing.Bitmap $r.R, $r.B; $g = [System.Drawing.Graphics]::FromImage($bmp); $hdc = $g.GetHdc()
[HnaCap]::PrintWindow($p.MainWindowHandle, $hdc, 3) | Out-Null; $g.ReleaseHdc($hdc); $bmp.Save($Out); "captured $Out"
