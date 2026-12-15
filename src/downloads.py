import publications as docs
release='https://github.com/leejongyoung/AI4All/releases/download/'
labels={
'ko':('앱과 확장 프로그램','비공식 도우미로 질문을 복사해 세 서비스에서 써 보세요.','개발자 모드로 ZIP을 풀어 설치','macOS 14 이상 · 공증되지 않음','Windows x64 · WebView2 필요 · 미서명 시험판','설치 방법과 제한','확장 프로그램 개인정보 처리방침'),
'en':('Desktop apps and extension','Unofficial Korean-language tools for copying prompts and opening each service.','Unzip and load in developer mode','macOS 14+ · Not notarized','Windows x64 · WebView2 · Unsigned preview','Setup and limitations','Extension privacy policy'),
'ja':('アプリと拡張機能','韓国語の非公式ツールです。質問をコピーして各サービスで使えます。','ZIPを展開して開発者モードで追加','macOS 14以上・未公証','Windows x64・WebView2必須・未署名試用版','導入方法と制限','拡張機能のプライバシー方針'),
'zh-hans':('应用与扩展程序','非官方韩语工具，可复制问题并打开各项服务。','解压后在开发者模式加载','macOS 14 以上，未经公证','Windows x64，需 WebView2，未签名测试版','安装方法与限制','扩展程序隐私政策'),
'zh-hant':('應用程式與擴充功能','非官方韓語工具，可複製問題並開啟各項服務。','解壓縮後以開發人員模式載入','macOS 14 以上，未經公證','Windows x64，需 WebView2，未簽署測試版','安裝方式與限制','擴充功能隱私權政策')}
devices = {
    'Chrome · Edge': '<rect x="3" y="5" width="34" height="29" rx="4" fill="#c8deff"/><path d="M3 14h34M9 10h1m4 0h1M17 20l-4 4 4 4m6-8 4 4-4 4"/>',
    'macOS': '<rect x="6" y="6" width="28" height="22" rx="3" fill="#ffe67b"/><path d="M2 28h36q-1 6-6 6H8q-5 0-6-6ZM15 17q5 7 10 0" fill="white"/>',
    'Windows': '<rect x="3" y="4" width="34" height="24" rx="3" fill="#ffc4d9"/><path d="M20 28v7m-8 0h16M3 22h34"/>'
}

def downloads(code):
    title,description,*rest=labels[code]
    files=[('Chrome · Edge','v1.0.1','Chrome.zip'),('macOS','v1.0.0','macOS.dmg'),('Windows','v1.0.0','Windows-x64.exe')]
    items=''.join(f'<a href="{release}{version}/AI4All-{file}"><strong><svg aria-hidden="true" viewBox="0 0 40 40">{devices[name]}</svg>{name}<i aria-hidden="true">↓</i></strong><span>{note}</span></a>' for (name,version,file),note in zip(files,rest))
    return f'''<section id="download" class="wrap block"><h2><span class="burst">✳</span>{title}</h2><p>{description}</p>
<div class="downloads">{items}</div><div class="policies"><a href="https://github.com/leejongyoung/AI4All/tree/main/clients">{rest[-2]} ↗</a> · <a href="{docs.file(code,'privacy')}">{rest[-1]}</a> · <a href="{docs.file(code,'releases')}">{docs.content(code)[0][0]}</a></div></section>'''
