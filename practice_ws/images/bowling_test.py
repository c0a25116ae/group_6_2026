import cv2
import numpy as np


#hsvが0をまたいだ場合の処理
def inRangeWrap(hsv, lower, upper):
    if lower[0] <= upper[0]:
        return cv2.inRange(hsv, lower, upper)
    lower1 = np.array([0, lower[1], lower[2]])
    upper1 = np.array([upper[0], upper[1], upper[2]])
    lower2 = lower
    upper2 = np.array([179, upper[1], upper[2]])
    return cv2.bitwise_or(
        cv2.inRange(hsv, lower1, upper1),
        cv2.inRange(hsv, lower2, upper2),
    )

#x,y,赤/画面全体の面積（授業資料6回p36）
def calc_centroid(mask):
    M = cv2.moments(mask)
    if M["m00"] != 0:
        cx = int(M["m10"] / M["m00"])
        cy = int(M["m01"] / M["m00"])
        s = np.count_nonzero(mask) / (mask.shape[0] * mask.shape[1])
        return cx, cy, s
    return None

def strike_checker(img):
    draw_img = img.copy()
    hsv_img = cv2.cvtColor(draw_img, cv2.COLOR_BGR2HSV)

    # 赤（コーラ缶）のHSV範囲
    lower = np.array([170, 100, 50])
    upper = np.array([10, 255, 255])
    mask = inRangeWrap(hsv_img, lower, upper)

    #赤色マスクの重心座標と画面占有率を計算（未検出ならNoneを返して終了）
    res = calc_centroid(mask)
    if res is None:
        return None
    cx, cy, s = res

    #面積比率sによる上下限フィルタリング（ここだけmy_dictsに存在しない）
    # とりあえず広めに設定
    s_min = 0.001
    s_max = 0.50
    print(f"strike_checker: s={s}, cx={cx}, cy={cy}")

    if not (s_min <= s <= s_max):
        return None
    return cx, cy