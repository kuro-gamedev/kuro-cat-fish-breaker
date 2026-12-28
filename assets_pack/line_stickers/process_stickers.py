import os
from collections import deque
from PIL import Image
import numpy as np

# パス設定
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "raw")
OUT_DIR = os.path.join(BASE_DIR, "output")
os.makedirs(OUT_DIR, exist_ok=True)

INPUT_FILE = os.path.join(RAW_DIR, "sheet_01.png")
COLS = 4
ROWS = 4

# LINEスタンプ規定値
MAX_W = 370
MAX_H = 320
MARGIN = 12

def make_even(n):
    return n if n % 2 == 0 else n + 1

def remove_outer_white_bg(img, threshold=230):
    img = img.convert("RGBA")
    data = np.array(img)
    h, w, _ = data.shape
    r, g, b = data[:, :, 0], data[:, :, 1], data[:, :, 2]

    # 白〜薄いグレー（もや部分）の候補マスク
    is_bg_candidate = (r > threshold) & (g > threshold) & (b > threshold)

    # セルの外周4辺からつながっている領域だけを背景として抽出（輪郭内の白は保護）
    visited = np.zeros((h, w), dtype=bool)
    queue = deque()

    for x in range(w):
        for y in (0, h - 1):
            if is_bg_candidate[y, x] and not visited[y, x]:
                visited[y, x] = True
                queue.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if is_bg_candidate[y, x] and not visited[y, x]:
                visited[y, x] = True
                queue.append((y, x))

    while queue:
        cy, cx = queue.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg_candidate[ny, nx]:
                visited[ny, nx] = True
                queue.append((ny, nx))

    data[visited, 3] = 0
    return Image.fromarray(data)

def process_cell(cell_img, index):
    # 1. 外周からの背景透過（もや除去＋内側白保護）
    trans_img = remove_outer_white_bg(cell_img, threshold=230)
    
    # 2. 透明部分のオートクロップ
    bbox = trans_img.getbbox()
    if not bbox:
        print(f"[{index:02d}] 空のセルのためスキップしました")
        return None
    cropped = trans_img.crop(bbox)
    
    # 3. 余白を含めて 370x320 以内に収まるようリサイズ
    target_max_w = MAX_W - (MARGIN * 2)
    target_max_h = MAX_H - (MARGIN * 2)
    
    w, h = cropped.size
    ratio = min(target_max_w / w, target_max_h / h)
    new_w = int(w * ratio)
    new_h = int(h * ratio)
    resized = cropped.resize((new_w, new_h), Image.Resampling.LANCZOS)
    
    # 4. 余白を足してキャンバスサイズを偶数pxに調整
    canvas_w = make_even(new_w + MARGIN * 2)
    canvas_h = make_even(new_h + MARGIN * 2)
    
    canvas_w = min(canvas_w, MAX_W)
    canvas_h = min(canvas_h, MAX_H)
    
    final_img = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    paste_x = (canvas_w - new_w) // 2
    paste_y = (canvas_h - new_h) // 2
    final_img.paste(resized, (paste_x, paste_y))
    
    out_path = os.path.join(OUT_DIR, f"{index:02d}.png")
    final_img.save(out_path, "PNG")
    print(f"保存完了: {index:02d}.png ({canvas_w}x{canvas_h}px)")
    return final_img

def create_main_and_tab(sticker_img):
    main_canvas = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
    s_main = sticker_img.copy()
    s_main.thumbnail((220, 220), Image.Resampling.LANCZOS)
    main_canvas.paste(s_main, ((240 - s_main.width) // 2, (240 - s_main.height) // 2))
    main_canvas.save(os.path.join(OUT_DIR, "main.png"), "PNG")
    
    tab_canvas = Image.new("RGBA", (96, 74), (0, 0, 0, 0))
    s_tab = sticker_img.copy()
    s_tab.thumbnail((86, 66), Image.Resampling.LANCZOS)
    tab_canvas.paste(s_tab, ((96 - s_tab.width) // 2, (74 - s_tab.height) // 2))
    tab_canvas.save(os.path.join(OUT_DIR, "tab.png"), "PNG")
    print("保存完了: main.png (240x240px), tab.png (96x74px)")

def main():
    if not os.path.exists(INPUT_FILE):
        print(f"エラー: {INPUT_FILE} が見つかりません。rawフォルダに画像を配置してください。")
        return

    sheet = Image.open(INPUT_FILE)
    sheet_w, sheet_h = sheet.size
    cell_w = sheet_w // COLS
    cell_h = sheet_h // ROWS

    idx = 1
    first_sticker = None
    for r in range(ROWS):
        for c in range(COLS):
            left = c * cell_w
            upper = r * cell_h
            right = left + cell_w
            lower = upper + cell_h
            cell = sheet.crop((left, upper, right, lower))
            res = process_cell(cell, idx)
            if idx == 1 and res is not None:
                first_sticker = res
            idx += 1

    if first_sticker:
        create_main_and_tab(first_sticker)

if __name__ == "__main__":
    main()
