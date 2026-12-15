import Cocoa
import WebKit

let testMode = CommandLine.arguments.contains("--smoke-test")
let config = Bundle.main.infoDictionary!
let home = URL(string: config["StartURL"] as! String)!
let label = config["CFBundleName"] as! String
let prompts = config["Prompts"] as! [[String]]
let guide = URL(string: config["GuideURL"] as! String)!

final class Browser: NSObject, NSApplicationDelegate, WKNavigationDelegate, WKUIDelegate, NSWindowDelegate {
    var window: NSWindow!
    var web: WKWebView!
    var popups: [NSWindow] = []
    let host = NSTextField(labelWithString: "")
    let snippets = NSPopUpButton(frame:.zero, pullsDown:true)
    func applicationDidFinishLaunching(_ notification: Notification) {
        let menu = NSMenu()
        func submenu(_ name:String, _ entries:[(String, Selector, String)]) {
            let item = menu.addItem(withTitle:name, action:nil, keyEquivalent:"")
            item.submenu = NSMenu(title:name)
            for (text,action,key) in entries {
                item.submenu!.addItem(withTitle:text, action:action, keyEquivalent:key)
            }
        }
        submenu(label,[("종료",#selector(NSApplication.terminate(_:)),"q")])
        submenu("편집",[("실행 취소",Selector(("undo:")),"z"),("잘라내기",#selector(NSText.cut(_:)),"x"),("복사",#selector(NSText.copy(_:)),"c"),("붙여넣기",#selector(NSText.paste(_:)),"v"),("모두 선택",#selector(NSText.selectAll(_:)),"a")])
        submenu("창",[("닫기",#selector(NSWindow.performClose(_:)),"w"),("최소화",#selector(NSWindow.performMiniaturize(_:)),"m")])
        NSApp.mainMenu = menu
        window = newWindow(width:1100, height:760)
        window.minSize = NSSize(width:740,height:500)
        let cfg = WKWebViewConfiguration()
        if testMode { cfg.websiteDataStore = .nonPersistent() }
        web = makeView(cfg)
        let root = window.contentView!
        func action(_ title:String,_ fn:Selector)->NSButton { NSButton(title:title,target:self,action:fn) }
        snippets.addItem(withTitle:"질문 복사")
        for pair in prompts { snippets.addItem(withTitle:pair[0]) }
        snippets.target = self
        snippets.action = #selector(copyPrompt)
        host.lineBreakMode = .byTruncatingMiddle
        host.setContentCompressionResistancePriority(.defaultLow,for:.horizontal)
        let bar = NSStackView(views:[action("←",#selector(back)),action("홈",#selector(start)),action("새로고침",#selector(refresh)),host,snippets,action("실전 팁",#selector(tips)),action("브라우저에서 열기",#selector(external))])
        bar.spacing=8
        for view in [bar,web!] as [NSView] {
            view.translatesAutoresizingMaskIntoConstraints=false
            root.addSubview(view)
        }
        NSLayoutConstraint.activate([
            bar.topAnchor.constraint(equalTo:root.topAnchor,constant:8),
            bar.leadingAnchor.constraint(equalTo:root.leadingAnchor,constant:12),
            bar.trailingAnchor.constraint(equalTo:root.trailingAnchor,constant:-12),
            web.leadingAnchor.constraint(equalTo:root.leadingAnchor),
            web.trailingAnchor.constraint(equalTo:root.trailingAnchor),
            web.topAnchor.constraint(equalTo:bar.bottomAnchor,constant:8),
            web.bottomAnchor.constraint(equalTo:root.bottomAnchor)])
        if !testMode {
            window.makeKeyAndOrderFront(nil)
            NSApp.activate(ignoringOtherApps:true)
        } else {
            DispatchQueue.main.asyncAfter(deadline:.now()+25) { exit(2) }
        }
        start()
    }
    func newWindow(width:CGFloat,height:CGFloat)->NSWindow {
        let win = NSWindow(contentRect:NSRect(x:0,y:0,width:width,height:height),styleMask:[.titled,.closable,.miniaturizable,.resizable],backing:.buffered,defer:false)
        win.title=label+" · 비공식"
        win.isReleasedWhenClosed=false
        win.delegate=self
        win.center()
        return win
    }
    func makeView(_ cfg:WKWebViewConfiguration)->WKWebView {
        let v = WKWebView(frame:.zero,configuration:cfg)
        v.navigationDelegate=self
        v.uiDelegate=self
        v.allowsBackForwardNavigationGestures=true
        return v
    }
    @objc func start(){ web.load(URLRequest(url:home)) }
    @objc func back(){ if web.canGoBack { web.goBack() } }
    @objc func refresh(){ if web.url == nil { start() } else { web.reload() } }
    @objc func external(){ NSWorkspace.shared.open(home) }
    @objc func tips(){ NSWorkspace.shared.open(guide) }
    @objc func copyPrompt(){
        let index = snippets.indexOfSelectedItem - 1
        guard prompts.indices.contains(index) else { return }
        NSPasteboard.general.clearContents()
        NSPasteboard.general.setString(prompts[index][1],forType:.string)
        snippets.item(at:0)?.title="복사 완료"
        DispatchQueue.main.asyncAfter(deadline:.now()+2) { self.snippets.item(at:0)?.title="질문 복사" }
    }
    func webView(_ v:WKWebView, decidePolicyFor action:WKNavigationAction, decisionHandler:@escaping (WKNavigationActionPolicy)->Void){
        let url=action.request.url
        decisionHandler(url?.scheme=="https" || url?.absoluteString=="about:blank" || action.targetFrame?.isMainFrame==false ? .allow : .cancel)
    }
    func webView(_ v:WKWebView,didCommit navigation:WKNavigation!){
        if v===web { host.stringValue=v.url?.host ?? "" }
        else { v.window?.title=v.url?.host ?? "비공식" }
    }
    func webView(_ v:WKWebView,didFinish navigation:WKNavigation!){
        guard testMode && v===web else { return }
        print(label, v.url?.host ?? "", v.title ?? "", prompts.count)
        exit(v.url?.scheme=="https" && !(v.title ?? "").isEmpty && prompts.count>=2 ? 0 : 1)
    }
    func webView(_ v:WKWebView,didFailProvisionalNavigation navigation:WKNavigation!,withError error:Error){
        if (error as NSError).code != NSURLErrorCancelled && v===web { host.stringValue="연결 실패 · 브라우저에서 열어 보세요" }
    }
    func webView(_ v:WKWebView,createWebViewWith configuration:WKWebViewConfiguration,for action:WKNavigationAction,windowFeatures:WKWindowFeatures)->WKWebView? {
        guard action.targetFrame == nil else { return nil }
        let popup = newWindow(width:620,height:720)
        let child = makeView(configuration)
        popup.contentView=child
        popups.append(popup)
        popup.makeKeyAndOrderFront(nil)
        return child
    }
    func webViewDidClose(_ v:WKWebView){ if v !== web { v.window?.close() } }
    func webView(_ v:WKWebView,runOpenPanelWith parameters:WKOpenPanelParameters,initiatedByFrame frame:WKFrameInfo,completionHandler:@escaping ([URL]?)->Void) {
        let panel=NSOpenPanel()
        panel.allowsMultipleSelection=parameters.allowsMultipleSelection
        completionHandler(panel.runModal() == .OK ? panel.urls : nil)
    }
    func webView(_ v:WKWebView,runJavaScriptAlertPanelWithMessage message:String,initiatedByFrame frame:WKFrameInfo,completionHandler:@escaping ()->Void) {
        let alert=NSAlert()
        alert.messageText=frame.securityOrigin.host
        alert.informativeText=message
        alert.runModal()
        completionHandler()
    }
    func webView(_ v:WKWebView,runJavaScriptConfirmPanelWithMessage message:String,initiatedByFrame frame:WKFrameInfo,completionHandler:@escaping (Bool)->Void) {
        let alert=NSAlert()
        alert.messageText=frame.securityOrigin.host
        alert.informativeText=message
        alert.addButton(withTitle:"확인")
        alert.addButton(withTitle:"취소")
        completionHandler(alert.runModal() == .alertFirstButtonReturn)
    }
    func windowWillClose(_ note:Notification){
        if let win=note.object as? NSWindow {
            if win===window { NSApp.terminate(nil) }
            popups.removeAll { $0===win }
        }
    }
}
let app=NSApplication.shared
let delegate=Browser()
app.setActivationPolicy(testMode ? .prohibited : .regular)
app.delegate=delegate
app.run()
