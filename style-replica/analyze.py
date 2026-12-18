#!/usr/bin/env python3
"""Style fingerprint tool: measures STYLE ONLY (colour, tone, grain, sharpness, haze, vignette).
It deliberately ignores content/composition (no left-right, no face/centre region).

Usage:
  python3 analyze.py <image> [--json]          # style fingerprint of the reference
  python3 analyze.py --compare <ref> <gen>     # style match + "is it a duplicate?" check
Needs: Pillow, numpy"""
import sys, json, colorsys
import numpy as np
from PIL import Image, ImageFilter

def load(path, side=512):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    s = side / max(w, h)
    return im.resize((max(1, int(w*s)), max(1, int(h*s))), Image.LANCZOS), (w, h)

def fingerprint(path):
    im, (w, h) = load(path)
    a = np.asarray(im, dtype=np.float32)
    lum = 0.299*a[..., 0] + 0.587*a[..., 1] + 0.114*a[..., 2]
    hsv = np.asarray(im.convert("HSV"), dtype=np.float32)
    sat = hsv[..., 1] / 255.0
    p = lambda q: float(np.percentile(lum, q))
    # palette: quantise to 32 levels/channel, top 5 with share
    q = (a // 32 * 32 + 16).reshape(-1, 3).astype(int)
    keys, counts = np.unique(q, axis=0, return_counts=True)
    order = np.argsort(-counts)[:5]
    palette = [{"hex": "#%02x%02x%02x" % tuple(keys[i]), "share": round(float(counts[i]/len(q)), 3)} for i in order]
    # warm/cool bias: mean(R) - mean(B)
    warm = float(a[..., 0].mean() - a[..., 2].mean())
    # tint bias in shadows vs highlights (split-toning)
    sh, hi = lum <= p(25), lum >= p(75)
    def tint(m): return [round(float(a[..., c][m].mean()), 1) for c in range(3)]
    # grain: residual after gaussian blur, measured on flat (low-gradient) pixels only
    g = Image.fromarray(lum.astype(np.uint8))
    blur = np.asarray(g.filter(ImageFilter.GaussianBlur(2)), dtype=np.float32)
    resid = lum - blur
    gy, gx = np.gradient(blur)
    flat = (np.hypot(gx, gy) < 1.5)
    grain = float(resid[flat].std()) if flat.sum() > 500 else float(resid.std())
    # sharpness: variance of Laplacian-like second difference
    lap = (-4*lum[1:-1, 1:-1] + lum[:-2, 1:-1] + lum[2:, 1:-1] + lum[1:-1, :-2] + lum[1:-1, 2:])
    sharp = float(lap.var())
    # vignette: corners vs ring around the centre (style, not content)
    H, W = lum.shape; n = max(4, int(min(H, W)*0.15))
    corners = np.mean([lum[:n, :n].mean(), lum[:n, -n:].mean(), lum[-n:, :n].mean(), lum[-n:, -n:].mean()])
    vignette = float(lum[H//4:3*H//4, W//4:3*W//4].mean() - corners)
    return {
        "size": f"{w}x{h}", "aspect": round(w/h, 3),
        "mean_luma": round(float(lum.mean()), 1),
        "contrast_std": round(float(lum.std()), 1),
        "black_point_p2": round(p(2), 1), "white_point_p98": round(p(98), 1),
        "dynamic_range_p98_p2": round(p(98)-p(2), 1),
        "mean_saturation": round(float(sat.mean()), 3),
        "warm_minus_cool_RB": round(warm, 1),
        "shadow_rgb": tint(sh), "highlight_rgb": tint(hi),
        "grain_std": round(grain, 2),
        "sharpness_lapvar": round(sharp, 1),
        "vignette_centre_minus_corner": round(vignette, 1),
        "palette": palette,
    }

def layout_signature(path):
    im, _ = load(path, 64)
    g = np.asarray(im.convert("L").resize((32, 32), Image.BILINEAR), dtype=np.float32)
    return g

def ncc(x, y):
    x = x - x.mean(); y = y - y.mean()
    d = np.sqrt((x*x).sum() * (y*y).sum())
    return float((x*y).sum()/d) if d > 0 else 0.0

def dhash(g):
    s = np.asarray(Image.fromarray(g.astype(np.uint8)).resize((9, 8)), dtype=np.float32)
    return (s[:, 1:] > s[:, :-1]).flatten()

def compare(ref, gen):
    a, b = fingerprint(ref), fingerprint(gen)
    # (key, tolerance, hint if gen too high, hint if gen too low)
    checks = [
        ("mean_luma", 12, "overall too bright", "overall too dark"),
        ("contrast_std", 8, "contrast too strong / not hazy enough", "contrast too weak / too hazy"),
        ("black_point_p2", 15, "blacks lifted too much (too faded)", "blacks too deep (need more matte/haze)"),
        ("white_point_p98", 15, "highlights too hot", "highlights too dull"),
        ("mean_saturation", 0.05, "too saturated", "too desaturated"),
        ("warm_minus_cool_RB", 12, "too warm", "too cool"),
        ("grain_std", 1.2, "too grainy", "too clean / grain missing"),
        ("vignette_centre_minus_corner", 12, "vignette too strong", "vignette too weak"),
    ]
    print(f"reference: {ref}\ngenerated: {gen}\n\n== STYLE MATCH ==")
    ok = True
    for k, tol, hi, lo in checks:
        d = b[k]-a[k]; p = abs(d) <= tol; ok &= p
        print(f"{'PASS' if p else 'FAIL'} {k}: ref {a[k]} gen {b[k]} diff {d:+.2f} (tol ±{tol})" + ("" if p else f" -> {hi if d>0 else lo}"))
    # sharpness is relative (ratio), not absolute
    ra = b["sharpness_lapvar"]/max(a["sharpness_lapvar"], 1e-6)
    p = 0.5 <= ra <= 2.0; ok &= p
    print(f"{'PASS' if p else 'FAIL'} sharpness ratio gen/ref: {ra:.2f} (0.5-2.0)" + ("" if p else (" -> too sharp" if ra > 2 else " -> too soft; fix by regenerating, do not just sharpen")))
    print("palette ref:", " ".join(f"{c['hex']}({c['share']})" for c in a["palette"]))
    print("palette gen:", " ".join(f"{c['hex']}({c['share']})" for c in b["palette"]))

    print("\n== DUPLICATE CHECK (must NOT look like the reference) ==")
    ga, gb = layout_signature(ref), layout_signature(gen)
    c1, c2 = ncc(ga, gb), ncc(ga, gb[:, ::-1])
    hd = int((dhash(ga) != dhash(gb)).sum()); hdm = int((dhash(ga) != dhash(gb[:, ::-1])).sum())
    dup = max(c1, c2) > 0.55 or min(hd, hdm) < 14
    print(f"layout correlation {c1:+.2f} (mirrored {c2:+.2f}); dHash distance {hd}/64 (mirrored {hdm}/64)")
    print(f"{'FAIL' if dup else 'PASS'} {'looks like a copy/mirror of the reference layout -> regenerate from the style text only, with a different subject' if dup else 'layout is different from the reference'}")
    ok &= not dup
    print("\nRESULT:", "PASS: same style, different image" if ok else "FAIL: fix only the failing items and regenerate")
    return 0 if ok else 2

def main():
    if len(sys.argv) < 2: print(__doc__); return 1
    if sys.argv[1] == "--compare" and len(sys.argv) >= 4: return compare(sys.argv[2], sys.argv[3])
    fp = fingerprint(sys.argv[1])
    if "--json" in sys.argv: print(json.dumps(fp, indent=2))
    else:
        for k, v in fp.items(): print(f"- {k}: {v}")
    return 0

if __name__ == "__main__": sys.exit(main())
