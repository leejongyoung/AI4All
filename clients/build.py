"""Build on macOS. Inputs and output stay outside the source tree."""
from pathlib import Path
import os, sys, json, subprocess, plistlib, shutil, zipfile, tempfile, hashlib
src = Path(__file__).resolve().parent
site = src.parent if (src.parent/'src/ko.json').exists() else src.parent/'site'
cache = Path(os.environ['B']).resolve()
out = Path(os.environ['D']).resolve()
out.mkdir(exist_ok=True,parents=True)
services=json.loads((src/'services.json').read_text())
lessons=json.loads((site/'src/ko.json').read_text())['lessons']
topics=json.loads((site/'src/topics.json').read_text())
version='1.0.0'
guide='https://leejongyoung.github.io/AI4All/guide.html'
for i,s in enumerate(services,1):
    s['prompts']=[[lessons[k][0],lessons[k][2]] for k,v in topics.items() if v==i]
    s['guide']=guide+'#'+next(k for k,v in topics.items() if v==i)
def run(*args,**kwargs):
    subprocess.run([str(v) for v in args],check=True,**kwargs)
def image(key,size,dest):
    run('magick',src/'icons'/f'{key}.png','-resize',f'{size}x{size}',dest)
def mac(work):
    root=work/'install'
    root.mkdir()
    (root/'Applications').symlink_to('/Applications')
    (root/'안내.txt').write_text('비공식 웹 도우미입니다. 필요한 앱을 Applications로 드래그하세요. 개발자 공증이 없어 실행이 제한될 수 있습니다. 로그인이 지원되지 않으면 브라우저에서 열기를 사용하세요.')
    for arch in ['arm64','x86_64']:
        run('swiftc','-target',arch+'-apple-macos14.0','-O',src/'mac/main.swift','-o',work/arch)
    for s in services:
        key=s['id']
        name=s['name']+' 도우미'
        bundle=root/(name+'.app')
        contents=bundle/'Contents'
        res=contents/'Resources'
        res.mkdir(parents=True)
        (contents/'MacOS').mkdir()
        run('lipo','-create',work/'arm64',work/'x86_64','-output',contents/'MacOS/HelperApp')
        icon=work/(key+'.iconset')
        icon.mkdir()
        for n in [16,32,128,256,512]:
            for scale in [1,2]:
                suffix='' if scale==1 else '@2x'
                image(key,n*scale,icon/f'icon_{n}x{n}{suffix}.png')
        run('iconutil','-c','icns',icon,'-o',res/'Service.icns')
        data=dict(CFBundleIdentifier='io.github.leejongyoung.ai4all.'+key,CFBundleName=name,CFBundleDisplayName=name,CFBundleExecutable='HelperApp',CFBundleIconFile='Service',CFBundleVersion='1',CFBundleShortVersionString=version,LSMinimumSystemVersion='14.0',CFBundlePackageType='APPL',NSHighResolutionCapable=True,StartURL=s['url'],GuideURL=s['guide'],Prompts=s['prompts'])
        (contents/'Info.plist').write_bytes(plistlib.dumps(data))
        run('codesign','--force','--sign','-',bundle)
        run('codesign','--verify','--strict',bundle)
    run('hdiutil','create','-ov','-volname','모두의 AI 도우미 (비공식)','-srcfolder',root,'-format','UDZO',out/'AI4All-macOS.dmg')
    run('hdiutil','verify',out/'AI4All-macOS.dmg')
    for exe in root.glob('*.app/Contents/MacOS/HelperApp'):
        print('smoke',exe,subprocess.run([exe,'--smoke-test'],timeout=32).returncode,flush=True)
def extension(work):
    root=work/'extension'
    root.mkdir()
    for name in ('manifest.json','popup.css','popup.html','popup.js','settings.css',
                 'settings.html','settings.js','worker.js','observe.js','permissions.js'):
        shutil.copyfile(src/'extension'/name,root/name)
    for s in services:
        image(s['id'],128,root/(s['id']+'.png'))
    for n in (16,32,48,128):
        if n == 128:
            run('magick',src/'icons/guide.png','-resize','114x114','-gravity','center',
                '-background','none','-extent','128x128',root/'icon128.png')
        else:
            image('guide',n,root/f'icon{n}.png')
    entries = [dict(s, guides=[guide+'#'+k for k,v in topics.items() if v==i])
               for i,s in enumerate(services,1)]
    (root/'services.js').write_text('const services = '+json.dumps(entries,ensure_ascii=False,indent=2)+';\n')
    with zipfile.ZipFile(out/'AI4All-Chrome.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(root.iterdir()):
            z.write(f,f.name)

def win(work):
    lib=cache/'microsoft.web.webview2'
    net=cache/'microsoft.netframework.referenceassemblies.net48/build/.NETFramework/v4.8'
    nsis=cache/'nsis'
    sdk,loc=subprocess.check_output(['dotnet','--list-sdks'],text=True).strip().splitlines()[-1].split(' [')
    compiler=Path(loc.rstrip(']'))/sdk/'Roslyn/bincore/csc.dll'
    app=work/'app'
    app.mkdir()
    refs=[net/(name+'.dll') for name in ['mscorlib','System','System.Core','System.Drawing','System.Windows.Forms','System.Runtime.Serialization','System.Xml','System.Net.Http']]
    for name in ['Core','WinForms']:
        dll=lib/'lib/net462'/f'Microsoft.Web.WebView2.{name}.dll'
        shutil.copy(dll,app)
        refs.append(dll)
    for f in ['runtimes/win-x64/native/WebView2Loader.dll','LICENSE.txt','NOTICE.txt']:
        shutil.copy(lib/f,app)
    for key in ['guide']+[s['id'] for s in services]:
        run('magick',src/f'icons/{key}.png','-define','icon:auto-resize=256,128,64,48,32,16',work/(key+'.ico'))
    for s in services:
        key=s['id']
        def q(x):return json.dumps(x,ensure_ascii=False)
        code='internal static class Service {\n'
        for prop,val in {'Id':key,'Name':s['name'],'Home':s['url'],'Guide':s['guide']}.items():
            code+=f'public const string {prop} = {q(val)};\n'
        code+='public static readonly string[][] Prompts = { '+','.join('new string[]{'+q(a)+','+q(b)+'}' for a,b in s['prompts'])+' }; }'
        (work/'Service.cs').write_text(code)
        run('dotnet',compiler,'-nologo','-target:winexe','-platform:x64','-deterministic','-optimize+','-codepage:65001','-nostdlib+',*[f'-r:{r}' for r in refs],f'-win32icon:{key}.ico',f'-out:app/{key}.exe',src/'windows/App.cs','Service.cs',cwd=work)
    shutil.copy(src/'windows/setup.nsi',work)
    run(nsis/'mac/makensis','-V2','-INPUTCHARSET','UTF8','setup.nsi',cwd=work,env={**os.environ,'NSISDIR':str(nsis)})
    shutil.copy(work/'AI4All-Windows-x64.exe',out)
