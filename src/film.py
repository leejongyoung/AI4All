
copy = {
'ko': ('한국어','질문부터 답변 알림까지','예문을 내 상황에 맞게 바꾸고, 답변이 오면 알림을 눌러 대화로 돌아가세요.','답변 알림은 Chrome 확장 프로그램 v1.1.0부터 지원해요.'),
'en': ('English','From prompt to reply','Personalize a sample question, then click the notification to return to the conversation.','Reply alerts require Chrome extension v1.1.0 or later.'),
'ja': ('日本語','質問から回答通知まで','質問例を自分に合わせて書き換えて、回答が届いたら通知から会話に戻れます。','回答通知はChrome拡張機能 v1.1.0以降に対応しています。'),
'zh-hans': ('简体中文','从提问到收到回复','按自己的情况修改示例问题，收到回复后，点击通知即可回到对话。','回复通知需要 Chrome 扩展程序 v1.1.0 或更高版本。'),
'zh-hant': ('繁體中文','從提問到收到回覆','依照自己的需求修改範例問題，收到回覆後，點選通知即可回到對話。','回覆通知需要 Chrome 擴充功能 v1.1.0 或更新版本。')
}

def film(code):
    _,title,desc,note = copy[code]
    tracks = ''.join(f'<track kind="subtitles" src="promo-{key}.vtt" srclang="{key}" label="{val[0]}"{" default" if key==code and key!="ko" else ""}>' for key,val in copy.items())
    return f"""<section class="wrap block" id="film"><div class="film">
<div><b>Chrome · 0:20</b><h2 id="film-title">{title}</h2><p>{desc}</p><small>{note}</small></div>
<video aria-labelledby="film-title" width="1280" height="720" controls playsinline preload="none" poster="promo.jpg" src="promo.mp4">{tracks}</video>
</div></section>"""

watch = {'ko':'영상 보기','en':'Watch video','ja':'動画を見る','zh-hans':'观看视频','zh-hant':'觀看影片'}

def spotlight(code):
    return f"""<div class="spotlight">
<img src="bloom.webp" width="1000" height="1000" fetchpriority="high" alt="">
<a href="#film" class="watch" id="watch"><span aria-hidden="true"></span>{watch[code]} <time datetime="PT20S">0:20</time></a>
</div>"""
