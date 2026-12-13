Option Explicit

Dim fso, shell, folder, launcher, command
Set fso = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")

folder = fso.GetParentFolderName(WScript.ScriptFullName)
launcher = folder & "\Start GURU.bat"

If Not fso.FileExists(launcher) Then
    MsgBox "Start GURU.bat must be in the same folder as Open GURU.vbs.", vbExclamation, "GURU"
    WScript.Quit 1
End If

command = """" & shell.ExpandEnvironmentStrings("%ComSpec%") & """ /c """ & launcher & """"
shell.Run command, 0, False
