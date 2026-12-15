using System;
using System.Drawing;
using System.Windows.Forms;
using System.Diagnostics;
using System.IO;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

internal sealed class AssistantWindow : Form {
    readonly WebView2 view = new WebView2 { Dock = DockStyle.Fill };
    readonly ToolStrip bar = new ToolStrip { GripStyle = ToolStripGripStyle.Hidden, Padding = new Padding(6) };
    readonly ToolStripLabel origin = new ToolStripLabel();
    readonly ToolStripDropDownButton prompts = new ToolStripDropDownButton("질문 복사");
    readonly Timer timer = new Timer { Interval = 2000 };

    [STAThread] static void Main() {
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        Application.Run(new AssistantWindow());
    }
    static void Open(string url) {
        Process.Start(new ProcessStartInfo(url) { UseShellExecute = true });
    }
    AssistantWindow() {
        Text = Service.Name + " 도우미 · 비공식";
        Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        Size = new Size(1120,800);
        MinimumSize = new Size(780,520);
        StartPosition = FormStartPosition.CenterScreen;
        Controls.Add(view);
        Controls.Add(bar);
        bar.Items.Add("뒤로",null,(s,e)=>{ if (view.CanGoBack) view.GoBack(); });
        bar.Items.Add("홈",null,(s,e)=>{ if(view.CoreWebView2!=null) view.Source=new Uri(Service.Home); });
        bar.Items.Add("새로고침",null,(s,e)=>{ if(view.CoreWebView2!=null) view.Reload(); });
        bar.Items.Add(origin);
        timer.Tick += (s,e)=>{ timer.Stop(); prompts.Text="질문 복사"; };
        foreach (var prompt in Service.Prompts) {
            prompts.DropDownItems.Add(prompt[0],null,(s,e)=>{
                try { Clipboard.SetText(prompt[1]); prompts.Text="복사 완료"; }
                catch (System.Runtime.InteropServices.ExternalException) { prompts.Text="다시 시도"; }
                timer.Stop(); timer.Start();
            });
        }
        bar.Items.Add(prompts);
        bar.Items.Add("실전 팁",null,(s,e)=>Open(Service.Guide));
        bar.Items.Add("브라우저에서 열기",null,(s,e)=>Open(Service.Home));
        Shown += Initialize;
    }
    async void Initialize(object sender,EventArgs args) {
        try {
            var data = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                                      "AI4AllHelper","Profiles",Service.Id);
            var env = await CoreWebView2Environment.CreateAsync(null,data);
            await view.EnsureCoreWebView2Async(env);
            var core = view.CoreWebView2;
            core.Settings.AreHostObjectsAllowed = false;
            core.Settings.IsWebMessageEnabled = false;
            core.NavigationStarting += (s,e)=>{
                Uri u;
                if (!Uri.TryCreate(e.Uri,UriKind.Absolute,out u) || u.Scheme!=Uri.UriSchemeHttps) e.Cancel=true;
            };
            core.SourceChanged += (s,e)=>{ origin.Text=new Uri(core.Source).IdnHost; };
            core.NavigationCompleted += (s,e)=>{ if(!e.IsSuccess) origin.Text="연결 확인 필요"; };
            core.Navigate(Service.Home);
        } catch(Exception) {
            if (IsDisposed) return;
            if (MessageBox.Show("앱 창을 열 수 없습니다. Microsoft Edge WebView2 런타임 설치를 확인하세요. 공식 사이트를 기본 브라우저에서 열까요?",Text,MessageBoxButtons.YesNo)==DialogResult.Yes)
                Open(Service.Home);
            Close();
        }
    }
}
