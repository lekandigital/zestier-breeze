#!/usr/bin/env python3
"""Create side-by-side zoomed crop sheet for Home pill, Profile pill, Audience/Post, and e7 Pill."""

from PIL import Image

ref = Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference.png").convert("RGB")
cap = Image.open("/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/iter-03/wallpaper.png").convert("RGB")
e7 = Image.open("/Users/lekan/Dev/aero-twitter-glass-lab/public/reference-images/e7-glass-pill-search-bar.png").convert("RGB")
e7_cap = Image.open("/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/iter-03/wallpaper-pill.png").convert("RGB")

sheet = Image.new("RGB", (900, 740), (15, 23, 42))
# Home pill (30..355, 115..175)
sheet.paste(ref.crop((30, 115, 355, 175)), (10, 10))
sheet.paste(cap.crop((30, 115, 355, 175)), (360, 10))
# Profile pill (20..370, 878..998)
sheet.paste(ref.crop((20, 878, 370, 998)), (10, 85))
sheet.paste(cap.crop((20, 878, 370, 998)), (380, 85))
# Audience & Post (825..1085, 185..245)
sheet.paste(ref.crop((825, 185, 1085, 245)), (10, 220))
sheet.paste(cap.crop((825, 185, 1085, 245)), (300, 220))
# Right Feature Card (1115..1458, 170..320)
sheet.paste(ref.crop((1115, 170, 1458, 320)), (10, 295))
sheet.paste(cap.crop((1115, 170, 1458, 320)), (380, 295))
# e7 Pill zoom stacked vertically (1024x162 -> resized 860x136)
sheet.paste(e7.resize((860, 136)), (10, 455))
sheet.paste(e7_cap.resize((860, 136)), (10, 595))

sheet.save("/Users/lekan/.gemini/antigravity/brain/4ce8423a-f9ef-46d1-a0f1-c4811d92aae3/scratch/inspect_iter03.png")
print("Saved inspect_iter03.png")
