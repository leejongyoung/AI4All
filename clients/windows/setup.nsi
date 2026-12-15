Unicode true
!include "MUI2.nsh"
!include "x64.nsh"
Name "모두의 AI 도우미 (비공식)"
OutFile "AI4All-Windows-x64.exe"
InstallDir "$LOCALAPPDATA\Programs\AI4AllHelper"
RequestExecutionLevel user
SetCompressor /SOLID lzma
Icon "guide.ico"
UninstallIcon "guide.ico"
!define MUI_WELCOMEPAGE_TEXT "A.ll, 톡톡박사, 이음큐브를 독립 창으로 열어 주는 비공식 프로그램입니다. 시작 메뉴에 세 앱을 등록합니다. Windows x64와 Edge WebView2 런타임이 필요합니다. 서비스 로그인은 각 제공사의 웹페이지에서 진행하세요."
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Korean"
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\AI4AllHelper"
Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_OK "64비트 Windows가 필요합니다."
    Abort
  ${EndIf}
FunctionEnd
Section
  SetShellVarContext current
  SetOutPath "$INSTDIR"
  File "app\*.*"
  CreateDirectory "$SMPROGRAMS\모두의 AI 도우미"
  CreateShortCut "$SMPROGRAMS\모두의 AI 도우미\A.ll 도우미.lnk" "$INSTDIR\all.exe"
  CreateShortCut "$SMPROGRAMS\모두의 AI 도우미\톡톡박사 도우미.lnk" "$INSTDIR\talk.exe"
  CreateShortCut "$SMPROGRAMS\모두의 AI 도우미\이음큐브 도우미.lnk" "$INSTDIR\ieum.exe"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  WriteRegStr HKCU "${KEY}" "DisplayName" "모두의 AI 도우미 (비공식)"
  WriteRegStr HKCU "${KEY}" "DisplayIcon" "$INSTDIR\all.exe"
  WriteRegStr HKCU "${KEY}" "DisplayVersion" "1.0.0"
  WriteRegStr HKCU "${KEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
SectionEnd
Section "Uninstall"
  SetShellVarContext current
  Delete "$SMPROGRAMS\모두의 AI 도우미\A.ll 도우미.lnk"
  Delete "$SMPROGRAMS\모두의 AI 도우미\톡톡박사 도우미.lnk"
  Delete "$SMPROGRAMS\모두의 AI 도우미\이음큐브 도우미.lnk"
  RMDir "$SMPROGRAMS\모두의 AI 도우미"
  Delete "$INSTDIR\all.exe"
  Delete "$INSTDIR\talk.exe"
  Delete "$INSTDIR\ieum.exe"
  Delete "$INSTDIR\Microsoft.Web.WebView2.Core.dll"
  Delete "$INSTDIR\Microsoft.Web.WebView2.WinForms.dll"
  Delete "$INSTDIR\WebView2Loader.dll"
  Delete "$INSTDIR\LICENSE.txt"
  Delete "$INSTDIR\NOTICE.txt"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "${KEY}"
SectionEnd
