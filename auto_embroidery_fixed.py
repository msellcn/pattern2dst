'''
可作为调用inkstitch的参考 20260314
'''
import cv2
import numpy as np
import subprocess
import os
import time
import sys
import math
import hashlib
from pathlib import Path

# -----------------------------------------------------------------------------
# 配置
# -----------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent

INPUT_IMAGE = "input_alpha.png"
OUTPUT_SVG = "output.svg"
OUTPUT_DST = "output.dst"
VISUAL_PNG = "dst_visual.png"
INKSCAPE_PATH = r"C:\Program Files\Inkscape\bin\inkscape.exe"
MAX_IMAGE_SIZE = (800, 600)
CLI_TIMEOUT = 180
CANVAS_SIZE = (1000, 1000)
CANVAS_MARGIN = 30

# 刺绣参数
STITCH_PARAMS = {
    "fill_method": "tatami",
    "angle": 0,
    "row_spacing": 3.0,
    "stitch_length": 4.0,
}
STITCH_COLORS = {
    "running": (255, 0, 0),
    "satin": (136, 0, 255),
    "tatami": (255, 136, 0),
    "jump": (140, 140, 140),
    "default": (0, 0, 255),
}
STITCH_SIZE = 2


# -----------------------------------------------------------------------------
# 工具函数
# -----------------------------------------------------------------------------
def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}")


def abs_path(path_like: str | Path) -> Path:
    p = Path(path_like)
    return p if p.is_absolute() else (SCRIPT_DIR / p).resolve()


def file_md5(path: Path, chunk_size: int = 1024 * 1024) -> str:
    h = hashlib.md5()
    with path.open("rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()[:12]


def log_file_info(path: Path, label: str) -> None:
    if not path.exists():
        log(f"{label}: 不存在 -> {path}")
        return
    stat = path.stat()
    mtime = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(stat.st_mtime))
    log(
        f"{label}: path={path} | size={stat.st_size} bytes | mtime={mtime} | md5={file_md5(path)}"
    )


def remove_old_outputs(*paths: Path) -> None:
    for p in paths:
        if p.exists():
            p.unlink()
            log(f"已删除旧文件：{p}")


def windows_creationflags() -> int:
    return getattr(subprocess, "CREATE_NO_WINDOW", 0)


def check_inkscape_cli_health(inkscape_path: Path) -> bool:
    log("=== 检查 Inkscape CLI 状态 ===")
    if not inkscape_path.exists():
        log(f"❌ Inkscape 路径不存在：{inkscape_path}")
        return False
    try:
        result = subprocess.run(
            [str(inkscape_path), "--version"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=30,
            creationflags=windows_creationflags(),
            encoding="utf-8",
            errors="ignore",
        )
        if result.returncode != 0:
            log(f"❌ Inkscape --version 返回码异常：{result.returncode}")
            log(result.stderr.strip())
            return False
        log(f"✅ Inkscape 版本：{result.stdout.strip()}")
    except Exception as e:
        log(f"❌ Inkscape CLI 异常：{e}")
        return False

    inkscape_bin = str(inkscape_path.parent)
    if inkscape_bin not in os.environ.get("PATH", ""):
        os.environ["PATH"] = f"{inkscape_bin};{os.environ.get('PATH', '')}"
        log(f"⚠️ 已临时添加到 PATH：{inkscape_bin}")

    log("=== Inkscape CLI 检查通过 ===")
    return True


def contour_bbox(contours: list[np.ndarray]) -> tuple[float, float, float, float]:
    all_pts = np.vstack(contours).reshape(-1, 2).astype(np.float32)
    min_x = float(np.min(all_pts[:, 0]))
    min_y = float(np.min(all_pts[:, 1]))
    max_x = float(np.max(all_pts[:, 0]))
    max_y = float(np.max(all_pts[:, 1]))
    return min_x, min_y, max_x, max_y


def process_image(image_path: Path):
    log("=== 处理输入图片 ===")
    img_bgra = cv2.imread(str(image_path), cv2.IMREAD_UNCHANGED)
    if img_bgra is None:
        log(f"❌ 无法读取输入图：{image_path}")
        return None, None, None, None

    if img_bgra.ndim != 3 or img_bgra.shape[2] != 4:
        log("❌ 输入不是 4 通道透明 PNG")
        return None, None, None, None

    orig_h, orig_w = img_bgra.shape[:2]
    scale = 1.0
    resized = False

    if orig_w > MAX_IMAGE_SIZE[0] or orig_h > MAX_IMAGE_SIZE[1]:
        scale = min(MAX_IMAGE_SIZE[0] / orig_w, MAX_IMAGE_SIZE[1] / orig_h)
        new_w = max(1, int(round(orig_w * scale)))
        new_h = max(1, int(round(orig_h * scale)))
        img_bgra = cv2.resize(img_bgra, (new_w, new_h), interpolation=cv2.INTER_AREA)
        resized = True
        log(f"✅ 图片缩放：{orig_w}x{orig_h} -> {new_w}x{new_h} | scale={scale:.6f}")
    else:
        log(f"✅ 图片尺寸无需缩放：{orig_w}x{orig_h} | scale=1.0")

    alpha = img_bgra[:, :, 3]
    _, mask = cv2.threshold(alpha, 1, 255, cv2.THRESH_BINARY)

    kernel = np.ones((2, 2), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        log("❌ 未提取到轮廓")
        return img_bgra, scale, [], None

    min_x, min_y, max_x, max_y = contour_bbox(contours)
    bbox_w = max_x - min_x
    bbox_h = max_y - min_y
    log(
        f"✅ 提取到 {len(contours)} 个外轮廓 | contour_bbox=({min_x:.1f}, {min_y:.1f})-({max_x:.1f}, {max_y:.1f}) | size={bbox_w:.1f}x{bbox_h:.1f}"
    )

    meta = {
        "orig_size": (orig_w, orig_h),
        "work_size": (img_bgra.shape[1], img_bgra.shape[0]),
        "scale": scale,
        "resized": resized,
        "contour_bbox": (min_x, min_y, max_x, max_y),
    }
    return img_bgra, scale, contours, meta


def generate_inkstitch_svg(contours: list[np.ndarray], output_path: Path) -> bool:
    log("=== 生成 Ink/Stitch SVG ===")
    if not contours:
        log("❌ 无轮廓数据")
        return False

    # 注意：这里不能再乘 scale。contours 已经处于当前工作图坐标系。
    min_x, min_y, max_x, max_y = contour_bbox(contours)
    margin = 4.0
    bbox_w = max_x - min_x
    bbox_h = max_y - min_y
    svg_width = max(1, int(math.ceil(bbox_w + margin * 2)))
    svg_height = max(1, int(math.ceil(bbox_h + margin * 2)))

    log(
        f"SVG 画布尺寸：{svg_width}x{svg_height} | source_bbox={bbox_w:.1f}x{bbox_h:.1f} | margin={margin}"
    )

    svg_lines = [
        '<?xml version="1.0" encoding="UTF-8" standalone="no"?>',
        (
            f'<svg width="{svg_width}px" height="{svg_height}px" '
            f'viewBox="0 0 {svg_width} {svg_height}" '
            'xmlns="http://www.w3.org/2000/svg" '
            'xmlns:inkstitch="http://inkstitch.org/namespaces/inkstitch">'
        ),
    ]

    for idx, cnt in enumerate(contours):
        pts = cnt.reshape(-1, 2).astype(np.float32)
        pts[:, 0] = pts[:, 0] - min_x + margin
        pts[:, 1] = pts[:, 1] - min_y + margin
        pts = np.round(pts).astype(int)

        if len(pts) < 3:
            log(f"⚠️ contour[{idx}] 点数不足，跳过")
            continue

        path_tokens = [f"M {pts[0, 0]} {pts[0, 1]}"]
        for x, y in pts[1:]:
            path_tokens.append(f"L {x} {y}")
        path_tokens.append("Z")
        path_d = " ".join(path_tokens)

        attrs = [
            f'id="path_{idx}"',
            f'd="{path_d}"',
            'fill="#0000ff"',
            'stroke="none"',
            f'inkstitch:fill_method="{STITCH_PARAMS["fill_method"]}"',
            f'inkstitch:angle="{STITCH_PARAMS["angle"]}"',
            f'inkstitch:row_spacing="{STITCH_PARAMS["row_spacing"]}"',
            f'inkstitch:stitch_length="{STITCH_PARAMS["stitch_length"]}"',
            'inkstitch:lock="true"',
        ]
        svg_lines.append(f'  <path {" ".join(attrs)}/>')

    svg_lines.append("</svg>")
    output_path.write_text("\n".join(svg_lines), encoding="utf-8")
    log(f"✅ SVG 生成成功：{output_path}")
    log_file_info(output_path, "SVG 文件")
    return True


def call_inkstitch_cli_export(inkscape_path: Path, svg_path: Path, dst_path: Path) -> bool:
    log("=== CLI 调用 Ink/Stitch 导出 DST ===")
    cmd = [
        str(inkscape_path),
        "--batch-process",
        str(svg_path),
        "--export-type=dst",
        f"--export-filename={dst_path}",
    ]
    log(f"执行命令：{' '.join(cmd)}")

    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=CLI_TIMEOUT,
            creationflags=windows_creationflags(),
            encoding="utf-8",
            errors="ignore",
        )
        if result.stdout.strip():
            log(f"CLI stdout:\n{result.stdout.strip()}")
        if result.stderr.strip():
            log(f"CLI stderr:\n{result.stderr.strip()}")

        if result.returncode != 0:
            log(f"❌ Inkscape CLI 返回码异常：{result.returncode}")
            return False

        if dst_path.exists() and dst_path.stat().st_size > 512:
            log(f"✅ DST 导出成功：{dst_path.stat().st_size} bytes")
            log_file_info(dst_path, "DST 文件")
            return True

        log("❌ DST 未生成或文件过小")
        return False
    except subprocess.TimeoutExpired:
        log(f"❌ CLI 超时：{CLI_TIMEOUT} 秒")
        return False
    except Exception as e:
        log(f"❌ CLI 异常：{e}")
        return False


# -----------------------------------------------------------------------------
# DST 解析（按 Tajima DST 三字节格式）
# 参考：pyembroidery DstReader.py 与 DST 格式说明
# -----------------------------------------------------------------------------
def _getbit(b: int, pos: int) -> int:
    return (b >> pos) & 1


def decode_dx(b0: int, b1: int, b2: int) -> int:
    x = 0
    x += _getbit(b2, 2) * (+81)
    x += _getbit(b2, 3) * (-81)
    x += _getbit(b1, 2) * (+27)
    x += _getbit(b1, 3) * (-27)
    x += _getbit(b0, 2) * (+9)
    x += _getbit(b0, 3) * (-9)
    x += _getbit(b1, 0) * (+3)
    x += _getbit(b1, 1) * (-3)
    x += _getbit(b0, 0) * (+1)
    x += _getbit(b0, 1) * (-1)
    return x


def decode_dy(b0: int, b1: int, b2: int) -> int:
    y = 0
    y += _getbit(b2, 5) * (+81)
    y += _getbit(b2, 4) * (-81)
    y += _getbit(b1, 5) * (+27)
    y += _getbit(b1, 4) * (-27)
    y += _getbit(b0, 5) * (+9)
    y += _getbit(b0, 4) * (-9)
    y += _getbit(b1, 7) * (+3)
    y += _getbit(b1, 6) * (-3)
    y += _getbit(b0, 7) * (+1)
    y += _getbit(b0, 6) * (-1)
    # pyembroidery 在读取 DST 时返回 -y，使坐标系更适合常规屏幕预览
    return -y


def parse_dst_file(dst_path: Path) -> list[dict]:
    log("=== 解析 DST 文件（正确三字节格式） ===")
    if not dst_path.exists() or dst_path.stat().st_size <= 512:
        log("❌ DST 文件无效")
        return []

    stitches: list[dict] = []
    x = 0
    y = 0
    move_count = 0
    jump_count = 0
    color_count = 0

    with dst_path.open("rb") as f:
        f.seek(512)
        while True:
            block = f.read(3)
            if len(block) != 3:
                break
            b0, b1, b2 = block[0], block[1], block[2]
            dx = decode_dx(b0, b1, b2)
            dy = decode_dy(b0, b1, b2)

            x += dx
            y += dy

            if (b2 & 0b11110011) == 0b11110011:
                stitches.append({"x": x, "y": y, "cmd": "end"})
                break
            elif (b2 & 0b11000011) == 0b11000011:
                color_count += 1
                stitches.append({"x": x, "y": y, "cmd": "color"})
            elif (b2 & 0b10000011) == 0b10000011:
                jump_count += 1
                stitches.append({"x": x, "y": y, "cmd": "jump"})
            else:
                move_count += 1
                stitches.append({"x": x, "y": y, "cmd": "stitch"})

    if not stitches:
        log("❌ 未解析到针迹")
        return []

    xs = [s["x"] for s in stitches]
    ys = [s["y"] for s in stitches]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    log(
        f"✅ 解析完成：total={len(stitches)} | stitch={move_count} jump={jump_count} color={color_count} | dst_bbox=({min_x},{min_y})-({max_x},{max_y}) | size={max_x-min_x}x{max_y-min_y}"
    )
    return stitches


def draw_stitch_preview(stitches: list[dict], output_path: Path) -> bool:
    log("=== 生成 DST 预览图（按 bbox 自适应） ===")
    if not stitches:
        log("❌ 无针迹数据")
        return False

    canvas_w, canvas_h = CANVAS_SIZE
    canvas = np.ones((canvas_h, canvas_w, 3), dtype=np.uint8) * 255

    xs = [s["x"] for s in stitches]
    ys = [s["y"] for s in stitches]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    bbox_w = max(1, max_x - min_x)
    bbox_h = max(1, max_y - min_y)

    scale_x = (canvas_w - 2 * CANVAS_MARGIN) / bbox_w
    scale_y = (canvas_h - 2 * CANVAS_MARGIN) / bbox_h
    scale = min(scale_x, scale_y)

    log(
        f"预览缩放：bbox={bbox_w}x{bbox_h} | canvas={canvas_w}x{canvas_h} | scale={scale:.4f}"
    )

    def map_pt(s: dict) -> tuple[int, int]:
        px = int(round((s["x"] - min_x) * scale + CANVAS_MARGIN))
        py = int(round((s["y"] - min_y) * scale + CANVAS_MARGIN))
        return px, py

    prev = None
    for s in stitches:
        pt = map_pt(s)
        cmd = s["cmd"]

        if cmd == "jump":
            cv2.circle(canvas, pt, STITCH_SIZE, STITCH_COLORS["jump"], -1)
            prev = s
            continue

        if prev is not None and prev["cmd"] == "stitch" and cmd == "stitch":
            p1 = map_pt(prev)
            color = STITCH_COLORS["tatami"]
            color_bgr = (color[2], color[1], color[0])
            cv2.line(canvas, p1, pt, color_bgr, 1)
            cv2.circle(canvas, pt, STITCH_SIZE, color_bgr, -1)
        elif cmd == "stitch":
            color = STITCH_COLORS["tatami"]
            color_bgr = (color[2], color[1], color[0])
            cv2.circle(canvas, pt, STITCH_SIZE, color_bgr, -1)

        prev = s

    cv2.imwrite(str(output_path), canvas)
    log(f"✅ 预览图生成成功：{output_path}")
    log_file_info(output_path, "预览 PNG")
    return True


# -----------------------------------------------------------------------------
# 主流程
# -----------------------------------------------------------------------------
def main():
    input_path = abs_path(sys.argv[1]) if len(sys.argv) > 1 else abs_path(INPUT_IMAGE)
    svg_path = abs_path(sys.argv[2]) if len(sys.argv) > 2 else abs_path(OUTPUT_SVG)
    dst_path = abs_path(sys.argv[3]) if len(sys.argv) > 3 else abs_path(OUTPUT_DST)
    visual_path = abs_path(sys.argv[4]) if len(sys.argv) > 4 else abs_path(VISUAL_PNG)
    inkscape_path = abs_path(INKSCAPE_PATH)

    log("=== 启动修正版 ===")
    log(f"脚本目录：{SCRIPT_DIR}")
    log(f"输入图：{input_path}")
    log(f"SVG 输出：{svg_path}")
    log(f"DST 输出：{dst_path}")
    log(f"预览输出：{visual_path}")
    log(f"Inkscape：{inkscape_path}")

    if not input_path.exists():
        log("❌ 输入图不存在")
        sys.exit(1)

    start = time.time()
    remove_old_outputs(svg_path, dst_path, visual_path)

    if not check_inkscape_cli_health(inkscape_path):
        sys.exit(1)

    _, _, contours, meta = process_image(input_path)
    if not contours:
        sys.exit(1)

    log(
        f"工作图尺寸：{meta['work_size'][0]}x{meta['work_size'][1]} | 原图尺寸：{meta['orig_size'][0]}x{meta['orig_size'][1]} | image_scale={meta['scale']:.6f}"
    )

    if not generate_inkstitch_svg(contours, svg_path):
        sys.exit(1)

    if not call_inkstitch_cli_export(inkscape_path, svg_path, dst_path):
        sys.exit(1)

    stitches = parse_dst_file(dst_path)
    if not draw_stitch_preview(stitches, visual_path):
        sys.exit(1)

    elapsed = time.time() - start
    log(f"=== 执行完成，总耗时：{elapsed:.2f} 秒 ===")


if __name__ == "__main__":
    main()
