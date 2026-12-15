import json
from html import escape
from pathlib import Path
from film import copy

root = Path(__file__).resolve().parent
prompts = json.loads((root/'guide-prompts.txt').read_text())
labels = {
'ko': ['20초씩 따라 해 보세요','가상 사례를 실제 서비스에 입력했어요. 영상 속 질문을 복사해 직접 해 보세요.'],
'en': ['20-second walkthroughs','Real screens, fictional examples. Copy a Korean prompt to try it yourself.'],
'ja': ['20秒で試す使い方','架空の例を実際のサービスに入力しました。動画の韓国語の質問をコピーして試せます。'],
'zh-hans': ['20 秒上手','用虚构案例演示实际操作。复制视频中的韩语问题，自己试一试。'],
'zh-hant': ['20 秒上手','用虛構案例示範實際操作。複製影片中的韓文問題，自己試試看。']}
clips = {
'job': {
'ko':['채용 공고와 내 경험 비교하기','공고는 엑셀 필수, 영어 우대예요.\n내 경험은 엑셀로 재고를 관리한 일이에요.','근거가 없으면 미확인으로 표시해 달라고 하세요.','엑셀은 근거가 있고 영어는 미확인이에요.','미확인은 경험이 없다는 뜻이 아니에요.\n실제 경험이 있다면 구체적으로 적으세요.'],
'en':['Match experience to a job ad','Excel is required. English is a plus.\nI used Excel to track inventory.','Ask for evidence. Mark gaps as unverified.','Excel is supported. English is unverified.','Missing evidence does not mean no experience.\nAdd a real example if you have one.'],
'ja':['求人と経験を照合する','Excel必須、英語歓迎。\nExcelで在庫を管理した経験があります。','根拠がなければ「未確認」と指定します。','Excelは根拠あり、英語は未確認です。','未確認は未経験とは限りません。\n経験があれば具体例を書きましょう。'],
'zh-hans':['对照招聘要求和个人经历','必须会 Excel，英语是加分项。\n我用 Excel 管理过库存。','要求把缺少依据的项目标为“未确认”。','Excel 有依据，英语未确认。','未确认不代表没有经验。\n如有相关经历，请补充实例。'],
'zh-hant':['比對職缺要求與個人經歷','須具備 Excel 能力，英文加分。\n我用 Excel 管理過庫存。','要求將缺乏依據的項目標為「未確認」。','Excel 有依據，英文未確認。','未確認不代表沒有經驗。\n若有相關經歷，請補充實例。']},
'notice': {
'ko':['수정 공지에서 변경점 찾기','이전 공지와 수정 공지를 구분해서 넣으세요.','새 공지에 빠진 건 ‘언급 없음’으로 표시하세요.','시간은 2시에서 3시로, 장소는 1층에서 2층으로 바뀌었어요.','물 지참이 취소됐다고 단정하지 말고\n주최자에게 확인하세요.'],
'en':['Spot changes in a notice','Label the original and revised notices.','Mark missing details as “not mentioned”.','2 pm became 3 pm. Floor 1 became floor 2.','Water was omitted. Ask the organizer\nif you should still bring it.'],
'ja':['お知らせの変更点を探す','変更前と変更後を区別して入力します。','抜けた情報は「記載なし」と指定します。','2時から3時に、1階から2階に変更です。','水の持参について記載がないので、\n主催者に確認しましょう。'],
'zh-hans':['找出通知的改动','分别标注原通知和修改后的通知。','请把缺少的信息标为“未提及”。','两点改为三点，一楼改为二楼。','新通知没提带水。请向组织者确认是否还要带。'],
'zh-hant':['找出通知的變動','分別標註原通知和修改後的通知。','請將省略的資訊標為「未提及」。','兩點改為三點，一樓改為二樓。','新通知沒提到帶水。請向主辦方確認是否還要帶。']},
'price': {
'ko':['할인 요금제의 1년 총액 비교하기','A는 첫 3개월 월 1만 원, 이후 월 3만 원.\nB는 매달 2만 원이에요.','12개월 총액과 차액을 계산식과 함께 물어보세요.','A는 3만 원에 27만 원을 더해 30만 원, B는 24만 원이에요.','1년이면 B가 6만 원 저렴해요.\n실제 요금제는 약정 조건도 확인하세요.'],
'en':['Compare the full year’s cost','A costs ₩10,000 a month for 3 months,\nthen ₩30,000. B costs ₩20,000 a month.','Ask for the 12-month totals and the math.','A totals ₩300,000. B totals ₩240,000.','B saves ₩60,000 a year.\nCheck fees and contract terms too.'],
'ja':['割引プランの年間総額を比較','Aは最初の3か月が月1万ウォン、以降3万。\nBは毎月2万ウォンです。','12か月の総額と差額を計算式付きで聞きます。','Aは30万ウォン、Bは24万ウォンです。','年間でBが6万ウォン安くなります。\n契約条件も確認しましょう。'],
'zh-hans':['比较套餐全年费用','A 前三个月每月 1 万韩元，之后 3 万。\nB 每月 2 万韩元。','请列出全年总额、差额和算式。','A 共 30 万韩元，B 共 24 万韩元。','B 一年省 6 万韩元。也要核对合约条款。'],
'zh-hant':['比較方案全年費用','A 前三個月每月 1 萬韓元，之後 3 萬。\nB 每月 2 萬韓元。','請列出全年總額、差額和算式。','A 共 30 萬韓元，B 共 24 萬韓元。','B 一年省 6 萬韓元。也要核對合約條款。']}}
def gallery(d,code,providers):
    title,note = labels[code]
    buttons,panels='',''
    times=[0,3,8,11,16,20]
    for i,(key,translations) in enumerate(clips.items()):
        idx=2 if i==2 else 0
        name=d['names'][idx]
        buttons+=f'<button id="pick-{key}" aria-controls="clip-{key}" aria-pressed="{str(i==0).lower()}"><span>0{i+1}　{name} · 0:20</span>{translations[code][0]}</button>'
        tracks=''
        for lang,lines in translations.items():
            cues=[f'00:00:{a:02}.000 --> 00:00:{b:02}.000\n{text}' for a,b,text in zip(times,times[1:],lines)]
            path=f'{key}-{lang}.vtt'
            (root.parent/path).write_text('WEBVTT\n\n'+'\n\n'.join(cues)+'\n')
            tracks+=f'<track kind="subtitles" src="{path}" srclang="{lang}" label="{copy[lang][0]}"{" default" if code==lang and lang!="ko" else ""}>'
        panels+=f'''<div id="clip-{key}" class="demo" {"hidden" if i else ""}>
<video aria-labelledby="pick-{key}" controls preload="none" playsinline poster="{key}.webp" src="{key}.mp4" width="1280" height="720">{tracks}</video>
<blockquote lang="ko">{escape(prompts[i][1])}</blockquote>
<a class="try" target="_blank" rel="noopener" href="{providers[idx][1]}">{d['openService'] % name} ↗</a></div>'''
    return f'''<section id="videos" class="block"><h2><span class="burst" aria-hidden="true">✳</span>{title}</h2><p>{note}</p>
<div class="reel"><div class="picks">{buttons}</div>{panels}</div></section>'''
