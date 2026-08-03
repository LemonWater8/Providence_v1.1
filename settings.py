import os

# ============================================================
# 色設定
# ============================================================
BLACK = (0, 0, 0, 1)
WHITE = (1, 1, 1, 1)
RED = (0.8, 0, 0, 1)
BLUE = (0, 0.2, 0.8, 1)
GREEN = (0, 0.65, 0.15, 1)
PURPLE = (0.45, 0, 0.65, 1)

# ============================================================
# 表示時間・ゲーム設定
# ============================================================
NUMBER_LIST_SECONDS = 2.0
LOOK_MESSAGE_SECONDS = 1.0
SHINE_IMAGE_SECONDS = 0.1
HIT_IMAGE_SECONDS = 2.0
MAX_HITS = 10

# 候補数字が表示されない段階で許可する判定回数。
# 3回目も外れた場合はGameOverになる。
MAX_HIDDEN_ATTEMPTS = 3

# ============================================================
# ファイルパス共通設定
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(BASE_DIR, "img")


def image_path(filename):
    """imgフォルダ内の画像ファイルパスを作る。"""
    return os.path.join(IMAGE_DIR, filename)


# ============================================================
# 通常演出画像
# ============================================================

shine_path = image_path("shine.png")

# 通常Hit画像。
# キーはHit回数、値は画像ファイルパス。
HIT_IMAGE_PATHS = {
    1: image_path("hit1.png"),
    2: image_path("hit2.png"),
    3: image_path("hit3.png"),
    4: image_path("hit4.png"),
    5: image_path("hit5.png"),
    6: image_path("hit6.png"),
    7: image_path("hit7.png"),
    8: image_path("hit8.png"),
    9: image_path("hit9.png"),
    10: image_path("hit10.png"),
}

# 既存screens.pyとの互換用。
hit1_path = HIT_IMAGE_PATHS[1]
hit2_path = HIT_IMAGE_PATHS[2]
hit3_path = HIT_IMAGE_PATHS[3]
hit4_path = HIT_IMAGE_PATHS[4]
hit5_path = HIT_IMAGE_PATHS[5]
hit6_path = HIT_IMAGE_PATHS[6]
hit7_path = HIT_IMAGE_PATHS[7]
hit8_path = HIT_IMAGE_PATHS[8]
hit9_path = HIT_IMAGE_PATHS[9]
hit10_path = HIT_IMAGE_PATHS[10]

# ============================================================
# GameOver
# ============================================================

omen_path = image_path("omen.png")

# ============================================================
# OnceHit
# ============================================================

FIRST_TRY_HIT_IMAGE_PATHS = {
    5: image_path("hit_once1.png"),
    6: image_path("hit_once2.png"),
    7: image_path("hit_once3.png"),
    8: image_path("hit_once4.png"),
    9: image_path("hit_once5.png"),
    10: image_path("hit_once6.png"),
}


def get_first_try_hit_path(hit_count):
    path = FIRST_TRY_HIT_IMAGE_PATHS.get(hit_count)

    if path is None or not os.path.isfile(path):
        return None

    return path
