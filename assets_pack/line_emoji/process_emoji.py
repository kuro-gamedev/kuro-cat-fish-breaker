import os
from collections import deque
from PIL import Image
import numpy as np

# パス設定
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "raw")
OUT_DIR = os.path.join(BASE_DIR, "output")
os.makedirs(OUT_DIR, exist_ok=True)

INPUT_FILE = os.path.join(RAW_DIR, "emoji_sheet.png")
COLS = 4
ROWS = 4

# LINE絵文字規定値（180x180px 正方形で出力すると文中でも単体でも一番見やすい）
EMOJI_SIZE = 180
PADDING = 4

def remove_outer_white_bg(img, threshold=230):
    img = img.convert("RGBA")
    data = np.array(img)
    h, w, _ = data.shape
    r, g, b = data[:, :, 0], data[:, :, 1], data[:, :, 2]

    is_bg_candidate = (r > threshold) & (g > threshold) & (b > threshold)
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

def process_emoji(cell_img, index):
    # 1. 背景透過（白いモヤ除去＋内側の白パーツ保護）
    trans_img = remove_outer_white_bg(cell_img, threshold=230)
    
    # 2. オートクロップ
    bbox = trans_img.getbbox()
    if not bbox:
        print(f"[{index:03d}] 空のセルのためスキップしました")
        return None
    cropped = trans_img.crop(bbox)
    
    # 3. 180x180px の枠内に最大サイズで収める
    max_inner = EMOJI_SIZE - (PADDING * 2)
    w, h = cropped.size
    ratio = min(max_inner / w, max_inner / h)
    new_w = int(w * ratio)
    new_h = int(h * ratio)
    resized = cropped.resize((new_w, new_h), Image.Resampling.LANCZOS)
    
    # 4. 180x180px の正方形キャンバス中央に配置
    final_img = Image.new("RGBA", (EMOJI_SIZE, EMOJI_SIZE), (0, 0, 0, 0))
    paste_x = (EMOJI_SIZE - new_w) // 2
    paste_y = (EMOJI_SIZE - new_h) // 2
    final_img.paste(resized, (paste_x, paste_y))
    
    out_path = os.path.join(OUT_DIR, f"{index:03d}.png")
    final_img.save(out_path, "PNG")
    print(f"保存完了: {index:03d}.png ({EMOJI_SIZE}x{EMOJI_SIZE}px)")
    return final_img

def create_tab(emoji_img):
    tab_canvas = Image.new("RGBA", (96, 74), (0, 0, 0, 0))
    e_tab = emoji_img.copy()
    e_tab.thumbnail((86, 66), Image.Resampling.LANCZOS)
    tab_canvas.paste(e_tab, ((96 - e_tab.width) // 2, (74 - e_tab.height) // 2))
    tab_canvas.save(os.path.join(OUT_DIR, "tab.png"), "PNG")
    print("保存完了: tab.png (96x74px)")

def main():
    if not os.path.exists(INPUT_FILE):
        print(f"エラー: {INPUT_FILE} が見つかりません。rawフォルダに emoji_sheet.png を配置してください。")
        return

    sheet = Image.open(INPUT_FILE)
    sheet_w, sheet_h = sheet.size
    cell_w = sheet_w // COLS
    cell_h = sheet_h // ROWS

    idx = 1
    first_emoji = None
    for r in range(ROWS):
        for c in range(COLS):
            left = c * cell_w
            upper = r * cell_h
            right = left + cell_w
            lower = upper + cell_h
            cell = sheet.crop((left, upper, right, lower))
            res = process_emoji(cell, idx)
            if idx == 1 and res is not None:
                first_emoji = res
            idx += 1

    if first_emoji:
        create_tab(first_emoji)

if __name__ == "__main__":
    main()
