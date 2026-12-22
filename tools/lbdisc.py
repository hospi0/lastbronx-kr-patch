# 라스트 브롱크스 디스크 읽기: 트랙 1(MODE1) + 트랙 2(MODE2 XA) 를 LBA 로 이어 읽는다
import iso9660
R='D:/hospi/My Documents/한글패치/SS/ss/'
NAME={1:'Last Bronx (Japan) (Disc 1) (Arcade Disc)',2:'Last Bronx (Japan) (Disc 2) (Special Disc)'}
class Disc(iso9660.Iso):
    def __init__(s,n):
        super().__init__(R+'%s/%s (Track 01).bin'%(NAME[n],NAME[n])); s.n1=s.nsec
        s.f2=open(R+'%s/%s (Track 02).bin'%(NAME[n],NAME[n]),'rb'); s.f2.seek(0,2); s.nsec+=s.f2.tell()//2352
    def raw(s,l):
        f,k=(s.f,l) if l<s.n1 else (s.f2,l-s.n1); f.seek(k*2352); return f.read(2352)
    def sector(s,l):
        r=s.raw(l)
        if r[15]==1: return r[16:2064]
        return r[24:2348] if r[18]&0x20 else r[24:2072]      # form2 = 2324
    def form2(s,l): r=s.raw(l); return r[15]==2 and bool(r[18]&0x20)
