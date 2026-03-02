$code = @"
using System;
using System.Runtime.InteropServices;
public class DisplayOff {
    [DllImport("user32.dll")]
    public static extern int SendMessage(IntPtr hWnd, uint Msg, IntPtr wParam, IntPtr lParam);
    
    public static void TurnOff() {
        SendMessage((IntPtr)0xffff, 0x0112, (IntPtr)0xF170, (IntPtr)2);
    }
}
"@

Add-Type -TypeDefinition $code
[DisplayOff]::TurnOff()