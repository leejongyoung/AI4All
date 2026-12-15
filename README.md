# 모두의 AI 사용 안내서

[홈페이지 열기](https://leejongyoung.github.io/AI4All/) · [공식 사업 안내](https://ai4all.go.kr/) · [공식 서비스 안내](https://ai4all.go.kr/partners.html)

전화와 문자, 카카오톡, 웹 중 익숙한 방식을 선택하면 해당 서비스와 예시 질문을 확인할 수 있습니다. 개인이 만든 비공식 안내 페이지입니다.

## 실전 질문과 설치 파일

[서비스별 질문 6개](https://leejongyoung.github.io/AI4All/guide.html) · [설치 파일과 체크섬](https://github.com/leejongyoung/AI4All/releases) · [사용법과 빌드](clients/README.md) · [릴리스 노트](https://leejongyoung.github.io/AI4All/releases.html) · [이용약관](https://leejongyoung.github.io/AI4All/terms.html) · [개인정보 처리방침](https://leejongyoung.github.io/AI4All/privacy.html)

## 실행과 배포

브라우저에서 `index.html`을 열거나 `python3 -m http.server 8000`을 실행합니다. GitHub Pages가 main 브랜치의 루트를 게시합니다. 서비스 연결 주소는 공식 서비스 안내에서 확인한 뒤 수정하세요.

## 글꼴

GuideSans는 Pretendard 1.3.9에서 이 페이지에 필요한 글자를 추려 이름을 바꾼 글꼴입니다. [SIL Open Font License 1.1](LICENSE.txt)은 글꼴에 적용됩니다.

## 언어와 실전 가이드

| 언어 | 홈 | 실전 가이드 |
| --- | --- | --- |
| 한국어 | [홈](index.html) | [실전 가이드](guide.html) |
| English | [Home](en.html) | [AI playbook](guide-en.html) |
| 日本語 | [ホーム](ja.html) | [AI実践ガイド](guide-ja.html) |
| 简体中文 | [首页](zh-hans.html) | [韩国实战指南](guide-zh-hans.html) |
| 繁體中文 | [首頁](zh-hant.html) | [韓國实战指南](guide-zh-hant.html) |

언어 전환은 페이지별 고정 주소를 사용합니다. 외부 서비스의 언어 및 가입 정책은 제공사에서 확인하세요.

## 콘텐츠 수정

HTML은 생성 결과입니다. Python 3.9 이상에서 추가 패키지 없이 실행할 수 있습니다.

1. 문구를 바꾸려면 `src/ko.json`, `en.json`, `ja.json`, `zh-hans.json`, `zh-hant.json`에서 같은 항목을 수정합니다.
2. 실전 가이드에 글을 더하려면 `src/topics.json`에 영문 소문자 식별자와 주제 번호(1 A.ll, 2 톡톡박사, 3 이음큐브)를 추가합니다. 각 언어의 `lessons`에 같은 식별자로 제목, 사용법, 질문의 배열을 넣습니다. 한국어 질문은 각 언어 페이지에 자동으로 함께 표시합니다. 글 주소는 `guide-en.html#call`처럼 식별자를 붙입니다.
3. 언어를 추가하려면 `src/en.json`을 새 언어 파일로 복사하고 언어 코드, 로케일, 문구를 번역합니다. 파일명은 소문자로 씁니다. 서비스명과 주소를 대조합니다. 문구에는 신뢰할 수 있는 텍스트만 사용하세요.
4. `python3 src/build.py`로 홈, 가이드와 문서 페이지를 생성합니다. 각 언어의 문서 원고는 `src/docs/`에 있습니다. 공유 이미지는 `src/share.html`의 previews 사전에 문구를 넣고 `src/share.html?guide-en`처럼 열어 1200×630으로 캡처합니다. 파일명은 `share-guide-en.png` 형식입니다. 한국어 홈은 `og.png`를 씁니다.
5. `python3 src/check.py`로 링크와 이미지 규격을 확인합니다. 생성한 HTML과 정적 자산을 소스와 함께 커밋합니다.

파란 꽃 로고는 `friends.svg`에서 추출합니다. 로고를 다시 만들 때만 `@resvg/resvg-js`를 설치한 환경에서 `node src/logo.cjs`를 실행하세요.
