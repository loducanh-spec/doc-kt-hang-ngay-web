#!/usr/bin/env python3
"""Kiểm tra nhanh trước khi phát hành (chạy qua ./init.sh).
Tự bật máy chủ tĩnh, giả lập Firebase bằng page.route, thử ở 360/390/412 px.
Thoát mã khác 0 nếu có lỗi. Cần: python3, playwright (chromium), node."""
import json, os, re, subprocess, sys, threading, http.server, socketserver, functools
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAIL = []
def check(ok, name, info=''):
    print(('  PASS ' if ok else '  FAIL ') + name + (' — ' + str(info) if info else ''))
    if not ok: FAIL.append(name)

# 1. Dữ liệu Kinh Thánh: 66 sách, 1.189 đoạn, khớp số đoạn với bản 1925
print('== Dữ liệu')
ref = json.load(open(os.path.join(ROOT, 'vie1925.json'), encoding='utf-8'))
shape = [len(b[2]) for b in ref]
check(len(ref) == 66 and sum(shape) == 1189, 'vie1925.json 66 sách / 1189 đoạn')
for f in ['kjv.json', 'krv1961.json', 'lsg1910.json', 'cuvs1919.json']:
    d = json.load(open(os.path.join(ROOT, f), encoding='utf-8'))
    check([len(b[2]) for b in d] == shape, f + ' cùng cấu trúc đoạn')

# 2. Cú pháp JS, phiên bản
print('== Mã nguồn')
html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
js = '\n'.join(re.findall(r'<script>([\s\S]*?)</script>', html))
open('/tmp/_dkt_check.js', 'w', encoding='utf-8').write('new Function(' + json.dumps(js) + ')')
r = subprocess.run(['node', '/tmp/_dkt_check.js'], capture_output=True, text=True)
check(r.returncode == 0, 'JS trong index.html đúng cú pháp', r.stderr[:200])
sw = open(os.path.join(ROOT, 'sw.js'), encoding='utf-8').read()
check(re.search(r"VER='dkt-v\d+'", sw) is not None, 'sw.js có VER dkt-vN')
shares = re.findall(r'navigator\.share\((\{[^)]*\})\)', html)
check(shares and all('title' not in x and 'text' not in x for x in shares), 'chia sẻ ảnh trên web không kèm title/text (iOS gửi thành tin nhắn chữ thừa)', shares)
files = json.loads(re.search(r'const FILES=(\[.*?\]);', sw).group(1))
missing = [f for f in files if f != './' and not os.path.exists(os.path.join(ROOT, f))]
check(not missing, 'mọi file trong sw.js FILES đều tồn tại', missing)

# 3. Chạy thử trên trình duyệt
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT))
PORT = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{PORT}/index.html'
DB = {}
def route(r):
    u = r.request.url
    if 'identitytoolkit' in u or 'securetoken' in u:
        return r.fulfill(status=200, content_type='application/json', body=json.dumps({'localId': 'U1', 'email': 'an@gmail.com', 'idToken': 'T', 'refreshToken': 'R', 'expiresIn': '3600'}))
    if 'firestore' in u:
        if r.request.method == 'GET':
            return r.fulfill(status=200, content_type='application/json', body=json.dumps(DB['U1'])) if 'U1' in DB else r.fulfill(status=404, body='{}')
        DB['U1'] = json.loads(r.request.post_data or '{}'); return r.fulfill(status=200, content_type='application/json', body='{}')
    return r.continue_()

LS = lambda pg, k: pg.evaluate(f"localStorage.getItem('dkt.{k}')")
PLAN = lambda pg: json.loads(LS(pg, 'plan') or '{}')
def overflow(pg, sel):
    return pg.evaluate(f"""[...document.querySelectorAll('{sel}')].filter(e=>e.offsetParent&&e.scrollWidth>e.clientWidth+1).map(e=>e.id||e.className).slice(0,5)""")
def swipe(pg, W, H):
    y = H // 2; pg.mouse.move(W - 30, y); pg.mouse.down()
    for x in range(W - 30, 40, -30): pg.mouse.move(x, y)
    pg.mouse.up(); pg.wait_for_timeout(500)
def home_tab(pg, t): pg.click(f'[data-h={t}]'); pg.wait_for_timeout(300)

with sync_playwright() as p:
    br = p.chromium.launch()
    for W, H in [(360, 760), (390, 844), (412, 880)]:
        print(f'== Màn hình {W}x{H}')
        pg = br.new_page(viewport={'width': W, 'height': H}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.route('**/*', route)
        pg.goto(URL + '#thu'); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(2500)
        for t in ['today', 'report', 'plan', 'acct']:
            home_tab(pg, t); ov = overflow(pg, '#pHome button,#pHome .card')
            check(not ov, f'tab {t}: không tràn chữ', ov)
        # Lật trang: vuốt qua hết Sáng-thế Ký 1 → ghi nhận 1 đoạn
        home_tab(pg, 'today'); pg.click('#hGo'); pg.wait_for_timeout(800)
        for _ in range(25):
            if json.loads(LS(pg, 'pos'))['c'] >= 1: break
            swipe(pg, W, H)
        check(PLAN(pg).get('pos') == 1, 'lật trang: đọc xong Sáng-thế Ký 1 được ghi nhận', PLAN(pg).get('pos'))
        # Cài đặt đọc: 4 ngôn ngữ, cuộn dọc
        pg.click('#stMenu'); pg.wait_for_timeout(300); pg.click('#bSet'); pg.wait_for_timeout(400)
        for k in ['en', 'ko', 'zh']: pg.click(f'.lchip[data-l={k}]'); pg.wait_for_timeout(1500)
        pg.click('.lchip[data-l=fr]'); pg.wait_for_timeout(300)
        st = json.loads(LS(pg, 'set'))
        check(st['langs'] == ['vi', 'en', 'ko', 'zh'], 'chọn tối đa 4 ngôn ngữ theo thứ tự', st['langs'])
        ov = overflow(pg, '#shSet .btn,#shSet .lchip'); check(not ov, 'bảng Cài đặt đọc không tràn chữ', ov)
        pg.click('#segMode [data-v=scroll]'); pg.wait_for_timeout(800); pg.click('[data-shclose]'); pg.wait_for_timeout(300)
        n_lt = pg.evaluate("document.querySelectorAll('#scr .sch:first-child b.lt').length")
        check(n_lt > 0, 'cuộn dọc hiện nhãn ngôn ngữ', n_lt)
        p0 = PLAN(pg)['pos']
        for _ in range(80):
            pg.evaluate("document.getElementById('scr').scrollBy(0,500)"); pg.wait_for_timeout(40)
            if PLAN(pg)['pos'] > p0: break
        check(PLAN(pg)['pos'] == p0 + 1, 'cuộn dọc: cuộn qua hết đoạn được ghi nhận', (p0, PLAN(pg)['pos']))
        # Khải-huyền 22 ở chế độ cuộn dọc → Lần 1
        pg.click('#stMenu'); pg.wait_for_timeout(300); pg.click('#bHome'); pg.wait_for_timeout(400)
        home_tab(pg, 'plan'); pg.evaluate("document.getElementById('hEnd').click()"); pg.wait_for_timeout(300); home_tab(pg, 'today'); pg.click('#hGo'); pg.wait_for_timeout(1000)
        for _ in range(40): pg.evaluate("document.getElementById('scr').scrollBy(0,800)"); pg.wait_for_timeout(60)
        pg.wait_for_timeout(500)
        check(len(PLAN(pg).get('rounds', [])) == 1 and pg.evaluate("document.getElementById('hModal').classList.contains('on')"),
              'đọc hết Khải-huyền 22: thông báo Lần 1')
        pg.evaluate("document.getElementById('hModal').classList.remove('on')")
        # Đăng ký (giả lập), khai tên, tạo ảnh báo cáo 3 kiểu
        pg.click('#stMenu'); pg.wait_for_timeout(300); pg.click('#bHome'); pg.wait_for_timeout(400)
        home_tab(pg, 'acct'); pg.fill('#acEmail', 'an@gmail.com'); pg.fill('#acPass', '123456'); pg.click('#acUp'); pg.wait_for_timeout(2500)
        if pg.query_selector('#hName'): pg.fill('#hName', 'Nguyễn Văn An'); pg.click('#hPfSave'); pg.wait_for_timeout(500)
        check('U1' in DB, 'tài khoản: lưu kế hoạch lên Firestore (giả lập)')
        for stl in ['table', 'grid', 'cal']:
            home_tab(pg, 'report'); pg.click('#hShareAll'); pg.wait_for_timeout(300)
            pg.click(f'#hModal [data-st={stl}]'); pg.click('#hModal [data-a=ok]'); pg.wait_for_timeout(1800)
            ok = pg.evaluate("(()=>{const i=document.querySelector('#hModal img');return !!(i&&i.naturalWidth>=1000)})()")
            check(ok, f'ảnh báo cáo kiểu {stl} tạo được')
            pg.evaluate("document.getElementById('hModal').classList.remove('on')")
        # Tải lại: giữ cài đặt, lật trang vẫn chạy với 4 ngôn ngữ
        pg.evaluate("localStorage.setItem('dkt.set',JSON.stringify(Object.assign(JSON.parse(localStorage.getItem('dkt.set')),{mode:'page'})))")
        pg.reload(); pg.wait_for_timeout(3500); home_tab(pg, 'today'); pg.click('#hGo'); pg.wait_for_timeout(800)
        check(pg.evaluate("document.querySelectorAll('#pgT em.s2').length") > 0, 'tải lại: lật trang hiện bản phụ')
        check(not errs, 'không có lỗi JavaScript', errs[:3])
        pg.close()
    # Màu luân phiên theo ngày đọc (ảnh dạng Bảng): ngày 1,3,5… màu 1; ngày 2,4… màu 2; ngày nghỉ không tính
    print('== Màu luân phiên ảnh dạng Bảng')
    pg = br.new_page(viewport={'width': 390, 'height': 844}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    lg = {k: {'c': 1, 'ch': list(range(a, b)), 't': 1} for k, (a, b) in {'2026-11-28': (1150, 1189), '2026-12-05': (0, 8), '2026-12-06': (8, 17), '2026-12-08': (17, 24), '2026-12-09': (24, 33)}.items()}
    plan = {'goal': 4, 'start': '2026-01-01', 'pos': 33, 'log': lg, 'plans': {}, 'rounds': [{'y': 2026, 'n': 1, 'd': '2026-11-28'}], 'speed': 1200, 'rc': 0}
    # ghi dữ liệu mẫu từ một trang tĩnh cùng tên miền (README.md), tránh app đang mở lưu đè khi tải lại
    pg.goto(URL.replace('index.html', 'README.md')); pg.evaluate("p=>{localStorage.clear();localStorage.setItem('dkt.plan',p)}", json.dumps(plan))
    pg.goto(URL); pg.wait_for_timeout(2500)
    pg.click('[data-h=report]'); pg.wait_for_timeout(300); pg.click('#hShareAll'); pg.wait_for_timeout(300)
    pg.click('#hModal [data-st=table]'); pg.click('#hModal [data-a=ok]'); pg.wait_for_timeout(2000)
    # ô đoạn 1, 9, 18, 25 của Sáng-thế Ký: tọa độ theo shareTable (M=20, TT=76, NW=128, CW=31, CH=27, PER=22)
    px = pg.evaluate("""(async()=>{const i=document.querySelector('#hModal img');await i.decode();const c=document.createElement('canvas');c.width=i.naturalWidth;c.height=i.naturalHeight;
      const x=c.getContext('2d');x.drawImage(i,0,0);const at=k=>{const cx=20+128+(k%22)*31+5,cy=96+Math.floor(k/22)*27+5;return Array.from(x.getImageData(cx,cy,1,1).data.slice(0,3)).join(',')};
      return [0,8,17,24,33].map(at)})()""")
    check(px[0] == px[2] and px[1] == px[3] and px[0] != px[1] and px[4] == '255,255,255', 'ngày đọc 1/3 cùng màu, 2/4 màu kia, ngày nghỉ không tính, chưa đọc màu trắng', px)
    check(not errs, 'không có lỗi JavaScript (màu luân phiên)', errs[:3]); pg.close()
    # Không cắt dòng ở chân trang (lật trang): đo chân chữ thật so với khung trang, nhiều cỡ chữ, kiểu chữ và 1–4 ngôn ngữ
    print('== Chân trang không bị cắt chữ')
    CUT = """(()=>{const c=document.querySelector('#pgT .clip');if(!c)return null;const cb=c.getBoundingClientRect().bottom;
      const rg=document.createRange();rg.selectNodeContents(c);let m=0;[...rg.getClientRects()].forEach(r=>{if(r.height)m=Math.max(m,r.bottom)});
      return [Math.round(m-cb),document.getElementById('stBook').textContent+' tr.'+document.getElementById('stPage').textContent]})()"""
    for W, H, fs, ff, langs, ps in [(390, 844, 28, 'noto', ['vi'], (9, 11, 20)), (360, 760, 21, 'literata', ['vi'], (18, 118, 1)), (390, 844, 24, 'literata', ['vi', 'en'], (9, 12, 1)), (390, 844, 22, 'bvp', ['vi', 'zh', 'ko'], (9, 11, 1))]:
        pg = br.new_page(viewport={'width': W, 'height': H}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(URL.replace('index.html', 'README.md'))
        pg.evaluate("a=>{localStorage.clear();localStorage.setItem('dkt.set',a[0]);localStorage.setItem('dkt.pos',a[1])}", [json.dumps({'fs': fs, 'ff': ff, 'langs': langs, 'mode': 'page'}), json.dumps({'b': ps[0], 'c': ps[1], 'v': ps[2]})])
        pg.goto(URL); pg.wait_for_timeout(3500); pg.evaluate("document.getElementById('pHome').classList.remove('on')"); pg.wait_for_timeout(300)
        bad = []
        for _ in range(20):
            o = pg.evaluate(CUT)
            if o and o[0] > 0: bad.append(o)
            swipe(pg, W, H)
        check(not bad and not errs, f'{W}px cỡ {fs} {ff} {"+".join(langs)}: 20 trang không cắt dòng', bad[:3] or errs[:2]); pg.close()
    br.close()
srv.shutdown()
print('\nKẾT QUẢ:', 'ĐẠT' if not FAIL else f'{len(FAIL)} mục lỗi: ' + '; '.join(FAIL))
sys.exit(1 if FAIL else 0)
