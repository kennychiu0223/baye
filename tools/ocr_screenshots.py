# -*- coding: utf-8 -*-
"""
百龍霸業知識庫 - 截圖 OCR 批次處理腳本

掃描 screenshots/ 下所有武將資料夾內的 PNG/JPG，
對沒有對應 _ocr.txt 的圖片執行 OCR，輸出「檔名_ocr.txt」。
已處理過的圖會略過，可重複執行（增量處理）。

用法：
    python tools/ocr_screenshots.py                 # 處理全部
    python tools/ocr_screenshots.py 神張星彩        # 只處理指定武將資料夾
"""
import io
import glob
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SHOTS = os.path.join(ROOT, "screenshots")
IMG_EXT = (".png", ".jpg", ".jpeg", ".bmp", ".webp")


def ocr_image(engine, path):
    """執行 OCR，回傳 [文字, ...]，偵測不到文字回傳空串列。"""
    try:
        result, _ = engine(path)
    except Exception as exc:
        return None, f"OCR_ERROR: {exc}"
    if not result:
        return [], None
    texts = [f"[{score:.2f}] {text}" for _, text, score in result]
    return texts, None


def process_folder(engine, folder):
    """處理單一武將資料夾，回傳 (新處理數, 已存在數, 錯誤數)。"""
    new_ok = existing = errors = 0
    for img in sorted(glob.glob(os.path.join(folder, "*.*"))):
        ext = os.path.splitext(img)[1].lower()
        if ext not in IMG_EXT:
            continue
        out = os.path.splitext(img)[0] + "_ocr.txt"
        if os.path.exists(out):
            existing += 1
            continue
        texts, err = ocr_image(engine, img)
        if err:
            errors += 1
            print(f"  [ERR] {os.path.basename(img)}: {err}")
            continue
        with io.open(out, "w", encoding="utf-8") as fh:
            fh.write("\n".join(texts))
        new_ok += 1
        print(f"  [OK] {os.path.basename(img)} -> {os.path.basename(out)} ({len(texts)} lines)")
    return new_ok, existing, errors


def main():
    from rapidocr_onnxruntime import RapidOCR

    targets = sys.argv[1:] if len(sys.argv) > 1 else [d for d in os.listdir(SHOTS)
                                                      if os.path.isdir(os.path.join(SHOTS, d))]
    engine = RapidOCR()
    total_new = total_existing = total_err = 0
    for name in sorted(targets):
        folder = os.path.join(SHOTS, name)
        if not os.path.isdir(folder):
            print(f"SKIP (not a folder): {name}")
            continue
        print(f"== {name}/ ==")
        n, e, r = process_folder(engine, folder)
        total_new += n
        total_existing += e
        total_err += r
    print(f"\nDONE. new={total_new} existing={total_existing} errors={total_err}")


if __name__ == "__main__":
    main()
