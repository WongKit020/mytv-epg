# -*- coding: utf-8 -*-
"""抓取 world-epg 世界节目单并剔除电视字体无法显示的节目文字。

电视（小米电视 4C / Android 6）系统字体只覆盖：基本拉丁、拉丁扩展、希腊、西里尔、CJK、假名、韩文。
阿拉伯语、希伯来语、泰语、印地语/泰米尔语/泰卢固语、亚美尼亚语、孟加拉语等字形全部缺失，会显示成方框。
规则：
  - title / sub-title 含无法显示的字母 -> 整条节目删除（该时段显示「暂无节目」）
  - desc 含无法显示的字母 -> 仅去掉描述，保留节目
  - 任何字段里的装饰性符号（┊ ⋗ ▼ ♪ 等）直接去掉
  - 只保留近期及未来的节目（默认保留 3 小时前起），控制文件体积
用法: python filter_epg.py [--src URL] [--out dist/guide.xml.gz] [--keep-past-hours 3]
"""
import argparse, datetime as dt, gzip, io, os, re, sys, time, urllib.request
import xml.etree.ElementTree as ET

SRC = 'https://fehmi.github.io/world-epg/guide.xml.gz'


def allowed(o):
    # ASCII 可打印
    if 0x20 <= o <= 0x7E:
        return True
    # 拉丁扩展 / 拉丁附加 / 组合变音符
    if 0xA0 <= o <= 0x24F or 0x1E00 <= o <= 0x1EFF or 0x300 <= o <= 0x36F:
        return True
    # 希腊、西里尔
    if 0x370 <= o <= 0x3FF or 0x400 <= o <= 0x52F:
        return True
    # 常用标点、货币符号
    if 0x2000 <= o <= 0x206F or 0x20A0 <= o <= 0x20CF or o in (0x2116, 0x2122, 0x00A9, 0x00AE):
        return True
    # CJK、CJK 标点、假名、韩文、全角
    if 0x3000 <= o <= 0x30FF or 0x3400 <= o <= 0x4DBF or 0x4E00 <= o <= 0x9FFF:
        return True
    if 0xAC00 <= o <= 0xD7AF or 0x1100 <= o <= 0x11FF or 0xFF00 <= o <= 0xFFEF:
        return True
    return False


def is_letter(c):
    return c.isalpha() or (0x300 <= ord(c) <= 0x36F)


ALLOWED_RE = re.compile(
    '^[\x20-\x7e\xa0-\u024f\u0300-\u036f\u0370-\u052f\u1e00-\u1eff'
    '\u2000-\u206f\u20a0-\u20cf\u2116\u2122\u3000-\u30ff\u3400-\u4dbf'
    '\u4e00-\u9fff\uac00-\ud7af\u1100-\u11ff\uff00-\uffef]*$')


def field_state(s):
    """返回 (has_bad_letter, sanitized)"""
    if ALLOWED_RE.match(s):
        return False, s
    bad_letter = False
    out = []
    for c in s:
        if allowed(ord(c)):
            out.append(c)
        elif is_letter(c):
            bad_letter = True
        # 否则为装饰符号，丢弃
    return bad_letter, ''.join(out).strip()


def parse_time(s):
    s = s.strip()
    t = dt.datetime.strptime(s[:14], '%Y%m%d%H%M%S')
    off = s[14:].strip() or '+0000'
    sign = 1 if off[0] == '+' else -1
    tz = dt.timezone(sign * dt.timedelta(hours=int(off[1:3]), minutes=int(off[3:5])))
    return t.replace(tzinfo=tz).astimezone(dt.timezone.utc)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=SRC)
    ap.add_argument('--out', default='dist/guide.xml.gz')
    ap.add_argument('--keep-past-hours', type=float, default=3.0)
    ap.add_argument('--max-days', type=float, default=0.0, help='Drop programmes starting beyond N days from now (0 = unlimited)')
    ap.add_argument('--whitelist', default='', help='M3U file: keep only programmes whose channel matches a tvg-id in it')
    ap.add_argument('--timeout', type=float, default=180.0)
    a = ap.parse_args()

    allowed_channels = None
    if a.whitelist:
        ids = set()
        with open(a.whitelist, encoding='utf-8') as f:
            for line in f:
                m = re.search(r'tvg-id="([^"]+)"', line)
                if m:
                    ids.add(m.group(1))
        allowed_channels = ids
        print('whitelist channels %d from %s' % (len(ids), a.whitelist), flush=True)

    t0 = time.time()
    req = urllib.request.Request(a.src, headers={'User-Agent': 'mytv-epg-filter/1.0'})
    with urllib.request.urlopen(req, timeout=a.timeout) as r:
        raw = r.read()
    print('downloaded %d bytes in %.1fs' % (len(raw), time.time() - t0), flush=True)
    data = gzip.decompress(raw)
    print('xml %d bytes' % len(data), flush=True)
    root = ET.fromstring(data)

    now = dt.datetime.now(dt.timezone.utc)
    cutoff = now - dt.timedelta(hours=a.keep_past_hours)
    horizon = now + dt.timedelta(days=a.max_days) if a.max_days > 0 else None

    total = kept = dropped_script = dropped_old = dropped_future = dropped_channel = 0
    stripped_sym = 0
    for p in list(root):
        if p.tag != 'programme':
            continue
        total += 1
        if allowed_channels is not None and p.get('channel') not in allowed_channels:
            dropped_channel += 1
            root.remove(p)
            continue
        try:
            stop = parse_time(p.get('stop', ''))
        except Exception:
            stop = None
        if stop is not None and stop < cutoff:
            dropped_old += 1
            root.remove(p)
            continue
        if horizon is not None:
            try:
                start = parse_time(p.get('start', ''))
            except Exception:
                start = None
            if start is not None and start > horizon:
                dropped_future += 1
                root.remove(p)
                continue
        # 同一节目可能有多语种 title/desc/category 节点：删掉含不可显示字母的节点，保留可正常显示的
        bad = False
        for tag in ('title', 'sub-title'):
            els = p.findall(tag)
            good = 0
            for el in els:
                if not el.text:
                    good += 1
                    continue
                has_bad, clean = field_state(el.text)
                if has_bad:
                    p.remove(el)
                    continue
                good += 1
                if clean != el.text:
                    stripped_sym += 1
                    el.text = clean
            if els and good == 0:
                bad = True
        if bad:
            dropped_script += 1
            root.remove(p)
            continue
        for tag in ('desc', 'category'):
            for el in p.findall(tag):
                if not el.text:
                    continue
                has_bad, clean = field_state(el.text)
                if has_bad:
                    p.remove(el)
                elif clean != el.text:
                    el.text = clean
        kept += 1

    # 清理：没有任何节目的 <channel> 保留不影响（app 依赖 channel id 映射），这里保留全部 channel 节点。
    xml = ET.tostring(root, encoding='utf-8', xml_declaration=True)
    gz = gzip.compress(xml, compresslevel=9, mtime=0)
    outdir = os.path.dirname(a.out) or '.'
    os.makedirs(outdir, exist_ok=True)
    tmp = a.out + '.tmp'
    with open(tmp, 'wb') as f:
        f.write(gz)
    os.replace(tmp, a.out)  # 原子替换，电视不会读到写了一半的文件
    msg = 'total=%d kept=%d dropped_script=%d dropped_old=%d dropped_future=%d dropped_channel=%d stripped_sym=%d -> %s (%d bytes gz) in %.1fs' % (
        total, kept, dropped_script, dropped_old, dropped_future, dropped_channel, stripped_sym, a.out, len(gz), time.time() - t0)
    print(msg, flush=True)
    try:
        with open(os.path.join(outdir, 'update.log'), 'a', encoding='utf-8') as lf:
            lf.write(time.strftime('%Y-%m-%d %H:%M:%S ') + msg + '\n')
    except Exception:
        pass


if __name__ == '__main__':
    main()
