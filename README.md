# by-asome-posts

by_asome(살림·육아 꿀템 연구소) 블로그 원고·이미지 공용 창고 (공개 페이지).
토코가 매일 06시·12시 회차의 원고를 올리고, 네이버 버드(Bird)가 꺼내 씁니다.
개인정보(실명·주소·전화번호·계좌 등)는 넣지 않습니다.

## 주소

- 목록(루트): https://tttttttttoko.github.io/by-asome-posts/
- 데이터: https://tttttttttoko.github.io/by-asome-posts/posts.json
- raw: https://raw.githubusercontent.com/tttttttttoko/by-asome-posts/main/

## 폴더 구조

```
index.html                      # 루트 목록 (정적 HTML, 최신 글이 맨 위)
posts.json                      # 전체 글 목록 (최신순)
posts/
  2026-12-22-06/
    index.html                  # 글 페이지 (제목 3안·원고·해시태그·이미지 6장·복사 버튼)
    meta.json                   # 날짜·회차·상태·제품명·search_keyword·titles(3안)·images
    titles.txt                  # 제목 후보 3안 (한 줄씩)
    post.txt                    # 원고 전문 (클린 텍스트, 제목 후보 섹션 없음)
    01.jpg ~ 06.jpg             # 본문 [사진 1]~[사진 6] 자리에 순서대로 넣는 이미지
scripts/build.py                # posts.json·index.html 다시 만드는 스크립트
```

## 버드(Bird)가 읽는 순서

1. 목록 주소 `https://tttttttttoko.github.io/by-asome-posts/` 를 연다.
2. 맨 위 "가장 최신 글" 카드에서 `글 페이지`, `post.txt`, `meta.json`, `01.jpg`~`06.jpg` 주소를 확인한다.
3. `meta.json`의 `search_keyword`로 네이버 쇼핑 커넥트 '상품 찾기'에서 상품을 찾고,
   `titles`(후킹형·검색형·질문형 3안) 중 하나를 골라 `post.txt` 원고에 붙인다.
4. 같은 폴더의 `01.jpg`~`06.jpg`를 내려받아 `[사진 1]`~`[사진 6]` 자리에 넣는다.

## 새 글 올리기 · 배포 (GitHub Pages)

- GitHub Pages 는 **`gh-pages` 브랜치 루트(`/`)** 를 서빙합니다. `main` 이 원본이고 `gh-pages` 는 같은 내용의 미러입니다.
- 새 회차를 올릴 때:

```bash
# 1) posts/<YYYY-MM-DD-HH>/ 에 post.txt, 01.jpg~06.jpg, meta.json 추가
python3 scripts/build.py          # posts.json, index.html 다시 생성

# 2) main 과 gh-pages 를 함께 갱신 (둘 다 push 해야 Pages 에 반영됨)
git add -A && git commit -m "Add <YYYY-MM-DD-HH> post"
git push origin main
git push origin main:gh-pages     # gh-pages 가 뒤처졌으면: git push -f origin main:gh-pages
```

- `gh-pages` 에 push 되면 1분 안에 Pages 가 자동으로 다시 빌드됩니다.
- (참고) Pickle GitHub App 토큰은 Pages 설정 API·워크플로 파일 push 권한이 없어서, Pages 활성화는 `gh-pages` 브랜치 push 로 자동 개통했습니다.
  저장소 설정 `Settings → Pages` 에서 Branch 를 `main` 으로 바꾸면 앞으로 `main` push 만으로도 반영됩니다.
