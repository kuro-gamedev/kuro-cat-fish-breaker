import os
import zipfile
from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_IMAGE = os.path.join(BASE_DIR, "badges_sheet.png")
OUTPUT_DIR = os.path.join(BASE_DIR, "fish_badges_pack")

BADGE_NAMES = [
    "01_small_fish",
    "02_mackerel",
    "03_red_snapper",
    "04_tuna",
    "05_blue_whale",
    "06_golden_whale"
]

SIZES = [72, 36, 18]

def remove_white_bg(img, tolerance=30):
    img = img.convert("RGBA")
    datas = img.getdata()
    new_data = []
    for item in datas:
        # 白に近いピクセルを透明化
        if item[0] > 255 - tolerance and item[1] > 255 - tolerance and item[2] > 255 - tolerance:
            new_data.append((255, 255, 255, 0))
        else:
            new_data.append(item)
    img.putdata(new_data)
    return img

def trim_and_pad_square(img, pad_ratio=0.08):
    bbox = img.getbbox()
    if not bbox:
        return img
    cropped = img.crop(bbox)
    w, h = cropped.size
    max_side = int(max(w, h) * (1 + pad_ratio * 2))
    square = Image.new("RGBA", (max_side, max_side), (0, 0, 0, 0))
    paste_x = (max_side - w) // 2
    paste_y = (max_side - h) // 2
    square.paste(cropped, (paste_x, paste_y))
    return square

def process_badges():
    if not os.path.exists(INPUT_IMAGE):
        print(f"エラー: {INPUT_IMAGE} が見つかりません。画像を配置してください。")
        return

    sheet = Image.open(INPUT_IMAGE)
    w, h = sheet.size
    cols, rows = 3, 2
    cell_w = w // cols
    cell_h = h // rows

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    zip_path = os.path.join(BASE_DIR, "KuroCat_Fish_Sub_Badges.zip")

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        idx = 0
        for r in range(rows):
            for c in range(cols):
                if idx >= len(BADGE_NAMES):
                    break
                name = BADGE_NAMES[idx]
                box = (c * cell_w, r * cell_h, (c + 1) * cell_w, (r + 1) * cell_h)
                cell_img = sheet.crop(box)

                transparent_img = remove_white_bg(cell_img)
                square_img = trim_and_pad_square(transparent_img)

                badge_folder = os.path.join(OUTPUT_DIR, name)
                os.makedirs(badge_folder, exist_ok=True)

                for sz in SIZES:
                    resized = square_img.resize((sz, sz), Image.Resampling.LANCZOS)
                    filename = f"{name}_{sz}x{sz}.png"
                    filepath = os.path.join(badge_folder, filename)
                    resized.save(filepath, "PNG")
                    zf.write(filepath, arcname=f"{name}/{filename}")

                print(f"完了: {name} (72px / 36px / 18px)")
                idx += 1

    print(f"\nすべてのバッジ生成とZIP梱包が完了しました！\n出力先: {zip_path}")

if __name__ == "__main__":
    process_badges()
