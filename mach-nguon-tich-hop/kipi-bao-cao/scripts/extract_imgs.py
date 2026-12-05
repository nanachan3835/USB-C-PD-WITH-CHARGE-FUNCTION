"""Lưu nguyên vẹn các ảnh PNG mà KiPI đã vẽ (matplotlib Agg) và nhúng trong báo cáo HTML của nó.
Không vẽ lại gì: chỉ giải mã base64 ra file .png.
argv: report_dir img_dir
"""
import base64, re, sys, glob, os, html

rep, img = sys.argv[1], sys.argv[2]
os.makedirs(img, exist_ok=True)


def slug(s):
    s = html.unescape(s)
    s = re.sub(r"[^\w.+-]+", "-", s, flags=re.U).strip("-")
    return s[:70]


for f in sorted(glob.glob(os.path.join(rep, "KiPI_*.html"))):
    base = os.path.basename(f)[:-5]
    t = open(f, encoding="utf-8").read()
    if base.startswith("KiPI_DC_"):
        sc = base.split("kich-ban-")[1]
        groups = re.findall(r"<h2 id='g(\d+)'[^>]*>(.*?)</h2>", t)
        gname = {f"plot{i}": slug(re.sub(r"<[^>]+>", "", n)) for i, n in groups}
        seen = {}
        thermal_layers = ["F.Cu", "GND1", "PWR", "B.Cu"]
        ti = 0
        for m in re.finditer(r"<figure([^>]*)><img src='data:image/png;base64,([A-Za-z0-9+/=]+)'", t):
            attrs, b64 = m.group(1), m.group(2)
            pm = re.search(r"data-plot='(plot\d+)' data-layer='([^']+)'", attrs)
            if pm:
                key = (pm.group(1), pm.group(2))
                seen[key] = seen.get(key, 0) + 1
                kind = "dien-ap" if seen[key] == 1 else "mat-do-dong"
                name = f"{sc}_DC_{gname.get(pm.group(1), pm.group(1))}_{pm.group(2)}_{kind}.png"
            else:
                name = f"{sc}_DC_nhiet-do_{thermal_layers[ti] if ti < 4 else ti}.png"
                ti += 1
            open(os.path.join(img, name), "wb").write(base64.b64decode(b64))
            print(name)
    elif base.startswith("KiPI_Noise_"):
        tag = base[len("KiPI_Noise_kich-ban-"):]
        for i, m in enumerate(re.finditer(r"<img src='data:image/png;base64,([A-Za-z0-9+/=]+)'[^>]*>(?:</div>|</p>)?\s*(?:<p[^>]*>.*?</p>)?\s*(?:<h[23][^>]*>(.*?)</h[23]>)?", t, re.S)):
            # tiêu đề đứng trước ảnh trong báo cáo
            pre = t[:m.start()]
            h = re.findall(r"<h3[^>]*>(.*?)</h3>", pre[-4000:], re.S)
            cap = slug(re.sub(r"<[^>]+>", "", h[-1]).replace("show", "")) if h else f"img{i}"
            name = f"{tag.split('_')[0]}_Noise_{'_'.join(tag.split('_')[1:])}_{i:02d}_{cap}.png"
            open(os.path.join(img, name), "wb").write(base64.b64decode(m.group(1)))
            print(name)
