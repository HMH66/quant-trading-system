Set oShell = CreateObject("Shell.Application")
oShell.ShellExecute "powershell", "-Command ""(Add-Type -MemberDefinition '[DllImport(\"user32.dll\")] public static extern int SendMessage(int hWnd, int hMsg, int wParam, int lParam);' -Name PInvoke -Namespace Win32]::SendMessage(-1, 0x0112, 0xF170, 2)""", "", "runas", 0
