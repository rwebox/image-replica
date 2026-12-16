#!/usr/bin/env python3
"""图片复刻拆解工具：自动提取可量化项（尺寸/宽高比/主色/明暗/饱和度/对比度/黑白场），
生成13大类拆解表骨架，视觉模型/人工填其余项，再拼锁定式提示词。
用法: python3 analyze.py <图片> [--out 拆解.md]
      python3 analyze.py --compare <原图> <生成图>   # 量化验收：风格指标偏差判定
依赖: Pillow（无则只输出模板）"""
import sys, colorsys, json
from collections import Counter

CATEGORIES = [
 ("一、画幅与规格","宽高比/像素分辨率/横竖屏/景别/裁切范围/主体占画面比例"),
 ("二、构图","机位高度/拍摄角度/主体位置/留白/镜头视角/引导线/对称框中框/视线方向/视觉焦点"),
 ("三、主体（人物）","年龄性别/脸型五官/肤色肤质/表情视线/发型发色/妆容/服装/配饰/姿势手部姿态"),
 ("四、主体（物体/道具）","种类数量/造型颜色材质/大小比例/摆放持握位置/包装Logo文字"),
 ("五、背景与环境","场景类型/背景元素/虚化程度/背景色调明暗/氛围/时代地域季节"),
 ("六、光线","光向/光质/主辅光光比/光源类型/色温/阴影软硬/高光/光晕眼神光"),
 ("七、色彩与滤镜风格","主色辅助点缀/饱和度/对比度/色调倾向/滤镜类型/颗粒暗角漏光/风格参照"),
 ("八、镜头与成像","焦段/景深/光圈虚实/背景光斑形状大小/透视/对焦清晰度/快门感"),
 ("九、材质与质感细节","皮肤质感/毛发/面料/反光/表面纹理"),
 ("十、氛围与情绪","整体情绪/氛围关键词/节奏张力/静动感"),
 ("十一、声音与动态","视频才用:动作幅度/微动作/镜头运动/运镜节奏/BGM口型"),
 ("十二、约束与排除项","不要的元素/禁止项/保留项/数量约束/身份一致性"),
 ("十三、生成技术参数","模型/生成数量/参考图用途/输出格式/后期用途"),
]

def auto_stats(path):
    try:
        from PIL import Image
    except ImportError:
        return {"note":"未装Pillow，跳过自动统计"}
    im = Image.open(path).convert("RGB")
    w,h = im.size
    small = im.resize((64,64))
    px = list(small.getdata())
    # 主色：量化到32级取前5
    q = Counter((r//32*32,g//32*32,b//32*32) for r,g,b in px)
    top = ["#%02x%02x%02x"%c for c,_ in q.most_common(5)]
    lums = [0.299*r+0.587*g+0.114*b for r,g,b in px]
    lum = sum(lums)/len(lums)
    sat = sum(colorsys.rgb_to_hsv(r/255,g/255,b/255)[1] for r,g,b in px)/len(px)
    # 对比度：明度标准差；黑白场：明度5%/95%分位（雾面图黑场抬高、白场压低、标准差小）
    var = sum((x-lum)**2 for x in lums)/len(lums)
    sl = sorted(lums)
    black = sl[int(len(sl)*0.05)]; white = sl[int(len(sl)*0.95)]
    from math import gcd
    g = gcd(w,h)
    # 明暗分布：抓光线方向/左右镜像（五项风格指标抓不到：镜像图明度/对比照样合格）
    lum_px=[0.299*r+0.587*g+0.114*b for r,g,b in px]
    def region(x0,x1,y0,y1):
        vals=[lum_px[y*64+x] for y in range(y0,y1) for x in range(x0,x1)]
        return sum(vals)/len(vals)
    left_right=region(0,32,0,64)-region(32,64,0,64)
    top_bottom=region(0,64,0,32)-region(0,64,32,64)
    # 光强弱分布：中心脸区（画面中央50%x50%）vs 四角背景（四角各约20%x20%），
    # 抓「脸被打成最亮、背景压太暗」——全图均值合格也可能光强分布全反
    center_face=region(16,48,16,48)
    n=13
    corners=(region(0,n,0,n)+region(64-n,64,0,n)+region(0,n,64-n,64)+region(64-n,64,64-n,64))/4
    p90=sl[int(len(sl)*0.90)]; p10=sl[int(len(sl)*0.10)]
    light_ratio=p90/p10 if p10>0 else 0
    return {"尺寸":f"{w}x{h}","宽高比":f"{w//g}:{h//g}","方向":"竖版" if h>w else "横版" if w>h else "方形",
            "主色Top5":top,"平均明度(0-255)":round(lum,1),"平均饱和度(0-1)":round(sat,3),
            "对比度(明度标准差)":round(var**0.5,1),"黑场(5%分位)":round(black,1),"白场(95%分位)":round(white,1),
            "左右明度差(左-右)":round(left_right,1),"上下明度差(上-下)":round(top_bottom,1),
            "中心脸区明度":round(center_face,1),"四角背景明度":round(corners,1),
            "光比(p90/p10)":round(light_ratio,2)}

def compare(orig, gen):
    """量化验收：一模一样风格硬标准。任一指标超阈值判不合格，给返工方向。"""
    a, b = auto_stats(orig), auto_stats(gen)
    checks = [  # (指标, 容差, 偏高时返工方向, 偏低时返工方向)
        ("平均明度(0-255)", 12, "生成图偏亮：压曝光/降高光", "生成图偏暗：提曝光/抬阴影"),
        ("平均饱和度(0-1)", 0.05, "生成图饱和偏高：降饱和向原图色调靠", "生成图饱和偏低：适当补色"),
        ("对比度(明度标准差)", 8, "生成图对比偏强、雾面太轻：加雾、抬黑场、压白场、降对比重跑", "生成图对比偏弱、雾过头：减雾、压黑场"),
        ("黑场(5%分位)", 15, "生成图黑场抬太高（发灰过头）：压暗部", "生成图黑场太低（暗部死黑、雾不够）：抬黑场加雾重跑"),
        ("白场(95%分位)", 15, "生成图白场太亮（高光溢出过头）：压高光", "生成图白场太低（高光发闷）：提高光泛白光晕"),
        ("左右明度差(左-右)", 25, "左右明暗分布反了：查是否左右镜像（道具/耳环/肩膀位置）、光源方向是否反了，改光线段重跑", "左右明暗分布反了：查是否左右镜像（道具/耳环/肩膀位置）、光源方向是否反了，改光线段重跑"),
        ("上下明度差(上-下)", 25, "上下明暗分布反了：查光源高低/顶光底光是否写反，改光线段重跑", "上下明暗分布反了：查光源高低/顶光底光是否写反，改光线段重跑"),
        # 光强弱四项（2026-12-14 实测加码）：均值合格不等于光强分布对
        ("中心脸区明度", 12, "脸太亮（主光打脸过强/脸成全图最亮）：减主光强度、脸部曝光向原图压，环境光补回来", "脸太暗：提面部受光，但别把背景一起压暗"),
        ("四角背景明度", 15, "四角背景太亮：压背景曝光/加暗角向原图靠", "四角背景太暗（背景被压死、环境光不够）：提环境光/背景亮度，别靠提脸补"),
        ("光比(p90/p10)", 0.4, "光比太高（明暗拉太开）：加雾/抬暗部/压高光收光比", "光比太低（明暗太扁、雾把层次吃没）：恢复高光与暗部层次，别只靠加雾"),
    ]
    print(f"原图: {orig}\n生成图: {gen}\n")
    ok = True
    for k, tol, hi, lo in checks:
        d = b[k] - a[k]
        passed = abs(d) <= tol
        ok = ok and passed
        print(f"{'✓' if passed else '✗ 不合格'} {k}: 原图{a[k]} 生成图{b[k]} 偏差{d:+.2f}（容差±{tol}）"
              + ("" if passed else f" → {hi if d>0 else lo}"))
    # 左右差方向必须同号：容差内但方向反了（左亮变右亮）同样不合格
    la, lb = a["左右明度差(左-右)"], b["左右明度差(左-右)"]
    sign_ok = (la > 0) == (lb > 0) and la != 0 and lb != 0
    ok = ok and sign_ok
    print(f"{'✓' if sign_ok else '✗ 不合格'} 左右差方向同号: 原图{la:+.1f}（{'左亮' if la>0 else '右亮'}） "
          f"生成图{lb:+.1f}（{'左亮' if lb>0 else '右亮'}）"
          + ("" if sign_ok else " → 光源左右方向反了/疑似镜像，改光线段方向重跑"))
    print("\n判定:", "合格（量化项）" if ok else "不合格，返工重跑直到相同")
    return 0 if ok else 2

def main():
    if len(sys.argv)<2: print(__doc__); return 1
    if sys.argv[1]=="--compare":
        return compare(sys.argv[2], sys.argv[3])
    path = sys.argv[1]
    stats = auto_stats(path)
    lines = [f"# 图片拆解表\n\n原图: `{path}`\n\n## 自动统计\n"]
    for k,v in stats.items(): lines.append(f"- {k}: {v}")
    lines.append("\n## 13大类逐项拆解（视觉模型/人工填写，每项写具体值，不写空话）\n")
    for name,hint in CATEGORIES:
        lines.append(f"### {name}\n<!-- {hint} -->\n- \n")
    lines.append("## 拼装输出\n\n### 正向提示词（锁定式）\n```\n[画幅锁定] \n[构图锁定] \n[人物锁定] \n[服装配饰锁定] \n[道具锁定] \n[背景锁定] \n[光线锁定] \n[色彩滤镜锁定] \n[镜头锁定] \n[材质锁定] \n[氛围锁定] \n```\n\n### 负面提示词\n```\n塑料皮肤, 过度磨皮, 油光, 肢体畸形, 多余手指, 多余人物, 水印, 文字, logo, 换脸漂移, 背景招牌可读文字\n```\n")
    out = "\n".join(lines)
    if "--out" in sys.argv:
        o = sys.argv[sys.argv.index("--out")+1]
        open(o,"w",encoding="utf-8").write(out); print(f"已写 {o}")
    else:
        print(out)
    return 0

if __name__=="__main__":
    sys.exit(main())
