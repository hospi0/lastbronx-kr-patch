# 라스트 브롱크스 (Last Bronx, 세가 새턴 일본판 디스크 2장) 한글 패치

- 원본: `Last Bronx (Japan) (Disc 1) (Arcade Disc)` · `(Disc 2) (Special Disc)` 각 24트랙 중 트랙 1·2 에 xdelta 패치 — 적용 방법·md5 는 릴리즈 묶음의 readme.txt
- 바뀌는 것: 메뉴·옵션·저장 안내·기술표·기술 이름 등 그림 글자, 등장·승리·교실·도장·자기소개 음성 자막, 오프닝 노래·엔딩 동영상 9편 자막
- 빌드 순서·기록: docs/00_초기조사.md (원본 디스크 필요) · `python tools/build2.py 1|2 --write` → `python tools/make_dist.py`
