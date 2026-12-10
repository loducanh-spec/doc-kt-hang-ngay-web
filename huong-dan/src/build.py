#!/usr/bin/env python3
"""Dựng HuongDan HTML (A4) rồi xuất PDF bằng Chromium."""
import json, sys
from playwright.sync_api import sync_playwright

BX = json.load(open('boxes2.json'))
_b1 = json.load(open('boxes.json'))
BX['today'] = _b1; BX['confirm'] = {'ok': _b1['ok']}
URL = 'loducanh-spec.github.io/doc-kt-hang-ngay-web'
TOTAL = 14

def ph(name, y0=0, y1=844, marks=(), w=58, shot=None):
    """Khung điện thoại chứa ảnh chụp (cắt từ y0 đến y1, đơn vị px CSS 390 rộng) và khung đỏ đánh số."""
    shot = shot or name
    h = y1 - y0
    out = [f'<div class="phone" style="width:{w}mm"><div class="scr" style="aspect-ratio:390/{h}">'
           f'<img src="shots/{shot}.png" style="top:{-y0 / h * 100:.3f}%;height:{844 / h * 100:.3f}%">']
    for m in marks:
        sel, n = m[0], m[1] if len(m) > 1 else ''
        x, y, bw, bh = (BX[name][sel]['x'], BX[name][sel]['y'], BX[name][sel]['width'], BX[name][sel]['height']) if isinstance(sel, str) else sel
        pad = 3
        x, y, bw, bh = x - pad, y - pad, bw + 2 * pad, bh + 2 * pad
        out.append(f'<div class="mk" style="left:{x / 390 * 100:.2f}%;top:{(y - y0) / h * 100:.2f}%;width:{bw / 390 * 100:.2f}%;height:{bh / h * 100:.2f}%">'
                   + (f'<i>{n}</i>' if n else '') + '</div>')
    out.append('</div></div>')
    return ''.join(out)

def step(n, html):
    return f'<div class="cap"><div class="num">{n}</div><p>{html}</p></div>'

def tip(html, kind=''):
    return f'<div class="tip {kind}">{html}</div>'

def page(no, part, title, body, dev=''):
    d = f'<span class="dev">{dev}</span>' if dev else ''
    return f'''<div class="page"><div class="hd"><img src="icon-192.png"><div><small>Hướng dẫn sử dụng · Đọc KT Hằng Ngày</small><b>{part}</b></div></div>
{d}<h2>{title}</h2>{body}
<div class="foot"><span>Đọc KT Hằng Ngày · Hướng dẫn sử dụng</span><span>Trang {no}/{TOTAL}</span></div></div>'''

# ---------- hình vẽ minh họa (không phải ảnh chụp) ----------
def svg_phone(inner, bg='#fff', w=36):
    return (f'<svg width="{w}mm" viewBox="0 0 200 300"><rect x="2" y="2" width="196" height="296" rx="22" fill="{bg}" stroke="#222" stroke-width="8"/>'
            f'{inner}</svg>')

RING = 'fill="none" stroke="#e53935" stroke-width="5"'
APP = ('<rect x="20" y="80" width="160" height="22" rx="4" fill="#4a3427"/><rect x="20" y="112" width="160" height="60" rx="8" fill="#f1e7dc"/>'
       '<rect x="30" y="185" width="140" height="22" rx="8" fill="#ee8424"/>')
ADDR = (f'<rect x="14" y="26" width="172" height="34" rx="10" fill="#eee"/>'
        f'<text x="100" y="48" font-size="11" text-anchor="middle" fill="#333">loducanh-spec.github.io/doc…</text>')

def ios_pages():
    s1 = svg_phone(ADDR + f'<rect x="10" y="20" width="180" height="46" rx="13" {RING}/>' + APP +
                   '<text x="100" y="250" font-size="13" text-anchor="middle" fill="#666">Trang ứng dụng hiện ra</text>')
    s2 = svg_phone('<rect x="20" y="30" width="160" height="22" rx="4" fill="#4a3427"/><rect x="20" y="62" width="160" height="120" rx="8" fill="#f1e7dc"/>'
                   '<rect x="8" y="236" width="184" height="54" fill="#f4f4f4"/><text x="40" y="270" font-size="22" text-anchor="middle" fill="#888">‹</text>'
                   '<text x="70" y="270" font-size="22" text-anchor="middle" fill="#888">›</text>'
                   '<g transform="translate(100,262)"><rect x="-11" y="-6" width="22" height="20" rx="3" fill="none" stroke="#1a73e8" stroke-width="3"/>'
                   '<path d="M0 -16 V6 M-7 -9 L0 -16 L7 -9" fill="none" stroke="#1a73e8" stroke-width="3"/></g>'
                   f'<circle cx="100" cy="262" r="24" {RING}/><text x="160" y="270" font-size="20" text-anchor="middle" fill="#888">•••</text>')
    s3 = svg_phone('<rect x="8" y="70" width="184" height="222" rx="14" fill="#f2f2f2"/><g font-size="13" fill="#333">'
                   '<text x="22" y="105">Sao chép</text><text x="22" y="140">Thêm vào Danh sách đọc</text><text x="22" y="175">Thêm dấu trang</text>'
                   '<rect x="14" y="190" width="172" height="34" rx="8" fill="#fff"/><text x="22" y="212" font-weight="700" fill="#000">Thêm vào MH chính</text>'
                   '<text x="160" y="214" font-size="20">⊞</text><text x="22" y="250">Đánh dấu</text></g>'
                   f'<rect x="10" y="186" width="180" height="42" rx="10" {RING}/>')
    s4 = svg_phone('<g fill="#ffffff55"><rect x="22" y="40" width="34" height="34" rx="8"/><rect x="66" y="40" width="34" height="34" rx="8"/>'
                   '<rect x="110" y="40" width="34" height="34" rx="8"/><rect x="154" y="40" width="34" height="34" rx="8"/></g>'
                   '<image href="icon-192.png" x="22" y="98" width="34" height="34"/><text x="39" y="148" font-size="8.5" text-anchor="middle" fill="#fff">Đọc KT Hằng…</text>'
                   f'<circle cx="39" cy="118" r="30" {RING}/>', bg='#5b7aa0')
    body = f'''<p class="lead">Chỉ cần làm <b>một lần</b>. Sau đó ứng dụng có biểu tượng riêng trên màn hình, bấm vào là mở như các ứng dụng khác.</p><div class="urlbox">Địa chỉ: <span class="url">{URL}</span></div>
<div class="steps">
<div class="step">{step(1, 'Mở <b>Safari</b> (la bàn xanh). Gõ địa chỉ ở khung trên, hoặc quét mã QR ở trang bìa.')}{s1}</div>
<div class="step">{step(2, 'Bấm nút <b>Chia sẻ</b> (ô vuông có mũi tên chỉ lên) ở cạnh dưới màn hình.')}{s2}</div>
<div class="step">{step(3, 'Kéo bảng lên, bấm dòng <b>"Thêm vào MH chính"</b>.')}{s3}</div>
<div class="step">{step(4, 'Bấm <b>Thêm</b> ở góc trên bên phải. Biểu tượng này hiện trên màn hình chính.')}{s4}</div>
</div>
{tip('<b>Không thấy nút Chia sẻ?</b> Trên iPhone đời mới, bấm nút <b>•••</b> ở góc dưới bên phải trước, nút Chia sẻ nằm trong đó.<br><b>Mở link từ Zalo, Facebook?</b> Bấm <b>"Mở bằng Safari"</b> trước.')}'''
    return page(3, 'Phần 1. Cài ứng dụng lên thiết bị', 'Trên iPhone, iPad', body, 'iPhone, iPad')

def android_page():
    dots = '<g fill="#555"><circle cx="182" cy="34" r="3"/><circle cx="182" cy="43" r="3"/><circle cx="182" cy="52" r="3"/></g>'
    addr = ('<rect x="12" y="26" width="160" height="34" rx="17" fill="#eee"/>'
            '<text x="92" y="48" font-size="11" text-anchor="middle" fill="#333">loducanh-spec.github.io/…</text>')
    s1 = svg_phone(addr + dots + f'<rect x="8" y="20" width="168" height="46" rx="22" {RING}/>' + APP +
                   '<text x="100" y="250" font-size="13" text-anchor="middle" fill="#666">Trang ứng dụng hiện ra</text>')
    s2 = svg_phone(addr + dots + f'<circle cx="182" cy="43" r="16" {RING}/>' + APP)
    s3 = svg_phone(addr + dots + '<rect x="70" y="62" width="122" height="200" rx="8" fill="#f2f2f2" stroke="#ccc"/><g font-size="11.5" fill="#333">'
                   '<text x="80" y="90">Thẻ mới</text><text x="80" y="118">Dấu trang</text><text x="80" y="146">Lịch sử</text>'
                   '<rect x="72" y="158" width="118" height="44" rx="6" fill="#fff"/><text x="80" y="176" font-weight="700" fill="#000">Thêm vào màn</text>'
                   '<text x="80" y="193" font-weight="700" fill="#000">hình chính</text><text x="80" y="230">Chia sẻ…</text></g>'
                   f'<rect x="68" y="154" width="126" height="52" rx="8" {RING}/>')
    s4 = svg_phone('<rect x="14" y="90" width="172" height="124" rx="14" fill="#fff" stroke="#ccc"/>'
                   '<text x="100" y="116" font-size="11" text-anchor="middle" font-weight="700">Thêm vào màn hình chính</text>'
                   '<image href="icon-192.png" x="28" y="130" width="28" height="28"/><text x="64" y="149" font-size="11">Đọc KT Hằng Ngày</text>'
                   '<text x="96" y="194" font-size="12" fill="#1a73e8">Hủy</text><text x="150" y="194" font-size="12.5" fill="#1a73e8" font-weight="700" text-anchor="middle">Thêm</text>'
                   f'<rect x="126" y="176" width="48" height="28" rx="8" {RING}/>', bg='#5b7aa0')
    body = f'''<p class="lead">Chỉ cần làm <b>một lần</b>. Dùng trình duyệt <b>Chrome</b> (biểu tượng tròn 4 màu) có sẵn trên điện thoại Android.</p><div class="urlbox">Địa chỉ: <span class="url">{URL}</span></div>
<div class="steps">
<div class="step">{step(1, 'Mở <b>Chrome</b>, gõ địa chỉ ở khung trên, hoặc quét mã QR ở trang bìa.')}{s1}</div>
<div class="step">{step(2, 'Bấm nút <b>ba chấm ⋮</b> ở góc trên bên phải.')}{s2}</div>
<div class="step">{step(3, 'Bấm <b>"Thêm vào màn hình chính"</b> (có máy ghi là <b>"Cài đặt ứng dụng"</b>).')}{s3}</div>
<div class="step">{step(4, 'Bấm <b>Thêm</b> (hoặc <b>Cài đặt</b>). Biểu tượng ứng dụng hiện trên màn hình chính.')}{s4}</div>
</div>
{tip('<b>Điện thoại Samsung</b> dùng trình duyệt "Internet" cũng được: bấm nút <b>☰</b> ở góc dưới, chọn <b>"Thêm trang vào"</b> rồi <b>"Màn hình chờ"</b>.')}'''
    return page(4, 'Phần 1. Cài ứng dụng lên thiết bị', 'Trên điện thoại Android', body, 'Android')

def pc_page():
    win = ('<svg width="170mm" viewBox="0 0 680 430"><rect x="2" y="2" width="676" height="426" rx="10" fill="#fff" stroke="#888" stroke-width="2"/>'
           '<rect x="2" y="2" width="676" height="38" rx="10" fill="#e8e8e8"/><circle cx="22" cy="21" r="6" fill="#f26b5e"/><circle cx="42" cy="21" r="6" fill="#f5bf4f"/><circle cx="62" cy="21" r="6" fill="#61c554"/>'
           '<rect x="90" y="9" width="470" height="24" rx="12" fill="#fff" stroke="#ccc"/><text x="110" y="26" font-size="13" fill="#333">loducanh-spec.github.io/doc-kt-hang-ngay-web/</text>'
           '<g transform="translate(520,21)"><rect x="-9" y="-7" width="18" height="13" rx="2" fill="none" stroke="#333" stroke-width="2"/><path d="M0 -3 V5 M-4 1 L0 5 L4 1" stroke="#333" stroke-width="2" fill="none"/></g>'
           f'<circle cx="520" cy="21" r="17" {RING}/><text x="545" y="27" font-size="17" fill="#888">☆</text>'
           f'<rect x="84" y="4" width="430" height="34" rx="16" fill="none" stroke="#e53935" stroke-width="3" stroke-dasharray="6 4"/>'
           '<text x="300" y="70" font-size="14" fill="#c62828" font-weight="700">①</text><text x="520" y="70" font-size="14" fill="#c62828" font-weight="700" text-anchor="middle">②</text>'
           '<image href="shots/desktop.png" x="12" y="80" width="656" height="340" preserveAspectRatio="xMidYMin slice"/></svg>')
    body = f'''<p class="lead">Dùng trình duyệt <b>Chrome</b> hoặc <b>Edge</b> trên máy tính (Windows, Mac). Chữ trên máy tính to và rõ, tiện cho người mắt kém.</p>
{win}
<div class="cols">
<div>{step(1, f'Gõ địa chỉ <span class="url">{URL}</span> vào ô trên cùng rồi bấm phím <b>Enter</b>.')}
{step(2, 'Bấm biểu tượng <b>Cài đặt</b> (màn hình nhỏ có mũi tên) ở cuối ô địa chỉ, rồi bấm <b>Cài đặt</b>. Ứng dụng có biểu tượng riêng trên màn hình máy tính.')}</div>
<div>{tip('<b>Không thấy biểu tượng cài đặt?</b> Bấm ngôi sao <b>☆</b> để lưu trang vào Dấu trang, lần sau bấm vào dấu trang là mở.')}
{tip('<b>Lật trang trên máy tính:</b> bấm giữ chuột ở mép phải trang sách rồi kéo sang trái, hoặc bấm nút <b>›</b> trong menu đọc.', 'blue')}</div>
</div>'''
    return page(5, 'Phần 1. Cài ứng dụng lên thiết bị', 'Trên máy tính', body, 'Máy tính')

def build():
    P = []
    # Trang 1: bìa
    P.append(f'''<div class="page cover"><img class="logo" src="icon-512.png">
<div class="ct">HƯỚNG DẪN SỬ DỤNG</div><div class="cn">Đọc KT Hằng Ngày</div>
<div class="cs">Ứng dụng đọc Kinh Thánh 1925 theo kế hoạch mỗi ngày<br>Dành cho mọi người, kể cả người lớn tuổi</div>
<div class="qr"><img src="qr.png"><div><b>Quét mã này bằng Camera điện thoại</b><br>để mở ứng dụng, hoặc gõ địa chỉ:<br><span class="url">{URL}</span></div></div>
<div class="cf">Dùng được trên iPhone · Android · Máy tính &nbsp;·&nbsp; Miễn phí &nbsp;·&nbsp; Bản 12/2026</div></div>''')
    # Trang 2: mục lục, giới thiệu
    toc = [('1', 'Cài ứng dụng lên thiết bị', 'iPhone 3 · Android 4 · Máy tính 5'), ('2', 'Đăng ký và đăng nhập', '6 – 7'),
           ('3', 'Đặt kế hoạch và giờ nhắc đọc', '8 – 9'), ('4', 'Báo cáo đọc Kinh Thánh mỗi ngày', '10 – 11'),
           ('5', 'Cài đặt khi đọc Kinh Thánh', '12 – 13'), ('', 'Câu hỏi thường gặp', '14')]
    tabs = ph('report', 780, 844, w=120)
    P.append(page(2, 'Giới thiệu', 'Ứng dụng giúp gì cho bạn?', f'''
<ul class="big"><li>Đặt mục tiêu đọc hết Kinh Thánh mấy lần trong năm. Ứng dụng <b>tự chia phần đọc mỗi ngày</b>.</li>
<li>Đọc ngay trong điện thoại, hoặc đọc sách giấy rồi <b>bấm báo cáo</b>.</li>
<li>Xem tiến độ, <b>lưu ảnh báo cáo</b> gửi vào nhóm Zalo, Telegram của Hội Thánh.</li></ul>
<h3>Bốn trang chính, chọn ở cạnh dưới màn hình</h3>
<div class="tabs">{tabs}</div>
<div class="tabl"><span><b>Kinh Thánh</b><br>Phần đọc hôm nay</span><span><b>Báo cáo</b><br>Tiến độ, ảnh báo cáo</span><span><b>Kế hoạch</b><br>Mục tiêu cả năm</span><span><b>Tài khoản</b><br>Đăng nhập, hồ sơ</span></div>
<h3>Mục lục</h3><table class="toc">{''.join(f'<tr><td class="tn">{a and "Phần " + a}</td><td>{b}</td><td class="tp">Trang {c}</td></tr>' for a, b, c in toc)}</table>
{tip('<b>Cách đọc tài liệu này:</b> mỗi bước có <span class="num sm">1</span> số đỏ. Trong hình, <b>khung đỏ</b> là chỗ cần bấm.')}'''))
    P.append(ios_pages()); P.append(android_page()); P.append(pc_page())
    # Phần 2: đăng ký
    P.append(page(6, 'Phần 2. Đăng ký và đăng nhập', 'Tạo tài khoản lần đầu', f'''
<p class="lead">Có tài khoản thì tiến độ đọc được <b>lưu lên mạng</b>: đổi điện thoại hay đọc trên máy tính vẫn tiếp tục được. Chỉ cần một địa chỉ email.</p>
<div class="two">{ph('acct_fill', 0, 844, [('[data-h=acct]', '1'), ('#acEmail', '2'), ('#acPass', '3'), ('#acUp', '4')], w=76)}
<div class="col">{step(1, 'Bấm <b>Tài khoản</b> ở góc dưới bên phải.')}
{step(2, 'Gõ <b>địa chỉ email</b> của bạn (ví dụ: an.nguyen@gmail.com).')}
{step(3, 'Tự đặt <b>mật khẩu</b>, ít nhất 6 chữ hoặc số. <b>Ghi mật khẩu ra giấy</b> để không quên.')}
{step(4, 'Bấm <b>"Tạo tài khoản"</b>.')}
{tip('<b>Đã có tài khoản rồi?</b> Gõ email, mật khẩu rồi bấm nút cam <b>"Đăng nhập"</b>. Tài khoản của ứng dụng <b>Kinh Thánh 1925</b> dùng chung được.')}</div></div>''', 'iPhone · Android · Máy tính'))
    P.append(page(7, 'Phần 2. Đăng ký và đăng nhập', 'Khai họ tên, đồng bộ và đăng xuất', f'''
<div class="two">{ph('acct_prof', 60, 360, [('#hName', '5'), ('#hGroup', '6'), ('#hPfSave', '7')], w=76)}
<div class="col">{step(5, 'Gõ <b>họ và tên thật</b> (để mục sư, trưởng nhóm biết ai gửi báo cáo).')}
{step(6, 'Gõ tên <b>Hội Thánh hoặc nhóm</b> (có thể bỏ trống).')}
{step(7, 'Bấm <b>"Lưu hồ sơ"</b>. Xong phần đăng ký.')}</div></div>
<div class="two" style="margin-top:5mm">{ph('acct_done', 415, 560, [('#acSync', ''), ('#acOut', '')], w=76)}
<div class="col">{tip('<b>Đồng bộ ngay:</b> ứng dụng tự lưu lên mạng. Bấm nút này khi vừa đọc trên máy khác mà chưa thấy cập nhật.')}
{tip('<b>Đăng xuất:</b> bấm <b>2 lần</b>. Dữ liệu trên máy này được xóa, nhưng vẫn còn trong tài khoản. Chỉ đăng xuất khi đưa máy cho người khác dùng.', 'blue')}
{tip('<b>Quên mật khẩu?</b> Gõ email, bấm <b>"Quên mật khẩu?"</b>, mở hộp thư (xem cả mục Spam) để đặt mật khẩu mới.')}</div></div>'''))
    # Phần 3: kế hoạch
    P.append(page(8, 'Phần 3. Đặt kế hoạch và giờ nhắc đọc', 'Đặt mục tiêu đọc trong năm', f'''
<div class="two">{ph('plan', 0, 520, [('[data-h=plan]', '1'), ('#hGm', '2'), ('#hGp', '2')], w=76)}
<div class="col">{step(1, 'Bấm <b>Kế hoạch</b> ở cạnh dưới.')}
{step(2, 'Bấm <b>−</b> hoặc <b>+</b> để chọn đọc hết Kinh Thánh <b>mấy lần trong năm</b> (ví dụ 1 lần, 4 lần).')}
{step(3, 'Ứng dụng tự tính <b>mỗi ngày cần đọc bao nhiêu đoạn</b> và mất khoảng bao nhiêu phút. Không cần làm gì thêm.')}
{tip('<b>Lỡ nghỉ vài ngày?</b> Ứng dụng tự chia lại phần còn lại cho những ngày còn lại trong năm.')}
{tip('<b>Đã đọc trước khi dùng ứng dụng?</b> Khai ở mục <b>"Số liệu năm"</b> (số lần đã đọc trọn trong năm) và mục <b>"Đoạn kế tiếp cần đọc"</b> (chọn sách, đoạn bạn đang đọc dở), rồi bấm Lưu.', 'blue')}</div></div>'''))
    # Phần 3b: nhắc giờ
    clock_i = svg_phone('<text x="100" y="40" font-size="15" text-anchor="middle" font-weight="700">Báo thức</text>'
                        f'<text x="176" y="42" font-size="26" fill="#ee8424" text-anchor="middle">+</text><circle cx="176" cy="34" r="16" {RING}/>'
                        '<text x="24" y="100" font-size="34" fill="#333">05:30</text><text x="24" y="122" font-size="11" fill="#666">Đọc Kinh Thánh, mỗi ngày</text>'
                        '<rect x="140" y="82" width="40" height="22" rx="11" fill="#2f9e5b"/><circle cx="169" cy="93" r="9" fill="#fff"/>'
                        '<rect x="8" y="250" width="184" height="42" fill="#f2f2f2"/><g font-size="9" fill="#888" text-anchor="middle"><text x="40" y="275">Giờ thế giới</text>'
                        '<text x="85" y="275" fill="#ee8424" font-weight="700">Báo thức</text><text x="130" y="275">Bấm giờ</text><text x="170" y="275">Hẹn giờ</text></g>', w=40)
    clock_set = svg_phone('<text x="100" y="40" font-size="13" text-anchor="middle" font-weight="700">Thêm báo thức</text>'
                          '<text x="100" y="95" font-size="38" text-anchor="middle" fill="#333">05 : 30</text>'
                          '<g font-size="12" fill="#333"><line x1="14" y1="130" x2="186" y2="130" stroke="#ddd"/><text x="20" y="152">Lặp lại</text><text x="180" y="152" text-anchor="end" fill="#666">Mỗi ngày ›</text>'
                          '<line x1="14" y1="166" x2="186" y2="166" stroke="#ddd"/><text x="20" y="188">Nhãn</text><text x="180" y="188" text-anchor="end" fill="#666">Đọc Kinh Thánh ›</text>'
                          '<line x1="14" y1="202" x2="186" y2="202" stroke="#ddd"/><text x="20" y="224">Âm thanh</text><text x="180" y="224" text-anchor="end" fill="#666">›</text></g>'
                          f'<rect x="12" y="134" width="176" height="64" rx="8" {RING}/><text x="174" y="270" font-size="13" fill="#ee8424" text-anchor="end" font-weight="700">Lưu</text>'
                          f'<rect x="138" y="252" width="44" height="26" rx="8" {RING}/>', w=40)
    P.append(page(9, 'Phần 3. Đặt kế hoạch và giờ nhắc đọc', 'Hẹn giờ nhắc đọc Kinh Thánh mỗi ngày', f'''
<p class="lead">Dùng ứng dụng <b>Đồng hồ</b> có sẵn trên điện thoại để chuông reo nhắc giờ đọc, ví dụ 5 giờ 30 sáng mỗi ngày.</p>
<div class="two"><div style="display:flex;gap:4mm">{clock_i}{clock_set}</div>
<div class="col">{step(1, 'Mở ứng dụng <b>Đồng hồ</b>, chọn mục <b>Báo thức</b> ở cạnh dưới.')}
{step(2, 'Bấm dấu <b>+</b> để thêm giờ mới, kéo chọn <b>giờ đọc</b>.')}
{step(3, '<b>Lặp lại:</b> chọn <b>mỗi ngày</b> (bấm chọn đủ 7 ngày từ Thứ Hai đến Chủ Nhật).')}
{step(4, '<b>Nhãn:</b> gõ <b>"Đọc Kinh Thánh"</b>, rồi bấm <b>Lưu</b>.')}</div></div>
<div class="cols" style="margin-top:4mm">{tip('<b>iPhone:</b> Đồng hồ → Báo thức → dấu <b>+</b> ở góc trên → chọn giờ → "Lặp lại" chọn mỗi ngày → "Nhãn" → <b>Lưu</b>.')}
{tip('<b>Android:</b> Đồng hồ → Báo thức → nút <b>+</b> to ở dưới → chọn giờ → bấm chọn các ngày trong tuần → bấm "Thêm nhãn" → <b>OK</b>.', 'blue')}</div>
{tip('<b>Mẹo:</b> chuông reo thì mở ngay ứng dụng <b>Đọc KT Hằng Ngày</b> và bấm <b>"Bắt đầu đọc"</b>. Hình dáng màn hình Đồng hồ mỗi đời máy hơi khác, nhưng các bước giống nhau.', 'green')}''', 'iPhone · Android'))
    # Phần 4: báo cáo
    P.append(page(10, 'Phần 4. Báo cáo đọc Kinh Thánh mỗi ngày', 'Cách 1: Đọc ngay trong ứng dụng', f'''
<div class="two">{ph('today', 150, 660, [('#hGo', '1')], w=60, shot='today')}
<div class="col">{step(1, 'Ở trang <b>Kinh Thánh</b>, bấm nút cam <b>"Bắt đầu đọc"</b>.')}
{step(2, 'Lật trang bằng cách <b>vuốt ngón tay từ phải sang trái</b>, như lật sách.')}
{step(3, 'Đọc hết đoạn nào, ứng dụng <b>tự ghi nhận</b> đoạn đó. Không cần bấm gì thêm.')}
{tip('Đọc xong phần hôm nay, ứng dụng tô màu ngày hôm nay trên lịch ở trang Báo cáo.')}</div></div>
<h2 style="margin-top:5mm">Cách 2: Đọc bằng Kinh Thánh sách giấy</h2>
<div class="two"><div style="display:flex;flex-direction:column;gap:3mm">{ph('today', 440, 620, [('#hPaperDone', '1')], w=60, shot='today')}{ph('confirm', 290, 550, [('ok', '2')], w=60)}</div>
<div class="col">{step(1, 'Đọc xong phần hôm nay trong sách giấy, bấm <b>"Đã đọc xong phần hôm nay"</b>.')}
{step(2, 'Bấm <b>"Đúng, ghi nhận"</b>.')}
{tip('<b>Đọc nhiều hơn hoặc ít hơn?</b> Bấm <b>"Báo cáo đã đọc đến…"</b>, chọn tên sách và số đoạn đã đọc tới.<br><b>Bấm nhầm?</b> Bấm nút <b>"Hoàn tác"</b> hiện ngay bên dưới.', 'blue')}</div></div>''', 'iPhone · Android · Máy tính'))
    P.append(page(11, 'Phần 4. Báo cáo đọc Kinh Thánh mỗi ngày', 'Lưu ảnh báo cáo và gửi vào nhóm', f'''
<div class="three">
<div>{step(1, 'Trang <b>Báo cáo</b>, bấm <b>"Lưu ảnh báo cáo · Chia sẻ"</b>.')}{ph('report', 0, 844, [('[data-h=report]', ''), ('#hShareAll', '1')], w=52)}</div>
<div>{step(2, 'Chọn kiểu <b>Bảng</b>, chọn cặp màu, bấm <b>"Tạo ảnh"</b>.')}{ph('share_modal', 0, 844, [('#hModal [data-st=table]', ''), ('#shPals', ''), ('#hModal [data-a=ok]', '2')], w=52)}</div>
<div>{step(3, 'Bấm <b>"Chia sẻ…"</b>, chọn <b>Zalo</b> hoặc <b>Telegram</b>, chọn nhóm.')}{ph('share_img', 0, 844, [('#hModal [data-a=share]', '3')], w=52)}</div>
</div>
{tip('<b>Muốn lưu ảnh vào máy?</b> <b>Nhấn giữ ngón tay</b> lên ảnh báo cáo khoảng 1 giây, chọn <b>"Lưu vào Ảnh"</b> (iPhone) hoặc <b>"Tải hình ảnh xuống"</b> (Android).')}
{tip('<b>Màu trên ảnh:</b> mỗi ngày đọc một màu, đổi qua lại giữa 2 màu đã chọn, nên nhìn là biết mỗi ngày đọc được bao nhiêu đoạn. Ô trắng là đoạn chưa đọc.', 'blue')}'''))
    # Phần 5: cài đặt
    P.append(page(12, 'Phần 5. Cài đặt khi đọc Kinh Thánh', 'Mở menu đọc', f'''
<div class="two">{ph('reader', 560, 844, [('#status', '1')], w=72)}{ph('menu', 0, 844, [('#bHome', '2'), ('#bTts', '3'), ('#bSet', '4'), ('.fsBar', '5')], w=72)}</div>
<div class="cols" style="margin-top:4mm"><div>{step(1, 'Đang đọc, <b>chạm vào thanh dưới cùng</b> (chỗ có tên sách và số trang). Menu đọc hiện ra.')}
{step(2, '<b>Hình ngôi nhà:</b> quay về trang chính.')}
{step(3, '<b>Hình loa:</b> nghe đọc thành tiếng.')}</div>
<div>{step(4, '<b>Hình thanh trượt:</b> mở <b>Cài đặt đọc</b> (trang sau).')}
{step(5, '<b>Chữ to, chữ nhỏ:</b> bấm <b>A</b> lớn để chữ to hơn, <b>A</b> nhỏ để chữ nhỏ lại.')}
{tip('Chạm vào trang sách để đóng menu và đọc tiếp.')}</div></div>'''))
    P.append(page(13, 'Phần 5. Cài đặt khi đọc Kinh Thánh', 'Các mục trong Cài đặt đọc', f'''
<div class="two">{ph('set1', 130, 600, [('#segMode', '1'), ('#langChips', '2'), ('#segLab', '')], w=72)}{ph('set2', 0, 844, [((16, 117, 358, 44), '3'), ((16, 323, 358, 44), '4')], w=72)}</div>
<div class="cols" style="margin-top:3mm"><div>{step(1, '<b>Cách hiển thị:</b> <b>Lật trang</b> như sách, hoặc <b>Cuộn dọc</b> kéo lên xuống liền mạch.')}
{step(2, '<b>Ngôn ngữ:</b> bấm chọn tối đa 4 bản (Việt, Anh, Hàn, Trung, Pháp) để đọc song song. Số trên ô là thứ tự hiện.')}</div>
<div>{step(3, '<b>Nền:</b> Sáng, Sepia (vàng giấy cũ), Nâu tối, Đen. Ban đêm nên chọn nền tối cho đỡ chói.')}
{step(4, '<b>Cỡ chữ:</b> bấm <b>A+</b> cho chữ to hơn. Người lớn tuổi nên chọn từ 24 trở lên.')}
{tip('Xong bấm nút <b>"Xong"</b> ở góc trên. Kéo xuống dưới cùng còn có <b>giọng đọc</b> và <b>tốc độ đọc</b> thành tiếng.')}</div></div>'''))
    faq = [('Tôi lỡ xóa biểu tượng ứng dụng?', 'Làm lại Phần 1. Nếu đã đăng nhập thì tiến độ vẫn còn trong tài khoản.'),
           ('Đổi điện thoại mới thì sao?', 'Cài ứng dụng lên máy mới (Phần 1), vào Tài khoản, gõ email và mật khẩu cũ, bấm Đăng nhập.'),
           ('Hôm qua quên báo cáo?', 'Bấm "Báo cáo đã đọc đến…", chọn ngày hôm qua ở dòng "Ngày đọc" (chọn được 7 ngày trước).'),
           ('Mở ứng dụng không có mạng được không?', 'Được. Lần sau có mạng, ứng dụng tự lưu tiến độ lên tài khoản.'),
           ('Nghe đọc không có tiếng?', 'Tăng âm lượng, tắt chế độ im lặng. iPhone: gạt nút bên hông lên.'),
           ('Thấy ghi "Lần 2 năm 2026"?', 'Chúc mừng! Bạn vừa đọc xong trọn Kinh Thánh thêm một lần. Ứng dụng tự đếm lần tiếp theo.')]
    P.append(page(14, 'Câu hỏi thường gặp', 'Khi gặp khó khăn', '<div class="faq">' + ''.join(
        f'<div class="q"><b>{q}</b><p>{a}</p></div>' for q, a in faq) + '</div>' +
        tip('<b>Vẫn chưa làm được?</b> Nhờ con cháu hoặc anh chị em trong nhóm làm cùng một lần. Lần sau sẽ quen tay.', 'green')))
    css = open('/home/claude/guide/style.css', encoding='utf-8').read()
    html = f'<!doctype html><html lang="vi"><meta charset="utf-8"><link rel="stylesheet" href="fonts/fonts.css"><style>{css}</style>' + '\n'.join(P) + '</html>'
    open('/home/claude/guide/full.html', 'w', encoding='utf-8').write(html)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(); pg.goto('file:///home/claude/guide/full.html'); pg.wait_for_timeout(1200)
        over = pg.evaluate("""[...document.querySelectorAll('.page')].map((p,i)=>{const f=p.querySelector('.foot');const fb=f?f.getBoundingClientRect().top:p.getBoundingClientRect().bottom;
          let m=0;p.querySelectorAll('.page > *:not(.foot), .page *').forEach(e=>{if(e.closest('.foot')||e.closest('svg')&&e.tagName!=='svg')return;const r=e.getBoundingClientRect();if(r.height)m=Math.max(m,r.bottom)});return [i+1,Math.round(m-fb)]}).filter(x=>x[1]>-2)""")
        print('Trang tràn (px vượt chân trang):', over)
        pg.pdf(path=sys.argv[1], format='A4', print_background=True, prefer_css_page_size=True); b.close()

build()
