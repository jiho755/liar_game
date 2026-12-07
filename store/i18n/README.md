# store/i18n

- `words_en.json`: English word list. Keys are the Korean category names (same as `WORDS` in `index.html`); `_categories` maps them to the English display names (kept in sync with `I18N.en` `cat.*`). The same data is embedded in `index.html` between `/*WORDS_EN_START*/` and `/*WORDS_EN_END*/` (keyed by internal category ids) — keep both in sync.
- `words_en_review.md`: translator's notes from the first pass. It predates the review fixes, so some chosen English names there are outdated; the JSON/`index.html` are the source of truth.
- Hymns (`찬양 제목` / `hymns`) are NOT index-aligned with the Korean list any more: the English list was rebuilt from well-known English hymns and worship songs (100 entries). The other categories are still positionally aligned with the Korean arrays, except for the explicit replacements listed in the review.
- Numbers followed by a space inside a word (e.g. `1 Samuel`, `3,000 Baptized`) use a non-breaking space (` `) so the number never wraps onto its own line.
- The internal mode id `fool` is kept; its English label is "Undercover".

## 구절 본문 (VERSES)
- 정답 화면에 구절 본문을 보여준다. 한국어는 **개역한글**(1961, 저작권 만료), 영어는 **KJV**(퍼블릭 도메인). 개역개정·새번역 등 대한성서공회 저작권 역본은 쓰지 않는다.
- index.html 의 `/*VERSES_START*/ … /*VERSES_END*/` 블록은 `store/i18n/build_verses.py` 가 만든다 (`store/i18n/verses.json` 은 같은 내용의 사본).
- 구절 표기(WORDS / WORDS_EN 의 두 번째 값)를 바꾸거나 단어를 추가하면 스크립트를 다시 돌린다:
  `python3 store/i18n/build_verses.py <thiagobodruk/bible 저장소 경로>` (ko_krv.json, en_kjv.json 사용)
- 스크립트가 한/영 구절 표기가 같은 구절을 가리키는지 검사하고, 한 번에 보여줄 분량(한국어 약 300자·영어 약 450자)에서 자른다.
