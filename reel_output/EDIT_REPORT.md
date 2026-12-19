# Edit report: "what's in my bag" (Jungkook bag edition)

**Output:** `FINAL_REEL.mp4` is 29.73 s long, 1080×1920 (9:16), 30 fps. Video is H.264 High, yuv420p; audio is AAC 44.1 kHz stereo at 192 kb/s. The file is 39 MB with faststart.
**Source:** `VN20261220_040346.mp4` is 177.9 s long, 720×1280 portrait (stored as 1280×720 with a −90° rotation flag). It was only read, never modified.

## 1. What the reference taught (creative direction)
- **Structure:** the finished result comes first, then item-by-item, then the result again, so the video can loop.
- **Framing:** one locked-off camera with only hands in shot. Dead time is removed with jump cuts.
- **Pacing:** one item every few seconds, and the hero item (the light stick) close to the end.
- **Title card:** bubbly two-colour type with a white outline, small sticker doodles, and a pill label that types on.
- **Item captions:** white, condensed, all caps, with a dark outline. Each one types on with a cursor.
- **What I didn't copy:** its text and its Tagalog asides.
- **Fixed one of its flaws:** the reference's music stopped 30 s before the end. Here the music runs the whole length.

## 2. What the raw footage actually is
The raw clip is an **unpacking**, not a packing. It opens on a fully decorated clear Jungkook bag, and the items come out one at a time. It ends with everything spread on the table.

I kept the real order of events rather than reversing the footage. Reversed hands and a light stick switching off would look fake. So the title says **"what's in my bag"** rather than "get ready with me".

## 3. Product coverage (18 of 18 unique items)
Every item in `PRODUCT_INVENTORY.csv` has its own captioned segment in the reel. Source timestamps are there too.

| Reel time | Caption | Source | Speed |
|---|---|---|---|
| 0.50–2.73 | CLEAR JUNGKOOK BAG (after the title) | 2.6–6.4 | 1.70× |
| 2.73–4.00 | FLORAL BAG STRAP | 6.6–9.4 | 2.21× |
| 4.00–5.50 | PHOTOCARD HOLDER KEYCHAIN | 10.8–14.4 | 2.40× |
| 5.50–6.73 | COMPACT UMBRELLA | 36.4–40.0 | 2.92× |
| 6.73–8.50 | JUNGKOOK HAND FAN (both sides shown) | 43.8–48.4 | 2.60× |
| 8.50–9.73 | DETTOL HAND SANITIZER | 50.9–52.2 | 1.05× |
| 9.73–11.00 | ORANGE MINI CASE ⚠ | 55.9–57.5 | 1.26× |
| 11.00–12.27 | PINK LIP BALM + HEART KEYCHAIN ⚠ | 60.4–62.6 | 1.74× |
| 12.27–13.50 | PINK MINI POUCH | 66.4–69.2 | 2.27× |
| 13.50–15.00 | RAINCARE RAIN PONCHO ⚠ | 73.6–77.6 | 2.67× |
| 15.00–17.73 | ARMY BOMB LIGHT STICK, then "LIGHT CHECK!" | 80.2–83.0 and 85.0–90.4 | 2.8× / 3.1× |
| 17.73–19.00 | LIQUID I.V. HYDRATION STICKS | 98.9–100.5 | 1.26× |
| 19.00–20.27 | WHITE SLIPPERS | 104.6–106.4 | 1.42× |
| 20.27–21.50 | JUNGKOOK NAME BANNER | 108.8–110.9 | 1.70× |
| 21.50–22.73 | PINK FACE MASKS ⚠ | 115.6–117.6 | 1.62× |
| 22.73–23.73 | PHONE | 120.8–121.9 | 1.10× |
| 23.73–25.27 | FILM-STRIP PHOTO INSERT | 132.4–136.4 | 2.61× |
| 25.27–27.50 | PHOTO-STRIP FREEBIES, then "A WHOLE BAG FULL" ⚠ | 153.0–156.0 and 158.4–160.4 | 3.0× / 1.6× |
| 0.00–0.50 and 27.50–29.73 | Final spread; "that's everything!" | 172.2–176.2 | 1.2–1.3× |

**Speed:** speeds stay between 1.05× and 3.1×. Short reveals run near normal speed; repetitive handling and demos run faster. I didn't need anything above 4× because the idle stretches were cut out instead.

### ⚠ Please check before posting
I didn't make up names or brands. Where nothing was legible, I used a generic description:
- **Orange mini case (55–57.6 s):** the script logo on it is unreadable and I can't tell what kind of product it is.
- **Pink lip balm (60–63 s):** only "…lip balm" is legible on the label. The brand isn't readable.
- **Raincare pack (73–78 s):** "raincare" is legible. That it's a rain poncho is my reading of the icons on the pack.
- **Pink fabric items (115–118 s):** they look like folded face masks with ear loops, but that's an inference.
- **Paper bag of packs (150–168 s):** a bag full of identical photo-strip packs reads as fan freebies, but that's an inference. The Blinkit × Feeding India print is only the paper bag's branding, so I left it out of the caption.
- **Light stick:** identified by its distinctive shape as BTS's ARMY Bomb. The version can't be identified.

To fix any caption, edit `TIMELINE` in `EDIT_VIDEO.py` and run it again.

## 4. Footage removed
- **Idle stretches:** 17–36 s (turning the bag around and fiddling with zips), 122–132 s and 141–150 s (repacking and reaching).
- **Gaps between items:** 41–43, 48.5–50.8, 52.5–55.5, 57.6–60, 63–66, 69.5–73, 78–80, 93–98 (putting the light stick away), 101–104, 106.5–108.5, 111–115, 118–120.5 and 161–171 s.
- **Repeated views:** the bag's front decorations are only shown in the opening shot.

## 5. Graphics, look and audio
- **Hook (0–1.7 s):**
  - A 0.5 s flash of the final spread, which matches the ending so the reel loops.
  - Then the decorated bag, with "what's in / my bag" in pink and yellow (Baloo 2 ExtraBold, white outline, a pop-in with a little overshoot).
  - Heart, star and sparkle stickers that twinkle.
  - A blue pill label, "JUNGKOOK BAG EDITION", that types on.
- **Item captions:**
  - Anton, white, 5 px black outline plus a soft shadow.
  - Each one types on in 0.2–0.38 s with a blinking cursor, then stays until the cut.
  - Most sit at the lower-middle of the frame (y ≈ 1300 of 1920), over the empty table. Items are mostly held up high here, so the usual upper-centre spot would have covered them.
  - The photocard caption sits upper-centre, where that item doesn't reach.
  - Every caption stays inside the Reels/Shorts safe area: about 220 px clear at the top, the bottom 20% clear, and the right-hand button column clear.
- **Colour:**
  - Gentle and the same throughout: contrast 1.06, saturation 1.12, a small lift in brightness and gamma, and light sharpening.
  - Nothing in the footage was altered.
  - Digital zoom (1.12–1.4×) only on small items (sanitizer, orange case, lip balm, pouch, masks, phone, photo insert) and on the final spread.
- **Audio:**
  - The raw sound was quiet room tone and handling noise (−41.7 dB mean), which sounds bad sped up, so I didn't use it.
  - Instead, the script generates an original 120 BPM pop bed itself, with soft typewriter ticks and title "pop" sounds. No downloaded or copyrighted audio is used.
  - All 23 cuts land on 8th-note boundaries (within one frame).
  - To use your own track, replace the music bed in `_work/music.wav` and re-mux.

## 6. QA results (final render)
| Check | Result |
|---|---|
| Duration | 29.73 s (target 28–32 s) ✅ |
| Frames | 892 at a constant 30 fps; decodes with no errors ✅ |
| Black frames or bars | none (`blackdetect`) ✅ |
| Audio | −16.7 LUFS integrated, peak −1.66 dBFS, no clipping ✅ |
| Every item captioned and visible while its caption is up | ✅ checked on frame sheets every 0.25 s |
| Text clipped or covering a product | none after the fixes below ✅ |

**Fixed during QA:**
- The opening flash showed hands; it now uses a hands-free moment.
- The final spread was too small; it's now zoomed 1.35×.
- The pill label touched "my bag"; there's more space now.
- The outro text covered the spread; the shot is reframed.
- The freebies caption appeared before the packs were visible; that segment now starts later.

**Known limits:**
- I couldn't listen to the render. Audio was checked by its levels only.
- Upscaling 720p to 1080p softens the image a little.
- The final spread is messy because that's how it was filmed. A tidy flat lay filmed for the ending would loop better.

## 7. Re-running
```
python3 EDIT_VIDEO.py /path/to/raw.mp4 /path/to/output_dir
```
- **Needs:** ffmpeg, Python 3, numpy, Pillow, and the fonts in `fonts/` (Anton and Baloo 2, both SIL Open Font License).
- **To adapt it to a new video:** edit `TIMELINE`, `TITLE` and `INVENTORY` at the top of the script.
