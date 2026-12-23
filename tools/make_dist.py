# -*- coding: utf-8 -*-
r"""라스트 브롱크스 배포 묶음(파워풀 S tools/make_dist.py 옮김) — dist/LastBronx_KR_<VER>/ : 디스크 1·2 의 트랙 1·2 xdelta + xdelta.exe + readme.txt(CP949) + 한글패치_적용.bat(CP949)
  검증: 원본 트랙 → xdelta 적용 → md5 = 빌드 결과(build/d1·d2) md5.   python tools/make_dist.py [--readme]"""
import hashlib, os, shutil, subprocess, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)

VER = 'v0.9'
XDELTA = r'C:\claude\utils\xdelta.exe'
ROMS = r'D:\hospi\My Documents\한글패치\SS\ss'
NAME = 'LastBronx_KR_' + VER
TITLE = '라스트 브롱크스 (Last Bronx, 세가 새턴 일본판 디스크 2장) 한글 패치 ' + VER
DISCS = [(1, 24, (1, 2)), (2, 24, (1, 2))]       # (장, 트랙 수, 패치할 트랙)


def rom(n):
    return {1: 'Last Bronx (Japan) (Disc 1) (Arcade Disc)', 2: 'Last Bronx (Japan) (Disc 2) (Special Disc)'}[n]


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''):
            h.update(b)
    return h.hexdigest().upper()


HEAD = """{tracks}개의 트랙으로 이루어진 {rom} (Track {t:02d}).bin 의
트랙 {t}번에 패치하시면 됩니다.

원본md5 : {o}
패치md5 : {d}

입니다.
"""

BODY = """

[ 적용 방법 ]

  1) 원본 트랙 파일을 이 폴더에 복사
{bins}
  2) 한글패치_적용.bat 실행 → 이름 끝에 [KR] 이 붙은 파일이 만들어집니다
  3) 만든 파일에서 [KR] 을 떼어 원본 트랙 자리에 넣고, 나머지 트랙과 cue 는 그대로 쓰세요
     (디스크 1 의 트랙 2 는 동영상 자막 때문에 원본보다 커집니다. cue 는 고치지 않아도 됩니다)

  직접 적용:
    xdelta.exe -d -s "원본 트랙" "패치 파일" "결과 파일"
  (Delta Patcher 같은 xdelta3 GUI 도구로 적용해도 됩니다. 원본이 다르면 xdelta 가 적용을 거부합니다.)


[ 바뀌는 것 ]

  디스크 1 (아케이드 디스크)
  - 메뉴·옵션·저장 안내 등 그림 글자
  - 등장·승리 대사 음성 자막
  - 오프닝 노래 가사 자막, 엔딩 동영상 9편 자막

  디스크 2 (스페셜 디스크)
  - 도장·교실·자기소개 코너의 메뉴와 그림 글자
  - 기술표와 기술 이름 전부
  - 교실·도장·자기소개·등장·승리 대사 음성 자막


[ 알려진 점 ]

  - 음성은 원본(일본어) 그대로입니다.
  - 오프닝 가사는 노래를 듣고 받아쓴 것이라 원래 가사와 조금 다를 수 있습니다.
  - 팀 엠블럼 무늬 속 한자와 스태프 롤은 원문 그대로 두었습니다.
  - 이상한 곳이 있으면 알려 주세요.
"""

BAT = r"""@echo off
chcp 949 >nul
set "XD=%~dp0xdelta.exe"
set DONE=0
{blocks}
if "%DONE%"=="0" (
  echo   [오류] 원본 트랙 파일을 이 폴더에 넣어 주세요 - readme 참고.
  pause & exit /b 1
)
echo   완료
pause
"""

BLOCK = r"""if exist "%~dp0{bin}" (
  "%XD%" -d -f -s "%~dp0{bin}" "%~dp0{patch}" "%~dp0{kbin}"
  if errorlevel 1 (
    echo   [오류] 디스크 {n} 트랙 {t} 패치 실패 - 원본이 다를 수 있습니다 - readme 의 원본md5 확인.
    pause & exit /b 1
  )
  echo   디스크 {n} 트랙 {t}: "{kbin}"
  set DONE=1
)
"""


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    d = os.path.join(ROOT, 'dist', NAME)
    only = '--readme' in sys.argv
    if not only:
        os.makedirs(d, exist_ok=True)
    heads, blocks, bins = [], [], []
    for n, tracks, pts in DISCS:
        for t in pts:
            b = '%s (Track %02d).bin' % (rom(n), t)
            src = os.path.join(ROMS, rom(n), b); out = os.path.join(ROOT, 'build', 'd%d' % n, b)
            patch = '%s_Disc%d_Track%02d.xdelta' % (NAME, n, t); pp = os.path.join(d, patch)
            if not only: subprocess.run([XDELTA, '-e', '-A', '-9', '-f', '-s', src, out, pp], check=True)
            chk = os.path.join(d, '_check.bin')
            subprocess.run([XDELTA, '-d', '-f', '-s', src, pp, chk], check=True)
            o, want, got = md5(src), md5(out), md5(chk)
            os.remove(chk)
            assert got == want, ('패치 적용 결과가 빌드와 다름', n, t, got, want)
            heads.append(HEAD.format(tracks=tracks, rom=rom(n), t=t, o=o, d=want))
            kbin = '%s (Track %02d) [KR].bin' % (rom(n), t)
            blocks.append(BLOCK.format(bin=b, patch=patch, kbin=kbin, n=n, t=t))
            bins.append('       "%s"' % b)
            print('%d장 트랙 %d 원본md5 %s → 패치md5 %s · %s %d B' % (n, t, o, want, patch, os.path.getsize(pp)))
    shutil.copy2(XDELTA, os.path.join(d, 'xdelta.exe'))
    readme = TITLE + '\n' + '=' * 60 + '\n\n' + '\n\n'.join(heads) + BODY.format(bins='\n'.join(bins))
    open(os.path.join(d, 'readme.txt'), 'wb').write(readme.replace('\n', '\r\n').encode('cp949'))
    open(os.path.join(d, '한글패치_적용.bat'), 'wb').write(BAT.format(blocks=''.join(blocks)).replace('\n', '\r\n').encode('cp949'))
    z = os.path.join(ROOT, 'dist', NAME + '.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(os.listdir(d)):
            zf.write(os.path.join(d, f), NAME + '/' + f)
    print('✅', d)
    for f in sorted(os.listdir(d)):
        print('  %-56s %12d' % (f, os.path.getsize(os.path.join(d, f))))
    print('  zip %s %d B · md5 %s' % (os.path.basename(z), os.path.getsize(z), md5(z)))


if __name__ == '__main__':
    main()
