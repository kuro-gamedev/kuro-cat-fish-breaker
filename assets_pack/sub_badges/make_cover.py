import os
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PACK_DIR = os.path.join(BASE_DIR, "fish_badges_pack")
OUT_COVER = os.path.join(BASE_DIR, "cover_fish_badges.png")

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
        "C:\\Windows\\Fonts\\ariblk.ttf" if bold else "C:\\Windows\\Fonts\\arialbd.ttf",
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
    top_color = (224, 242, 254)
    bottom_color = (254, 249, 195)
    for y in range(h):
        ratio = y / h
        r = int(top_color[0] * (1 - ratio) + bottom_color[0] * ratio)
        g = int(top_color[1] * (1 - ratio) + bottom_color[1] * ratio)
        b = int(top_color[2] * (1 - ratio) + bottom_color[2] * ratio)
        draw.line([(0, y), (w, y)], fill=(r, g, b, 255))
    return img

def build_cover():
    W, H = 1280, 720
    canvas = create_gradient_bg(W, H)
    draw = ImageDraw.Draw(canvas)

    font_title = get_font(56, bold=True)
    font_sub = get_font(24, bold=True)
    font_pill = get_font(20, bold=True)
    font_label = get_font(20, bold=True)
    font_chat = get_font(18, bold=True)

    # 左側エリア：タイトル＆スペック情報
    left_cx = 265
    draw.text((left_cx, 150), "OCEAN FISH", fill=(15, 23, 42), font=font_title, anchor="mm")
    draw.text((left_cx, 215), "SUB BADGES", fill=(14, 116, 144), font=font_title, anchor="mm")

    draw.rounded_rectangle([65, 265, 465, 310], radius=22, fill=(14, 116, 144, 255))
    draw.text((left_cx, 287), "Twitch & YouTube Loyalty", fill=(255, 255, 255), font=font_pill, anchor="mm")

    draw.text((left_cx, 355), "• 6 Evolution Tiers", fill=(51, 65, 85), font=font_sub, anchor="mm")
    draw.text((left_cx, 395), "• 72px / 36px / 18px PNG", fill=(51, 65, 85), font=font_sub, anchor="mm")
    draw.text((left_cx, 435), "• Transparent Background", fill=(51, 65, 85), font=font_sub, anchor="mm")

    # 左下：チャット表示ミニプレビュー
    draw.rounded_rectangle([55, 485, 475, 655], radius=20, fill=(24, 24, 27, 255))
    draw.text((75, 512), "CHAT PREVIEW (36px & 18px):", fill=(161, 161, 170), font=font_chat, anchor="lm")

    # 右側エリア：6種バッジカード（3列×2段）
    card_w, card_h = 225, 280
    start_x, start_y = 515, 65
    gap_x, gap_y = 22, 25

    loaded_icons = []
    for idx, name in enumerate(BADGE_NAMES):
        img_path = os.path.join(PACK_DIR, name, f"{name}_72x72.png")
        if not os.path.exists(img_path):
            print(f"エラー: {img_path} が見つかりません。")
            return
        icon = Image.open(img_path).convert("RGBA")
        loaded_icons.append(icon)

        col = idx % 3
        row = idx // 3
        cx = start_x + col * (card_w + gap_x)
        cy = start_y + row * (card_h + gap_y)

        draw.rounded_rectangle([cx, cy, cx + card_w, cy + card_h], radius=24, fill=(255, 255, 255, 245), outline=(125, 211, 252), width=3)

        big_icon = icon.resize((165, 165), Image.Resampling.LANCZOS)
        canvas.paste(big_icon, (cx + (card_w - 165) // 2, cy + 32), big_icon)

        draw.text((cx + card_w // 2, cy + 235), TIER_LABELS[idx], fill=(30, 41, 59), font=font_label, anchor="mm")

    # チャットアイコンの描画（1・3・6段階目を代表表示）
    sample_indices = [0, 2, 5]
    for row_i, b_idx in enumerate(sample_indices):
        icon = loaded_icons[b_idx]
        py = 535 + row_i * 38
        i36 = icon.resize((30, 30), Image.Resampling.LANCZOS)
        i18 = icon.resize((18, 18), Image.Resampling.LANCZOS)
        canvas.paste(i36, (80, py), i36)
        canvas.paste(i18, (120, py + 6), i18)
        draw.text((150, py + 15), f"{TIER_LABELS[b_idx]} Supporter!", fill=(244, 244, 245), font=font_chat, anchor="lm")

    canvas.convert("RGB").save(OUT_COVER, "PNG")
    print(f"横長カバー画像生成完了: {OUT_COVER}")

if __name__ == "__main__":
    build_cover()
