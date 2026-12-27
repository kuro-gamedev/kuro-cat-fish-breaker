import os
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PACK_DIR = os.path.join(BASE_DIR, "fish_badges_pack")
OUT_THUMB = os.path.join(BASE_DIR, "thumbnail_fish_badges.png")

BADGE_NAMES = [
    "01_small_fish",
    "02_mackerel",
    "03_red_snapper",
    "04_tuna",
    "05_blue_whale",
    "06_golden_whale"
]

TIER_LABELS = ["1 Month", "2 Months", "3 Months", "6 Months", "9 Months", "1 Year"]

def get_font(size, bold=True):
    candidates = [
        "C:\\Windows\\Fonts\\arialbd.ttf" if bold else "C:\\Windows\\Fonts\\arial.ttf",
        "C:\\Windows\\Fonts\\meiryob.ttc" if bold else "C:\\Windows\\Fonts\\meiryo.ttc",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def create_gradient_bg(w, h):
    img = Image.new("RGBA", (w, h))
    draw = ImageDraw.Draw(img)
    top_color = (224, 242, 254)     # 爽やかな水色 (#e0f2fe)
    bottom_color = (254, 249, 195)  # 優しいクリーム色 (#fef9c3)
    for y in range(h):
        ratio = y / h
        r = int(top_color[0] * (1 - ratio) + bottom_color[0] * ratio)
        g = int(top_color[1] * (1 - ratio) + bottom_color[1] * ratio)
        b = int(top_color[2] * (1 - ratio) + bottom_color[2] * ratio)
        draw.line([(0, y), (w, y)], fill=(r, g, b, 255))
    return img
def build_thumbnail():
    W, H = 1200, 1200
    canvas = create_gradient_bg(W, H)
    draw = ImageDraw.Draw(canvas)

    # タイトルヘッダー
    font_title = get_font(64, bold=True)
    font_sub = get_font(30, bold=False)
    font_label = get_font(24, bold=True)
    font_chat = get_font(22, bold=True)

    draw.text((W // 2, 75), "KAWAII FISH SUB BADGES", fill=(15, 23, 42), font=font_title, anchor="mm")
    draw.text((W // 2, 135), "6 Evolution Tiers  |  72px  •  36px  •  18px  |  Transparent PNG", fill=(71, 85, 105), font=font_sub, anchor="mm")

    # メインの6種バッジカード（3列×2段）
    card_w, card_h = 320, 310
    start_x, start_y = 85, 195
    gap_x, gap_y = 35, 30

    loaded_icons = []
    for idx, name in enumerate(BADGE_NAMES):
        img_path = os.path.join(PACK_DIR, name, f"{name}_72x72.png")
        if not os.path.exists(img_path):
            print(f"エラー: {img_path} が見つかりません。先に make_badges.py を実行してください。")
            return
        icon = Image.open(img_path).convert("RGBA")
        loaded_icons.append(icon)

        col = idx % 3
        row = idx // 3
        cx = start_x + col * (card_w + gap_x)
        cy = start_y + row * (card_h + gap_y)

        # 白い角丸カード
        draw.rounded_rectangle([cx, cy, cx + card_w, cy + card_h], radius=28, fill=(255, 255, 255, 240), outline=(186, 230, 253), width=4)

        # バッジ拡大表示（200x200）
        big_icon = icon.resize((200, 200), Image.Resampling.LANCZOS)
        canvas.paste(big_icon, (cx + (card_w - 200) // 2, cy + 30), big_icon)

        # ランク名ラベル
        draw.text((cx + card_w // 2, cy + 265), TIER_LABELS[idx], fill=(30, 41, 59), font=font_label, anchor="mm")

    # 下部：Twitch/YouTube チャット欄表示プレビュー（ダークモード見本）
    preview_box = [85, 895, 1115, 1125]
    draw.rounded_rectangle(preview_box, radius=24, fill=(24, 24, 27, 255))
    draw.text((125, 930), "STREAM CHAT PREVIEW (Actual 36px & 18px Scale):", fill=(161, 161, 170), font=font_chat, anchor="lm")

    for idx, icon in enumerate(loaded_icons):
        px = 135 + (idx % 3) * 330
        py = 980 + (idx // 3) * 65

        # 36pxアイコンと18pxアイコンを並べてチャット発言風に表示
        i36 = icon.resize((36, 36), Image.Resampling.LANCZOS)
        i18 = icon.resize((18, 18), Image.Resampling.LANCZOS)
        canvas.paste(i36, (px, py), i36)
        canvas.paste(i18, (px + 46, py + 9), i18)
        draw.text((px + 76, py + 18), f"Tier {idx+1}: Nice!", fill=(244, 244, 245), font=font_chat, anchor="lm")

    canvas.convert("RGB").save(OUT_THUMB, "PNG")
    print(f"サムネイル生成完了: {OUT_THUMB}")

if __name__ == "__main__":
    build_thumbnail()
