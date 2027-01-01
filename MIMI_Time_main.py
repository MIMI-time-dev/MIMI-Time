import os, sys
sys.path.append(os.path.dirname(__file__))

from flask import Flask, render_template_string, request, session,send_from_directory
from flask import Flask, render_template, render_template_string, request, session, send_from_directory
from datetime import datetime, timezone, timedelta
import secrets
import random
import requests
import traceback
import json

JST = timezone(timedelta(hours=9))

#secret_key-----------------------------------------------------
app = Flask(__name__)
# app.secret_key = secrets.token_hex(16)

MAINTENANCE_MODE = False

MAINTENANCE_HTML = """
<!DOCTYPE html>
<html lang="ja">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MIMI Time - メンテナンス中</title>
</head>
<body>
    <h1>MIMI Time</h1>
    <h3>HTTP 503</h3>
    <h2>メンテナンス中</h2>
    <p>現在、システムの保守および
       セキュリティ対応を実施しています。</p>
    <p>ご不便をおかけしますが、しばらくお待ちください。</p>
    <footer>
    © MIMI Time/yu-sabu
    </footer>

</body>
</html>
"""

@app.before_request
def maintenance_check():
    if MAINTENANCE_MODE:
        return MAINTENANCE_HTML, 503

# ここから既存のルート定義

# ローカル環境用.env読み込み処理----------------------------------
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")

if os.path.isfile(env_path):
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()

                if key and key not in os.environ:
                    os.environ[key] = value

# セッションキーを環境変数から取得
secret_key = os.environ.get("MIMI_TIME_SECRET_KEY")

if not secret_key:
    raise RuntimeError("MIMI_TIME_SECRET_KEY が設定されていません")

app.secret_key = secret_key
#---------------------------------------------------------------

@app.route("/icon.png")
def icon():
    return send_from_directory(os.path.dirname(__file__), "icon.png")

@app.route("/manifest.json")
def manifest():
    return send_from_directory(os.path.dirname(__file__), "manifest.json")

@app.route("/service-worker.js")
def service_worker():
    return send_from_directory(os.path.dirname(__file__), "service-worker.js")

#エラーログ出力用-------------------------------------------------
DEBUG_ERROR_LOG = False 
#確認時：True
#公開時：False
def error_log(message, error=None):
    if not DEBUG_ERROR_LOG:
        return
    
    print()
    print("=" * 60)
    print("[ERROR]")
    print(message)
    
    if error is not None:
        print("Error type:", type(error).__name__)
        print("Error message:" , str(error))
        print()
        traceback.print_exc()
        
    print("=" * 60)
    print()

# 日本時間を取得 ---------------------------------
def get_current_hour():
    JST = timezone(timedelta(hours=9))
    now = datetime.now(JST)
    return now.hour

# 時間帯判定--------------------------------------------------
def get_time_zone(hour):
    if 5 <= hour < 8:
        return "morning"
    elif 8 <= hour < 17:
        return "day"
    elif 17 <= hour < 19:
        return "evening"
    elif 19 <= hour < 23:
        return "night"
    else:
         return "late night"
# 表示テキスト------------------------------------------------
TIME_LABEL = {
    "morning": "前向きな朝に",
    "day": "穏やかな日常に",
    "evening": "夕暮れ、帰り道",
    "night": "夜の音をひとつ",
    "late night": "眠れない夜に",
}

FOOTER_TEXT = {
    "morning": "今日が少しやさしく始まるように",
    "day": "無理のない歩幅で",
    "evening": "今日の終わりに、少しだけ",
    "night": "そっと寄り添えるように",
    "late night": "眠れない夜のために",
}



# 色設定------------------------------------------------------
TEXT_COLOR_MAIN = {
    "morning": "#2f2f2f",
    "day": "#2f2f2f",
    "evening": "#2b2b2b",
    "night": "#ffffff",
    "late night": "#ffffff"
}

TEXT_COLOR_SUB = {
    "morning": "#555555",
    "day": "#555555",
    "evening": "#555555",
    "night": "#d0d3ff",
    "late night": "#c8ccff"
}

TEXT_COLOR_FAINT = {
    "morning": "#777777",
    "day": "#777777",
    "evening": "#777777",
    "night": "#cfd3ff",
    "late night": "#d6d9ff",
}

BG_COLOR = {
    "morning": "#E3ECFF",
    "day": "#D6EEF9",
    "evening": "#ffd6ad",
    "night": "#1E1E3F",
    "late night": "#0B0B1A"
}

# 動画ID------------------------------------------------------
ALL_VIDEOS = [
    #最新曲---------------------------------------------------
    "_ZqqeblANwE",#よるつむぎ
    "cWzvufnE7v4",
    "W0ciY8weggg",
    "R0b-kJSwUxY",
    "N5a_tdhA-u8",
    "x2IgoK5wiG8",
    "SOBz91Kqz0g",
    "bndwBQROem0",
    "cqssJAipBvw",
    "vw5ek-lffYY",
    "hwpeUW1yEOI",
    "OQvIBUvto5U",
    "8FxQ606Fqcc",
    "1EevjGF2nuU",
    "x0APPrPgexY",
    "IxVFW1XIW7Q",
    "-2FCAZLhh-Y",
    "iUXrTnEeqRw",
    "uoYegcqyfxE",
    "8gcrKkXTx64",
    "Wiz0Ap2ge5U",
    "ZzBp3xUHvis",
    "VPK-lxmGyDk",
    "wW1UjAtAZ1A",
    "tHo25oDiNNY",
    "TC80uw4HgCw",
    "Td9YlfLfXzM",
    "5uHtY6DpRi4",
    "Mb_bFtcyg3E",
    "HhEJsD-ZOJU",
    "NNgCHHgJ2W8", #Session
    "N5YD6SEVwKs",
    "iiPet5Z6vmg",
    "5ImdVATcfKs",
    "LKyLOLosp54",
    "-yRWO4ODgQQ",
    "5hgSET4bpbk",
    "mCYjEWWsqZ8",
    "qDV_zAf9T6g",
    "m-bvW4pKT68",
    "sU9GBNnoEmA",
    "ConmlXSnM0E",
    "HkTihNKCWFA",
    "JE_GFOk90oU", #Session
    "dgkP8RQw-sQ",
    "7WXadfU7UOk",
    "9OiYX68L0BU",
    "Hvt59Q47M8k",
    "6f3GJ3uUc34",
    "qXvVt75kNmE",
    "bqyENYGSQzg",
    "q8Ap-1MUTew",
    "uUB2qgVBBjY",
    "ZiUwbmrMiAY",
    "p3Geomh2EuY",
    "lEoDjtCm488",
    "vAFoNaPZ5Pk",
    "rNZiCyCVIBQ",
    "xQYp4-Ett6A",
    "CHP7xCe8454",
    "Rpe5gphy3Dg",
    "tW6pTE_ENeo",
    "PAwZl3Up-hc",
    "FXNUn2KzcE8",
    "NihQBHOZLIw",
    "xgNeFTCzpgo",
    "YXCBQDK4DlE",
    "zQqIm-EVlkQ",
    "ArqagB9P1Qs",
    "SrdCXBZs4j8",
    "cGGlBYzZiJs",
    "ioW9iGDpQyw",
    "hupkoU8e1is",
    "f6TytcA47rI",
    "UZTcXWLf2Ek",
    "filTeBL7mA0",
    "o2CD3DjPHmU",
    "340OXvocRMM",
    "M50V-UBjqcI",
    "eurJC5ElRPE",
    "7xht3kQO_TM",
    "HyQK7IssB9M",
    "sVqtVjtRcN8",
    "_eBe5rD73Eg",
    "S2AhFrGXa8I",
    "vULemZ6DhM8",
    "1gSMjPLRJik",
    "XiKZE967BD4",
    "sFoWYa6QNKk",
    "yIo2ePCm4bY",
    "exo3XdtPrgs",
    "tI4nhL7qQdk",
    "vLigCJOcHOE",
    "PJrjwIlWVXA",
    "P_DgrvZmXM0",
    "06YWg6Y1kxo",
    "r5xaccIl1Ps",
    "Ou8sl4s3NJg",
    "Ziz_ckzVjyA",
    "Txh4DZmcbPk",
    "ZTFQs7MspEI",
    "UGzd2dnkhME",
    "89p7DWIqOu8",
    "pcRaY5kq4YY",
    "Q5XzviXSHQ4",
    "qtuX4cHk-vE",
    "rzamOqbbBfQ",
    "QJaY60vjSxw",
    "w4fxj1toPzc",
    "AfteRl4ePBc",
    "lnfYoNLrMJE",
    "qivTJhNbqUc",
    "SBlkzGiM5uE",
    "jMF8iIUvlEk",
    # 全曲リスト
    #1,アルバム収録曲
    "spoQeZea7s8",
    "56Na2tuPOXs",
    "VRhZgfFOvZQ",
    "w3S9o1kSpqE",
    "5Zz_00sjwW0",
    #2,アルバム収録曲（現時点での）
    "RO6Z16icc8c",
    #3,隠れ家
    "G2JZc3y__Mg",
    "HYCIcLqwxMs",
    "gJqB_1FabqM",
    "uJ7l43Sz7Q4",
    "i6T-vVjeYZI",
    

]

#ID確認用
# for i in ALL_VIDEOS:
#     print(f"https://www.youtube.com/watch?v={ i }")


# メイン用タイトル辞書------------------------------------------
VIDEO_TITLES = {
    #最新曲---------------------------------------------------
#よるつむぎ（プロジェクト）
    "_ZqqeblANwE":"よるつむぎ - 想い咲き（OFFICIAL VIDEO)",
#----------------------------------------------------------------------
    "cWzvufnE7v4":"【原神 / 氷の女皇 アナスターシャ】『 もうちょっと 』/ MIMI feat. saewool",
    "W0ciY8weggg":"『 アフター・フレーバー 』/ MIMI feat. GUMI",
    "R0b-kJSwUxY":"【鳴潮/モーニエ】『風の名前』/ MIMI feat.ヰ世界情緒",
    "N5a_tdhA-u8":"『私、日常』/ MIMI feat. 町田ちま",
    "x2IgoK5wiG8":"MIMI - 透明夜 (feat. 可不)",
    "SOBz91Kqz0g":"『QED』 /MIMI feat.saewool ＆ 重音テトSV",
    "bndwBQROem0":"『ひとひらの恋』/ MIMI feat.七夜月奏",
    "cqssJAipBvw":"『QUIET』/ MIMI feat. 重音テト＆可不＆雨衣",
    "vw5ek-lffYY":"『 アサガオ 』/ MIMI feat. saewool",
    "hwpeUW1yEOI":"『ミュージック』/ MIMI feat. 可不",
    "OQvIBUvto5U":"『ソラの議事録』 / feat. 初音ミク",
    "8FxQ606Fqcc":"『 FLOAT 』 / MIMI feat. saewool (Music Video)",
    "1EevjGF2nuU":"『ぴょん』/ feat. 初音ミク＆重音テトSV",
    "x0APPrPgexY":"『月夜』/ MIMI feat. 宵 (Music Video)",
    "IxVFW1XIW7Q":"『花びら哀歌』/ feat. 重音テトSV",
    "-2FCAZLhh-Y":"『 柔く、ほどいて 』 / feat.初音ミク＆重音テトSV",
    "iUXrTnEeqRw":"『それでも優しかった君へ』/ MIMI feat.沖石",
    "uoYegcqyfxE":"『トリックハート』 / feat.重音テトSV",
    "8gcrKkXTx64":"『声の欠片』/ MIMI feat. 月",
    "Wiz0Ap2ge5U":"『星涙哀歌』/ MIMI feat. 初音ミク",
    "ZzBp3xUHvis":"『凪と藍空』 / MIMI feat. マス",
    "VPK-lxmGyDk":"『 愛されたいって願ってる 』/ MIMI feat. 可不",
    "wW1UjAtAZ1A":"『痛いの痛いの飛んでいけっ』 / MIMI feat. saewool (Music Video)",
    "tHo25oDiNNY":"『海辺の電話ボックス』/ feat. 音街ウナSV",
    "TC80uw4HgCw":"『マジック・メイド』 / feat.重音テトSV",
    "Td9YlfLfXzM":"『 愛してランデブー 』/ feat. 初音ミク",
    "5uHtY6DpRi4":"『余熱 』/ feat. 初音ミク",
    "Mb_bFtcyg3E":"『もしも』 / MIMI feat. マス",
    "HhEJsD-ZOJU":"『ラベンダー』 / MIMI feat. saewool (Music Video)",
    "NNgCHHgJ2W8":"MIMI 2AM. Study Session", #Session
    "N5YD6SEVwKs":"『シャボン』/ feat.初音ミク",
    "iiPet5Z6vmg":"『恋しくなったら手を叩こう』/ MIMI feat.花鏡紅璃",
    "5ImdVATcfKs":"『恋しくなったら手を叩こう』 / feat.重音テトSV",
    "LKyLOLosp54":"『お砂糖哀歌』 / feat. 初音ミク",
    "-yRWO4ODgQQ":"『夜と幸せ』/MIMI feat. 詩の出素。 (Music Video)",
    "5hgSET4bpbk":"『アンコールダンス』/ feat. 重音テトSV",
    "mCYjEWWsqZ8":"『天使の涙』 / feat.初音ミク",
    "qDV_zAf9T6g":"『ソルティメロウ』 / feat. 可不",
    "m-bvW4pKT68":"MIMI - サイエンス (feat.重音テトSV)",
    "sU9GBNnoEmA":"『星恋歌 』/ MIMI feat.しょうゆ",
    "ConmlXSnM0E":"『星恋歌 』/ feat. 初音ミク",
    "HkTihNKCWFA":"『劣等哀歌』 / feat. 初音ミク＆重音テトSV",
    "JE_GFOk90oU":"MIMI 1AM. Study Session", #Session
    "dgkP8RQw-sQ":"『茜の鼓動 』/ feat. 初音ミク",
    "7WXadfU7UOk":"『夜風に吹かれて口笛を』/ MIMI feat. 花鏡紅璃",
    "9OiYX68L0BU":"『To U』 / feat. 初音ミク",
    "Hvt59Q47M8k":"『消えない温度』 / feat. 可不",
    "6f3GJ3uUc34":"『音の灯火』 / feat.詩の出素。",
    "qXvVt75kNmE":"微熱のリリック / feat. 重音テトSV",
    "bqyENYGSQzg":"『すろーりーないと』 / feat. 初音ミク",
    "q8Ap-1MUTew":"『わたしまだBABY』 / feat. 狐子",
    "uUB2qgVBBjY":"UNFADING / feat. 初音ミク",
    "ZiUwbmrMiAY":"『解答』 / MIMI feat.わん子",
    "p3Geomh2EuY":"『 ツキミチシルベ 』 / feat. 初音ミク ＆ 可不",
    "lEoDjtCm488":"『触れていたいだけ』/ MIMI feat. 月 (Music Video)",
    "vAFoNaPZ5Pk":"『ありあ』 / feat. 可不",
    "rNZiCyCVIBQ":"『頂戴な』/ MIMI feat. 沖石",
    "xQYp4-Ett6A":"『愛し愛』 / feat. 初音ミク ・ 可不",
    "CHP7xCe8454":"『 それで充分だよ。』/ feat. 可不",
    "Rpe5gphy3Dg":"『Lilly 』/ MIMI",
    "tW6pTE_ENeo":"『始点前夕暮れ』 / feat. 初音ミク",
    "PAwZl3Up-hc":"『 はぐ 』 / 初音ミク・可不",
    "FXNUn2KzcE8":"『心を刺す言葉だけ』/ feat. 初音ミク＆可不",
    "NihQBHOZLIw":"『 Maple 』/ feat. 羽累",
    "xgNeFTCzpgo":"『フィオーレ 』/ feat. 初音ミク＆可不",
    "YXCBQDK4DlE":"『Without Knowing』 / MIMI feat. アカラカイ",
    "zQqIm-EVlkQ":"『コウフク貯金』 / feat. 初音ミク",
    "ArqagB9P1Qs":"『息をするだけ』/ feat. 可不",
    "SrdCXBZs4j8":"『What Call This Day ? 』/ MIMI feat. にんじん (from ロクデナシ)",
    "cGGlBYzZiJs":"『サヨナラは言わないでさ 』/ feat. 可不",
    "ioW9iGDpQyw":"『妄想哀歌』/ feat. 初音ミク＆可不",
    "hupkoU8e1is":"『 わたしマニュアル (Original Arrange Ver.) 』/ MIMI feat. 可不",
    "f6TytcA47rI":"『くうになる』 / feat. 初音ミク ＆ 可不",
    "UZTcXWLf2Ek":"『GLACIES』/ MIMI feat. 初音ミク",
    "filTeBL7mA0":"『ロココ 』/ feat. 初音ミク",
    "o2CD3DjPHmU":"『オマジナイ』 ( long ver. ) / 可不",
    "340OXvocRMM":"『 今はいいんだよ。』/ feat. 可不",
    "M50V-UBjqcI":"『 夜のあいろに 』/ feat. 初音ミク",
    "eurJC5ElRPE":"『 ポシェット 』/ feat. 可不",
    "7xht3kQO_TM":"『 ハナタバ 』/ MIMI feat. 可不",
    "HyQK7IssB9M":"『 愛するように 』/ feat. 可不",
    "sVqtVjtRcN8":"『ぽけっと・愛の歌』/ feat. 裏命",
    "_eBe5rD73Eg":"『 あのね 』/ feat. 可不",
    "S2AhFrGXa8I":"『みにまむ』/ MIMI feat. わん子",
    "vULemZ6DhM8":"『風鈴歌』 / feat. 初音ミク",
    "1gSMjPLRJik":"『ヒミツ 』/ feat. 可不",
    "XiKZE967BD4":"『えすけーぷ』/ feat. 星界",
    "sFoWYa6QNKk":"『ぎゅって』/ feat. 初音ミク",
    "yIo2ePCm4bY":"『 だきしめるまで。』/ feat. 可不",
    "exo3XdtPrgs":"『もーいいかい』/ feat. 初音ミク",
    "tI4nhL7qQdk":"『LyriC』 / MIMI",
    "vLigCJOcHOE":"『いっせーのーで』/ feat. 可不",
    "PJrjwIlWVXA":"『よるつむぎ』/ feat. 初音ミク",
    "P_DgrvZmXM0":"『もでらーと 』/ MIMI feat. わん子",
    "06YWg6Y1kxo":"MIMI『 Pale 』feat. 初音ミク",
    "r5xaccIl1Ps":"SorrowChat / feat. 初音ミク",
    "Ou8sl4s3NJg":"ゆめまぼろし / feat. 初音ミク",
    "Ziz_ckzVjyA":"MIMI『ルルージュ』feat.初音ミク",
    "Txh4DZmcbPk":"そして夜と灯る / feat.初音ミク",
    "ZTFQs7MspEI":"Cold Waltz - in G Minor MIMI",
    "UGzd2dnkhME":"夜明け前に飛び乗って / feat. 初音ミク",
    "89p7DWIqOu8":"カラバコにアイ / feat.初音ミク",
    "pcRaY5kq4YY":"静寂に咲く / feat.初音ミク",
    "Q5XzviXSHQ4":"何もない様な / feat.初音ミク",
    "qtuX4cHk-vE":"マシュマリー / feat.初音ミク",
    "rzamOqbbBfQ":"モーメント / feat.初音ミク",
    "QJaY60vjSxw":"【初音ミク】 水音とカーテン 【オリジナル曲】",
    "w4fxj1toPzc":"【オリジナル曲】「NOREEN」",
    "AfteRl4ePBc":"【初音ミク】 ミライリフレクト　【オリジナル曲】",
    "lnfYoNLrMJE":"【初音ミク】parabola【オリジナル曲】",
    "qivTJhNbqUc":"【初音ミク】　透明夏　【オリジナル曲】",
    "SBlkzGiM5uE":"【初音ミク】「ラピスラズリ」【オリジナル曲】",
    "jMF8iIUvlEk":"マリアナの泡沫",
#     # 全曲リスト
#     #1,アルバム収録曲
    "spoQeZea7s8":"淡さと微睡む",
    "56Na2tuPOXs":"れじぇろ",
    "VRhZgfFOvZQ":"アンダー",
    "w3S9o1kSpqE":"水流音楽",
    "5Zz_00sjwW0":"いいじゃない",
    #2,アルバム収録曲（現時点での）
    "RO6Z16icc8c":"大丈夫だよ。 (feat. 可不)",
    #3,隠れ家
    "G2JZc3y__Mg":"眠れない君のとなりで",
    "HYCIcLqwxMs":"『19歳の未来駅』/MIMI feat.初音ミク",
    "gJqB_1FabqM":"『パメラの舞踏』/ MIMI",
    "uJ7l43Sz7Q4":"Nexus ! / MIMI",
    "i6T-vVjeYZI":"Athena's Paragraph / MIMI",
    }

yorutsumugi_pr_VIDEO_IDS = {
    "_ZqqeblANwE",
    }

ALBUM_VIDEO_IDS = {
    "spoQeZea7s8",
    "56Na2tuPOXs",
    "VRhZgfFOvZQ",
    "w3S9o1kSpqE",
    "5Zz_00sjwW0",
    "RO6Z16icc8c",
    }

HIDEAWAY_VIDEO_IDS = {
    "G2JZc3y__Mg",
    "HYCIcLqwxMs",
    "gJqB_1FabqM",
    "uJ7l43Sz7Q4",
    "i6T-vVjeYZI",
    }

SONG_LIST = [
        {
            "id": video_id,
            "title": VIDEO_TITLES.get(video_id, ""),
            "categories": [
                *(
                    ["album"]
                    if video_id in ALBUM_VIDEO_IDS else []
                ),
                *(
                    ["hideaway"]
                    if video_id in HIDEAWAY_VIDEO_IDS else []
                ),
                *(
                    ["yorutsumugi_pr"]
                    if video_id in yorutsumugi_pr_VIDEO_IDS else []
                ),
            ],
        }
        for video_id in VIDEO_TITLES
    ]

# dev用ALL_VIDEOS------------------------------------------
# DEV_ALL_VIDEOS = [
#     #1,アルバム収録曲
#     "spoQeZea7s8",
#     "56Na2tuPOXs",
#     "VRhZgfFOvZQ",
#     "w3S9o1kSpqE",
#     "5Zz_00sjwW0",
#     #2,アルバム収録曲（現時点での）
#     "RO6Z16icc8c",
#     #最新曲---------------------------------------------------
#     "OQvIBUvto5U",
#     "x0APPrPgexY",
#     "IxVFW1XIW7Q",
# 
# ]

# dev用タイトル辞書------------------------------------------
# DEV_VIDEO_TITLES = {
#     #1,アルバム収録曲
#     "spoQeZea7s8":"淡さと微睡む",
#     "56Na2tuPOXs":"れじぇろ",
#     "VRhZgfFOvZQ":"アンダー",
#     "w3S9o1kSpqE":"水流音楽",
#     "5Zz_00sjwW0":"いいじゃない",
#     #2,アルバム収録曲（現時点での）
#     "RO6Z16icc8c":"大丈夫だよ。 (feat. 可不)",
#     #最新曲---------------------------------------------------
#     "OQvIBUvto5U":"『ソラの議事録』 / feat. 初音ミク",
#     "x0APPrPgexY":"『月夜』/ MIMI feat. 宵 (Music Video)",
#     "IxVFW1XIW7Q":"『花びら哀歌』/ feat. 重音テトSV",
#     }

#移動中表示-------------------------------------------

LOADING_HTML = """
<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f9f3ee">
  <meta name="description" content="MIMI Timeは、MIMIさんの楽曲にふと出会うための場所です。今日という時間が、あなたにとって大切な一曲と出会えますように。">
  <title>Happy New Year 2027! | MIMI Time</title>

  <link
    rel="stylesheet"
    href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@500;700&display=swap"
  >

  <style>
    @font-face {
      font-family: "Chikugo2027";
      src:
        url("./GenEiChikugoMincho-R.ttf") format("truetype"),
        local("源暎ちくご明朝 v3"),
        local("GenEi Chikugo Mincho v3"),
        local("GenEiChikugoMincho-R"),
        local("源暎ちくご明朝");
      font-weight: 400;
      font-display: swap;
    }

    * {
      box-sizing: border-box;
    }

    body {
      min-height: 100vh;
      min-height: 100svh;
      margin: 0;
      padding: 36px 12px;
      display: grid;
      place-items: center;
      background: #f9f3ee;
      color: #51423e;
      font:
        500 16px/1.9 "Zen Maru Gothic",
        "Hiragino Maru Gothic ProN",
        sans-serif;
      text-align: center;
    }

    main {
      width: 100%;
      max-width: 600px;
    }

    .year {
      display: inline-block;
      position: relative;
      color: #ab423b;
      font:
        normal clamp(76px, 23vw, 146px)/1 "Chikugo2027",
        "Zen Maru Gothic",
        serif;
      letter-spacing: 0.025em;
    }

    .year span {
      display: inline-block;
      animation: lift 0.55s ease-out backwards;
    }

    .year span:nth-child(2) {
      animation-delay: 0.1s;
    }

    .year span:nth-child(3) {
      animation-delay: 0.2s;
    }

    .year span:nth-child(4) {
      animation-delay: 0.3s;
    }

    h1 {
      margin: 4px 0 0;
      color: #93433b;
      font:
        normal clamp(20px, 5vw, 30px)/1.4 "Chikugo2027",
        "Zen Maru Gothic",
        serif;
      letter-spacing: 0.085em;
      animation: lift 0.55s 0.4s backwards;
    }

    section {
      animation: lift 0.55s 0.65s backwards;
    }

    p {
      margin: 0;
      font-size: clamp(14px, 4vw, 18px);
      letter-spacing: 0.045em;
    }

    p[lang] {
      margin: 14px 0 32px;
      color: #796158;
      font:
        500 clamp(15px, 3.8vw, 18px)/1.5 "Zen Maru Gothic",
        sans-serif;
      letter-spacing: 0;
    }

    a {
      display: inline-flex;
      align-items: center;
      gap: 20px;
      padding: 11px 27px;
      border-radius: 32px;
      background: #a63f38;
      color: white;
      font-size: 15px;
      text-decoration: none;
      animation: lift 0.5s 0.95s backwards;
    }

    a:hover {
      background: #89332e;
    }

    a:focus-visible {
      outline: 2px solid #79492d;
      outline-offset: 4px;
      animation: none;
    }

    a::after {
      content: "";
      width: 7px;
      height: 7px;
      border: solid currentColor;
      border-width: 1px 1px 0 0;
      transform: rotate(45deg);
    }

    @keyframes lift {
      from {
        opacity: 0;
        transform: translateY(8px);
      }
    }

    @media (prefers-reduced-motion: reduce) {
      .year span,
      h1,
      section,
      a {
        animation: none;
      }
    }

    .brand {
      margin: 0 0 18px;
      font:
        700 clamp(20px, 5vw, 26px)/1.4 "Zen Maru Gothic",
        sans-serif;
      letter-spacing: 0.04em;
    }

    .line {
      width: 140px;
      height: 1px;
      margin: 28px auto;
      background: #c49b56;
    }

    .loading-overlay {
    position: fixed;
    inset: 0;
    display: none;
    align-items: center;
    justify-content: center;
    background: rgba(2, 6, 23, 0.82);
    z-index: 1000;
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
}

.loading-text {
    font-size: clamp(1.05rem, 2vw, 1.2rem);
    margin: 0;
    color: #f8fafc;
}

.dots {
    display: inline-block;
    animation: blink 1.1s infinite;
}

@keyframes blink {
    0%, 100% { opacity: 0.35; }
    50% { opacity: 1; }
}

  </style>
</head>

<body>
  <main>
    <p class="brand">MIMI Time</p>

    <div class="year" aria-hidden="true">
      <span>2</span><span>0</span><span>2</span><span>7</span>
    </div>

    <h1 lang="en" aria-label="Happy New Year 2027!">Happy New Year!</h1>

    <section>
      <div class="line" aria-hidden="true"></div>
      <p>
        今年も、あなたにとって<br>
        大切な一曲と出会えますように。
      </p>
      <p lang="en">
        May you discover a song<br>
        that feels special to you this year.
      </p>
    </section>

    <a href="/main">MIMI Timeに進む</a>
  </main>

    <a href="/main" id="proceedBtn">MIMI Timeに進む</a>
  </main>

  <div class="loading-overlay" id="loadingOverlay" aria-live="polite">
    <p class="loading-text">
      MIMI Timeに移動中<span class="dots">...</span>
    </p>
  </div>

  <script>
    const proceedBtn = document.getElementById('proceedBtn');
    const loadingOverlay = document.getElementById('loadingOverlay');

    proceedBtn.addEventListener('click', (event) => {
      event.preventDefault();
      loadingOverlay.style.display = 'flex';

      setTimeout(() => {
        window.location.href = '/main';
      }, 900);
    });

    window.addEventListener('pageshow', () => {
      loadingOverlay.style.display = 'none';
    });
  </script>
  
</body>
</html>

"""
# HTML--------------------------------------------------------
HTML = """
<!DOCTYPE html>
<html lang="ja">
<head>

<link rel="icon" href="/icon.png?v=2">
<link rel="apple-touch-icon" href="/icon.png?v=2">
<link rel="manifest" href="/manifest.json">
<meta name="theme-color" content="#0B0B1A">

<meta charset="UTF-8">
<title>MIMI Time</title>
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<link href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@400;500&display=swap" rel="stylesheet">


<style>


/* 10周年リンク */
.anniversary-btn{
    display:inline-block;

    margin:10px 0 18px;
    padding:8px 18px;

    border-radius:999px;

    text-decoration:none;
    font-size:0.95rem;

    transition:.2s;
}
body.day .anniversary-btn,
body.morning .anniversary-btn,
body.evening .anniversary-btn{
    background:rgba(0,0,0,0.06);
    color:#666;
}
body.night .anniversary-btn,
body.late-night .anniversary-btn{
    background:rgba(255,255,255,0.08);
    color:#d7d0ff;
}
/* --------設定ボタン-------- */
#settingsBtn {
    position: absolute;
    top: 22px;
    right: 24px;

    padding: 5px 14px;
    border-radius: 999px;

    background: rgba(0,0,0,0.35);
    border: 1px solid rgba(255,255,255,0.25);

    color: white;
    font-size: 12px;
    letter-spacing: 1px;

    backdrop-filter: blur(6px);
    cursor: pointer;
    z-index: 1000;
    transition: all 0.2s ease;
}

#settingsBtn:hover {
    background: rgba(0,0,0,0.5);
}

/* -------- 設定パネル------- */
#settingsPanel {
    position: fixed;
    top: 22px;
    right: 24px;
    background: none;
    color: white;
    padding: 15px;
    border-radius: 12px;
    display: none;
    width: 230px;
    font-size: 14px;
    z-index: 1000;
}

body {
    margin: 0;
    background-color: {{ bg }};
    font-family: 'Zen Maru Gothic', sans-serif;
    transition: background-color 1.5s;
    text-align: center;
}

/* 公式サイトと利用系の位置*/
.credit-links {
    display: flex;
    gap: 10px;
    justify-content: center;
    align-items: center;
    margin-top: 16px;
    margin-bottom: 42px;
    flex-wrap: wrap;
}

/*-------------------- 利用上の注意リンク ---------------------------- */
/* 利用上の注意 */
.about-link a {
    display: inline-block;
    padding: 10px 18px;
    font-size: 0.95em;
    font-weight: 500;
    border-radius: 999px;

    background: rgba(0, 0, 0, 0.05);
    color: inherit;
    text-decoration: none;

    transition: background 0.2s ease, transform 0.15s ease;
}

/* 夜 */
body.night .about-link a,
body.late .about-link a {
    background: rgba(255, 255, 255, 0.08);
}

.about-link a:hover,
.about-link a:active {
    transform: translateY(-1px);
    background: rgba(0, 0, 0, 0.12);
}

/*------------------------------------------------------- */
.anniversary-btn{
    display:inline-block;

    margin:6px 0 12px 0;
    padding:4px 12px;

    font-size:0.85rem;

    color:{{ text_faint }};
    text-decoration:none;

    opacity:0.9;
    transition:opacity .2s;
}

.anniversary-btn:hover{
    opacity:1;
}



/*--------------------------------------------------------*/
.container {
    max-width: 560px;
    margin: 0 auto;

    /* safe-area */
    padding: 96px 16px calc(96px + env(safe-area-inset-bottom));

    box-sizing: border-box;
}

.subtitle {
    margin-top: 4px;
    margin-bottom: 12px;
    font-size: 0.85em;
    opacity: 0.65;
    color: {{ text_faint }};
}

h1 {
    margin: 0 0 8px;
    color: {{ text_main }};
}

/* 追加 */
.subtitle {
    margin-top: 2px;
    margin-bottom: 6px;
    font-size: 0.85em;
    opacity: 0.65;
    color: {{ text_faint }};
}

p {
    margin: 6px 0;
    color: {{ text_sub }};
}

.time {
    color: {{ text_faint }};
}

.video-wrap {
    margin-top: 24px;
}

.video-wrap iframe {
    width: 100%;
    aspect-ratio: 16 / 9;
    border-radius: 12px;
    border: none;
}

.footer-text {
    margin-top: 12px;
    color: {{ text_faint }};
}

.credit {
    margin-top: 8px;
    font-size: 0.8em;
    opacity: 0.45;
}

.credit a {
    color: {{ text_faint }};
    text-decoration: none;
}

@media (max-width: 600px) {
    .container {
        padding-top: 64px;
    }
    h1 {
        font-size: 1.9em;
    }
}

/* クレジット文字色・昼 */
body.morning .credit,
body.day .credit,
body.evening .credit {
    color: #333333;
}

/*------------------------------朝　全体文字色------------------------------------------*/
body.morning {
    color: #1F2538;
}

/* クレジット文字色・夜 */
body.night .credit,
body.late .credit {
    color: rgba(255, 255, 255, 0.75);
}

.credit a {
    color: inherit;
}

/* 公式サイトリンク */
.official-link {
    margin-top: 18px;
}

.official-link a {
    display: inline-block;
    padding: 10px 18px;
    font-size: 0.95em;
    font-weight: 500;
    border-radius: 999px;
    text-decoration: none;
    transition: all 0.2s ease;
}

/* 昼、夕 */
body.morning .official-link a,
body.day .official-link a,
body.evening .official-link a {
    color: #333;
    background: rgba(0, 0, 0, 0.05);
}

/* 夜、深夜 */
body.night .official-link a,
body.late .official-link a {
    color: rgba(255, 255, 255, 0.9);
    background: rgba(255, 255, 255, 0.08);
}

/* PC用 */
.official-link a:hover {
    transform: translateY(-1px);
    opacity: 0.9;
}

/* --------- 高さ ------- */
.official-link a,
.about-link a {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    height: 44px;
    padding: 0 18px;
    line-height: 1;
    box-sizing: border-box;
}

/* ----------- 再リロード用 --------------------------------------------------- */
.main-btn {
    appearance: none;
    -webkit-appearance: none;

    border-radius: 999px;
    border: 1px solid rgba(255,255,255,0.15);
    background: rgba(255,255,255,0.05);

    color: rgba(255,255,255,0.85);
    padding: 5px 16px;
    font-size: 13px;

    cursor: pointer;
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);

    transition: all 0.3s ease;
    
    margin-top: 6px;
    margin-bottom: 4px;
}

.main-btn:hover {
    background: rgba(255,255,255,0.12);
}

.main-btn:hover {
    background: rgba(255,255,255,0.25);
    transform: translateY(-2px);
}
/*-----------------------リロード----------------------------------------------*/


/*  朝、昼、夕 */
body.morning .main-btn,
body.day .main-btn,
body.evening .main-btn {
    background: rgba(0, 0, 0, 0.08);
    border: 1px solid rgba(0, 0, 0, 0.15);
    color: #2E2E3A;
}

/*  夜、深夜 */
body.night .main-btn,
body.late-night .main-btn {
    background: rgba(255,255,255,0.18);
    border: 1px solid rgba(255,255,255,0.4);
    color: #ffffff;
}

/* 背景を暗く */
#overlay {
    position: fixed;
    inset: 0;
    background: rgba(0,0,0,0.4);
    backdrop-filter: blur(4px);
    display: none;
    justify-content: center;
    align-items: center;
    z-index: 2000;
}

/* このサイトについて */
#aboutBtn {
    position: absolute;
    top: 22px;
    right: 95px;

    padding: 5px 14px;
    border-radius: 999px;

    background: rgba(0,0,0,0.35);
    border: 1px solid rgba(255,255,255,0.25);

    color: white;
    text-decoration: none;

    font-size: 12px;
    letter-spacing: 1px;

    backdrop-filter: blur(6px);
    z-index: 1000;
    transition: all 0.2s ease;
}

#aboutBtn:hover {
    background: rgba(0,0,0,0.5);
}


/* 設定 */
#settingsModal {
    text-align: left;
    background: rgba(30, 30, 60, 0.85);
    color: white;
    padding: 24px 28px;
    border-radius: 18px;
    width: 260px;
    max-width: 80%;
    
    max-height: 80vh;
    overflow-y: auto;
    
    box-shadow: 0 15px 40px rgba(0,0,0,0.25);
}


.license-text a {
  color: #e6c77a;
  text-decoration: underline;
  font-weight: 500;
}

.license-text a:hover {
  opacity: 0.8;
}

#settingsModal {
  text-align: left;
}

#settingsModal h2 {
  text-align: center;
}

#settingsModal label {
  display: block;
  text-align: center;
}

.song-list-section {
  margin-top: 12px;
}

.song-list {
  margin-top: 8px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  max-height: 300px;
  overflow-y: auto;
  padding: 2px 3px 2px 1px;
  scrollbar-gutter: stable;
  scrollbar-width: thin;
}

.song-list-item {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 6px;
  padding: 8px;
  border: 1px solid rgba(255,255,255,0.13);
  border-radius: 10px;
  background: rgba(255,255,255,0.055);
}

.song-list-title-row {
  display: flex;
  align-items: flex-start;
  flex: 1;
  min-width: 0;
}

.song-list-title {
  flex: none;
  width: 100%;
  font-size: 12.5px;
  line-height: 1.45;
  color: rgba(255,255,255,0.96);
  overflow-wrap: anywhere;
  font-weight: 500;
}

.song-list-badges {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
  margin-top: 4px;
}

.song-list-side {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  flex-shrink: 0;
  max-width: 88px;
}

.song-list-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 2px 7px;
  border-radius: 999px;
  background: rgba(255,255,255,0.22);
  border: 1px solid rgba(255,255,255,0.3);
  color: #ffffff;
  font-size: 9.5px;
  font-weight: 700;
  letter-spacing: 0.04em;
  white-space: nowrap;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.12);
}

.song-list-link {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 0;
  padding: 3px 7px;
  border-radius: 999px;
  background: rgba(255,255,255,0.2);
  border: 1px solid rgba(255,255,255,0.24);
  color: #ffffff;
  text-decoration: none;
  font-size: 11px;
  font-weight: 500;
  white-space: nowrap;
}

.song-list-link:hover {
  background: rgba(255,255,255,0.24);
}

#settingsModal details {
  text-align: left;
}

#settingsModal summary {
  text-align: left;
}

#closeSettings {
  display: block;
  margin: 20px auto 0;
}

/* ホバー */
#settingsBtn:hover {
    background: rgba(255,255,255,0.18);
    border-color: white;
}

/* 押した時 */
#settingsBtn:active {
    transform: scale(0.95);
}

/* 閉じるボタン */
#closeSettings {
    background: none;
    border: 1px solid rgba(255,255,255,0.4);
    color: white;
    padding: 6px 16px;
    border-radius: 20px;
    cursor: pointer;
}
/*更新*/
.update-list {
  text-align: left;
  max-height: 220px;
  overflow-y: auto;
  padding-right: 8px;
  line-height: 1.6;
}

.update-section {
  margin-bottom: 10px;
}
  
/*ライセンス*/
.license-section {
  margin-top: 10px;
}
/*ライセンステキスト*/
.license-text {
  text-align: left;
  font-size: 13px;
  line-height: 1.6;
  opacity: 0.85;
}
/*タブ揃え*/
details {
  margin: 0;
  padding: 0;
}

summary::before {
  content: "▶";
}
details[open] summary::before {
  content: "▼";
}


summary {
  margin: 0;
  padding-left: 0;
  list-style: none;
}


.secret-modal {
  position: fixed;
  inset: 0;

  background: rgba(0,0,0,0.4);
  backdrop-filter: blur(4px);

  z-index: 3000;
}


.secret-box {
  position: fixed;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);

  background: rgba(20,20,45,1);
  padding: 24px;
  border-radius: 16px;
  color: rgba(255,255,255,0.92);
  text-align: center;
  width: 260px;

  max-height: 80vh;
}

.secret-box p:first-child {
    color: #ffffff !important;
    font-weight: 500;
}

.secret-hint {
  font-size: 12px;
  margin-top: 6px;
  color: rgba(255, 255, 255, 0.65);
}

.secret-box button {
    background: transparent;
    color: #fff;
    height: 30px;
    font-size: 15px;
    border-radius: 16px;
    border: 1px solid rgba(255,255,255,0.4);
    cursor: pointer;
}

.secret-box button:hover {
    background: #e6e6e6;
}



/* Enterボタン右寄せ */
.secret-box button:first-of-type {
    margin-left: 6px;
}

/* 閉じるボタン下中央 */
#passwordModal .secret-box button:last-of-type {
    display: block;
    margin: 16px auto 0 auto;
}

.secret-box input[type="password"] {
    font-size: 16px;
    width: 170px;
    height: 32px;
    padding: 4px 8px;
    border-radius: 6px;
    border: none;
    box-sizing: border-box;
}

.secret-box .button-row {
    display: flex;
    justify-content: center;
    gap: 12px;
    margin-top: 16px;
}

.button-row {
    display: flex;
    justify-content: center;
    gap: 16px;
    margin-top: 20px;
}


.secret-message {
    font-size: 14px;
    margin: 12px 0 20px 0;
    color: rgba(255,255,255,0.88); 
    line-height: 1.8;
}


.song-title{
display:block;
max-width:90%;
margin:12px auto;
font-size:16px;
line-height:1.6;
text-align:center;
word-break:keep-all;
overflow-wrap:break-word;
opacity:0.85;
color: #95999d;
text-decoration:none;
}

.song-title:hover{
opacity:0.8;
}

.ext{
margin-left:6px;
font-size:0.8em;
opacity:0.6;
}

.share-btn{
display:block;
margin-top:14px;
font-size:14px;
opacity:1;
text-decoration:none;
color:#808080;
font-weight:500;
}

/*アルバム等ID*/

.song-list-badge.album{
    background: rgba(255,255,255,0.22);
}

.song-list-badge.yorutsumugi_pr{
    background: rgba(255,255,255,0.22);
}

.song-list-badge.hideaway{
    background: #7b5cff;
    border: 1px solid #9c89ff;
    color: #fff;
}


</style>
</head>



<body class="{{ zone }}">

<a id="aboutBtn"
   href="/about2"
   target="_blank">
   MIMI Timeについて
</a>
<button id="settingsBtn">設定</button>

<div id="overlay">
    <div id="settingsModal">
        <h2>設定</h2>

        <label>
            <input type="checkbox" id="noRepeatToggle">
            さらにランダムにする
        </label>
        
<hr>

<details class="song-list-section">
  <summary>収録曲一覧</summary>
  <div class="song-list">
{% for song in song_list %}
<div class="song-list-item">
  <span class="song-list-title-row">
    <span class="song-list-title">{{ song.title }}</span>
  </span>

  <span class="song-list-side">
    <a class="song-list-link"
       href="https://www.youtube.com/watch?v={{ song.id }}"
       target="_blank"
       rel="noopener noreferrer">
       YouTube
    </a>
    <span class="song-list-badges">
    {% if 'album' in song.categories %}
    <span class="song-list-badge album">アルバム曲</span>
    {% endif %}

    {% if 'yorutsumugi_pr' in song.categories %}
    <span class="song-list-badge yorutsumugi_pr">よるつむぎ</span>
    {% endif %}

    {% if 'hideaway' in song.categories %}
    <span class="song-list-badge hideaway">隠れ家</span>
    {% endif %}
    </span>
  </span>
</div>
{% endfor %}
  </div>
</details>

<hr>

<details class="update-section">
  <summary>更新履歴</summary>

  <div class="update-list">
    {% for item in update_history.recent %}
    {{ item.date }} {{ item.text }}<br>
    {% endfor %}
    {% for item in update_history.older %}
    {{ item.date }} {{ item.text }}<br>
    {% endfor %}
  </div>

</details>

<details class="status-section">
  <summary>更新について</summary>
  <div class="update-list">
    楽曲追加のみ更新予定<br>
    ※手動で楽曲の追加をしているため、反映が遅れる事があります。
  </div>
</details>

<details class="license-section">
  <summary>ライセンス概要</summary>

  <div class="license-text">
    © <a href="https://twitter.com/yu_sabu_P" target="_blank" rel="noopener noreferrer">2026 yu-sabu</a><br>
    ※本文は簡易版のライセンス表記です。詳しくは「ご利用について」をご覧ください。<br>
    また、本サイトの方針は「MIMI Timeについて」をご覧ください。<br><br>
    本サイトのコードは、個人利用および非商用利用に限り使用を許可します。<br>
    商用利用は禁止します。<br>
    楽曲・動画・ジャケット等の著作権はそれぞれの権利者様に帰属します。<br><br>
    
    記載している動画はYouTube公式の埋め込み機能を使用しています。<br>
    X（旧Twitter）はX Corp.の商標です。<br>
    ソースコードはGitHubで公開しています。<br>
    Source code is available on GitHub.<br>
<a href="https://github.com/MIMI-time-dev/MIMI-Time" target="_blank" rel="noopener noreferrer">GitHubへ移動</a><br>

  </div>
  
</details>

<hr>

<button onclick="location.href='/Rules'" style="
    margin-top:10px;
    width:100%;
    min-height:48px;
    padding:12px;
    border-radius:10px;
    color: rgba(248,250,252,0.95);
    background: rgba(255,255,255,0.06);
    border:none;
    cursor:pointer;
    font-size:16px;
">
ご利用について
</button>
        <br><br>
        <button id="closeSettings">閉じる</button>
    </div>
</div>

<div class="container">

<h1 id="mainTitle">{{ label }}</h1>

<p class="subtitle">MIMIさんの曲に、ふと出会うための場所</p>

<p><a href="/Anniversary" class="anniversary-btn">
    ☘　10周年記念メッセージ
</a>
</p>
<p>現在の時間帯：{{ zone }}</p>

<p class="time">
    現在時刻：<span id="clock">{{ time }}</span>
</p>


{% if video_id %}
<div class="video-wrap">
    <iframe src="https://www.youtube.com/embed/{{ video_id }}" allowfullscreen></iframe>
</div>
{% endif %}

<a class="song-title"
href="https://www.youtube.com/watch?v={{ video_id }}"
target="_blank"
onclick="return confirmYouTube()">

{{ title }}

</a>

<button class="main-btn" onclick="reloadWithOption()">
    もう一曲と出会う
</button>

{% if footer %}
<div class="footer-text">{{ footer }}</div>
{% endif %}

<a class="share-btn"
href="https://twitter.com/intent/tweet?text=今、この曲に出会いました。%0A%0A{{ title }}%0Ahttps://youtu.be/{{ video_id }}%0A%0AMIMI Time%0Ahttps://mimitimefan03.pythonanywhere.com%0A%0A%23MI民%E3%80%80%23MIMI_Time03"
target="_blank">
 ▶ この曲をXで共有する
</a>

<p style="opacity:0.55; font-size:13px; margin-top:10px;">
現在 {{ song_count }} 曲収録されています
</p>

</div>


<div class="credit">
    <div class="credit-note">
        このサイトはMIMIさんの非公式ファンサイトです。<br>
        動画は、YouTube公式の埋め込み機能を使用しています。<br>
    </div>
<div class="credit-links">
    <div class="official-link">
        <a href="https://www.youtube.com/@MIMI...official" target="_blank">
            ▶ MIMIさんの公式サイトはこちら
        </a>
    </div>
    
    <div class="about-link">
        <a href="/about">
            ご利用時の注意と説明
        </a>
    </div>
</div>

<div class="footer-license">
  <span>  
    楽曲およびジャケット画像の著作権は<br>それぞれの権利者に帰属します。<br><br>
   </span>
    © MIMI Time/yu-sabu<br><br>
</div>
</div>

</div>

<script>
function updateClock() {
    const now = new Date();
    const h = String(now.getHours()).padStart(2, '0');
    const m = String(now.getMinutes()).padStart(2, '0');
    document.getElementById("clock").textContent = h + ":" + m;
}
updateClock();
setInterval(updateClock, 60000);

function reloadWithOption() {
    const checked = document.getElementById("noRepeatToggle").checked;

    if (checked) {
        window.location.href = "/main?no_repeat=true";
    } else {
        window.location.href = "/main";
    }
}

// URLから復元
if (window.location.search.includes("no_repeat=true")) {
    document.getElementById("noRepeatToggle").checked = true;
}

const noRepeatToggle = document.getElementById("noRepeatToggle");

// 保存されていた場合復元
if (localStorage.getItem("noRepeat") === "true") {
    noRepeatToggle.checked = true;
}

// チェック変更時保存
noRepeatToggle.addEventListener("change", () => {
    localStorage.setItem("noRepeat", noRepeatToggle.checked);
});

const settingsBtn = document.getElementById("settingsBtn");
const overlay = document.getElementById("overlay");
const closeSettings = document.getElementById("closeSettings");

settingsBtn.addEventListener("click", () => {
    overlay.style.display = "flex";
    document.body.style.overflow = "hidden";
});

closeSettings.addEventListener("click", () => {
    overlay.style.display = "none";
    document.body.style.overflow = "";
});

overlay.addEventListener("click", (e) => {
    if (e.target === overlay) {
        overlay.style.display = "none";
        document.body.style.overflow = "";
    }
});


// パスワード表示

let tapCount = 0;
let tapTimer = null;

document.getElementById("mainTitle").addEventListener("click", function() {

    tapCount++;

    if (tapCount >= 5) {
        document.getElementById("passwordModal").style.display = "flex";
        tapCount = 0;
    }

    clearTimeout(tapTimer);
    tapTimer = setTimeout(() => {
        tapCount = 0;
    }, 2000);
});


// パスワード解除

function unlockSecret() {
    const input = document.getElementById("secretInput").value.trim().toLowerCase();

    const validPasswords = [
        "mimi",
        "mashumary",
        "masyumary",
        "tadakoehitotu",
        "hanataba",
        "rapisurazuri",
        "yorutumugi"
        
    ];

    if (validPasswords.includes(input)) {
        document.getElementById("passwordModal").style.display = "none";
        document.getElementById("secretModal").style.display = "flex";
        document.body.style.overflow = "hidden";
        document.getElementById("secretInput").value = "";
    } else {
        alert("パスワードが違うようです");
    }
}

function closePassword() {
    document.getElementById("passwordModal").style.display = "none";
    document.body.style.overflow = "auto";
}

function goHome() {
    document.getElementById("secretModal").style.display = "none";
    document.body.style.overflow = "";
}

window.addEventListener("DOMContentLoaded", function() {
    document.getElementById("secretInput").addEventListener("keydown", function(e) {
        if (e.key === "Enter") {
            unlockSecret();
        }
    });
});

// リセット（隠しページ内）

function resetSecret() {
    document.getElementById("secretOption").checked = false;

    document.getElementById("secretModal").style.display = "none";
    document.getElementById("passwordModal").style.display = "flex";
}


</script>


<!-- パスワード画面 -->
<div id="passwordModal" class="secret-modal" style="display:none;">
  <div class="secret-box">
    <p>パスワードを入力してください</p>
    <p class="secret-hint">ヒント：MIMIさんの代表曲は？</p>
    <input type="password" id="secretInput">
    <button onclick="unlockSecret()">Enter</button>
    <button onclick="closePassword()">閉じる</button>
    
  </div>
</div>

<!-- 隠しページ -->
<div id="secretModal" class="secret-modal" style="display:none;">
  <div class="secret-box">
    <p>この場所を見つけたあなたへ。</p>
    <p class="secret-message">
        ここは見つけたあなただけが変えられる場所です
    </p>
<label>
    <input type="checkbox" id="secretOption">
    未設定項目です
</label>

<div class="button-row">
    <button onclick="resetSecret()">設定をリセット</button>
    <button onclick="goHome()">ホームに戻る</button>
</div>    

</div>

<script>
if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/service-worker.js");
}
</script>

</body>
</div>
</body>
</html>
"""
#---------------------------------------------------------------------------------------------------
Anniversary_HTML = """
<!DOCTYPE html>
<html>
<body>
<head>

<link rel="icon" href="/icon.png?v=2">
<link rel="apple-touch-icon" href="/icon.png?v=2">
<link rel="manifest" href="/manifest.json">
<meta name="theme-color" content="#0B0B1A">

<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<link href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@400;500;700&display=swap" rel="stylesheet">

<style>

body{
    margin:0;
    background:#f8fbff;
    font-family:"Zen Maru Gothic", sans-serif;
}

.container{
    max-width:700px;
    margin:auto;
    padding:40px 12px 80px;
    text-align:center;
}

h1{
    font-size:2.4rem;
    line-height:1.2;
}

.year{
    font-size:1.2rem;
    color:#666;
    margin-bottom:30px;
}

hr{
    border:none;
    border-top:1px solid #ddd;
    margin:32px 0;
}

h2{
    font-size:2.3rem;
    margin-bottom:28px;
}

.section p{
    font-size:1.6rem;
    line-height:2.2;
}

.thanks{
    font-size:1.5rem;
    line-height:2.2;
}

.signature{
    font-size:1.2rem;
    color:#666;
    line-height:1.8;
}

.back-btn{
    display:inline-block;
    margin-top:25px;
    padding:12px 24px;
    border-radius:999px;
    background:#dceef8;
    color:#2f2f2f;
    text-decoration:none;
}

@media(max-width:600px){

    h1{
        font-size:2.4rem;
    }

    h2{
        font-size:1.8rem;
    }

    .section p{
        font-size:1.15rem;
    }

    .thanks{
        font-size:1.1rem;
    }

    .signature{
        font-size:0.95rem;
    }
}

</style>
</head>


<div class="container">

<div class="container">

<h1>☘️MIMI 10th Anniversary</h1>

<p class="year">2016 - 2026</p>

<hr>

<div class="section">
<h2>制作者からのメッセージ</h2>


<p>
MIMIさん、10周年本当におめでとうございます！
そして、いつも素敵な楽曲をありがとうございます。
</p>
<p>
私はMIMIさんの楽曲に惹かれ、カバー曲を制作したり、ファンサイトを作ったりしてきました。
MIMIさんの楽曲には夜や季節をテーマにしたものや、感傷的で心に寄り添ってくれるものが多くあり、私は何度も救われ、支えられてきました。
</p>
<p>
その想いから制作したのが「MIMI Time」です。
MI民の皆さんや、このサイトを見つけてくださった方々にも、MIMIさんの楽曲の魅力を感じてもらえたらと思っています。
</p>
<p>
10年間、本当にたくさんの素敵な楽曲をありがとうございました。

そして、これから先もMIMIさんの音楽が多くの人に届くことを願っています。
</p>
<p>
MIMIさん、これからも応援しています！
</p>
</div>

<hr>

<div class="section">
<h2>Special Thanks</h2>

<div class="thanks">
機能テスト協力<br>
友人
</div>
</div>

<hr>

<div class="signature">
<p class="signature">
MIMI Time 開発者<br>
yu-sabu
</p>
</div>

<a href="/main" class="back-btn">
← MIMI Timeへ戻る
</a>

</div>

<script>
if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/service-worker.js");
}
</script>

</body>
</html>
"""
#---------------------------------------------------------------------------------------------------
ABOUT_HTML = """
<!DOCTYPE html>
<html lang="ja">
<head>

<link rel="icon" href="/icon.png?v=2">
<link rel="apple-touch-icon" href="/icon.png?v=2">
<link rel="manifest" href="/manifest.json">
<meta name="theme-color" content="#0B0B1A">

<meta charset="UTF-8">
<title>ご利用時の注意と説明</title>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link href="https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic:wght@400;500&display=swap" rel="stylesheet">
<style>
body {
    margin: 0;
    font-family: 'Zen Maru Gothic', sans-serif;
    background: #1e1e3f;
    color: #e6e8ff;
}
.container {
    max-width: 640px;
    margin: 0 auto;
    padding: 64px 20px;
}
h1 {
    text-align: center;
    margin-bottom: 32px;
}
p {
    line-height: 1.8;
    margin-bottom: 16px;
}
a {
    color: #cfd3ff;
    text-decoration: none;
}
.back {
    text-align: center;
    margin-top: 32px;
}

.back {
  text-align: center;
  margin-top: 32px;
}

/* ライセンス表記 */
.footer-license {
  padding-bottom: 30px;
  font-size: 12px;
  opacity: 0.6;
  line-height: 1.6;
}

body {
    padding-bottom: 80px;
}
</style>
</head>

<body>
<div class="container">
<h1>ご利用時の注意と説明</h1>

<p>
このサイトは、ボカロP「MIMI」(@mimi_3mi)さんの楽曲をきっかけに、  
時間帯の雰囲気に合わせた背景とともに、ランダムで選曲される音楽と出会う体験を目的として制作した、  
非公式のファンサイトです。
</p>

<p>
掲載している動画は、YouTube公式の埋め込み機能を利用しています。  
</p>
<p>
生成AIの利用に関する詳細は「MIMI Timeについて」をご覧ください。<br>
あわせて設定内の「ご利用について」をご覧いただきますようお願い申し上げます。
</p>
<p>本サイトは非営利目的で運営しています。</p>
<p>万が一問題等がございましたら、可能な限り対応いたします。</p>

<p>
何かございましたら、X(旧Twitter)のDMから教えていただけると嬉しいです。
</p>

<p>
                                     作成者　ゆーさぶ
</p>
<div class="back">
    <a href="/main">← トップページに戻る</a>
</div>

<script>
if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/service-worker.js");
}
</script>

</body>
</html>
"""
#規約------------------------------------------------------------------------------------------------------------------------
RULES_HTML = """
<!DOCTYPE html>
<html lang="ja">
<head>

<link rel="icon" href="/icon.png?v=2">
<link rel="apple-touch-icon" href="/icon.png?v=2">
<link rel="manifest" href="/manifest.json">
<meta name="theme-color" content="#0B0B1A">

<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>MIMI Time - ご利用について</title>

<style>
@import url('https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic&display=swap');

body {
    max-width: 800px;
    margin: auto;
    padding: 40px 20px;
    font-family: 'Zen Maru Gothic', sans-serif;
    line-height: 1.9;
    color: #333;
    background: #fff;
}

h1 {
    text-align: center;
    margin-bottom: 10px;
}

.subtitle {
    text-align: center;
    color: #666;
    margin-bottom: 40px;
}

h2 {
    margin-top: 50px;
    padding-bottom: 8px;
    border-bottom: 1px solid #ddd;
}

p {
    margin: 16px 0;
}

ul {
    padding-left: 1.5em;
}

li {
    margin-bottom: 6px;
}

a {
    color: #555;
}

footer {
    margin-top: 60px;
    text-align: center;
    color: #777;
    font-size: 0.9em;
}

.back {
    margin-top: 40px;
    text-align: center;
}
</style>
</head>

<body>

<h1>MIMI Time</h1>

<p class="subtitle">ご利用について</p>

<p>
最終更新：2026年8月16日
</p>


<h2>はじめに</h2>

<p>
MIMI Timeをご利用いただくにあたっての内容をまとめています。<br>
このサイトを安心して楽しんでいただくために、著作権や禁止事項、外部サービスの利用などについてご案内しています。
</p>


<h2>適用</h2>

<p>
本ページは、MIMI Time（以下「本サイト」）の利用条件について定めるものです。<br>
本サイトをご利用いただく際は、以下の内容をご確認ください。
</p>


<h2>著作権</h2>

<p>
掲載している動画はYouTube公式の埋め込み機能を利用しています。<br>
楽曲、映像、ジャケット画像等の著作権は各権利者様に帰属します。
</p>

<p>
本サイトに掲載している文章、デザイン、プログラム等
（権利者に帰属するコンテンツを除く）の著作権は、MIMI Time運営者に帰属します。
</p>

<p>
GitHub上で公開しているソースコードについては、
各リポジトリに記載されたライセンスに従ってご利用ください。
</p>


<h2>禁止事項</h2>

<p>
本サイトをご利用いただく際、以下の行為はご遠慮ください。
</p>

<ul>
<li>法令または公序良俗に反する行為</li>
<li>本サイトの運営を妨害する行為</li>
<li>本サイトまたは第三者へ損害を与える行為</li>
<li>掲載内容を権利者の許可なく転載・再配布する行為</li>
<li>AI学習を目的として本サイトの内容を利用する行為</li>
<li>その他、運営者が不適切と判断する行為</li>
<li>本サイトに対する過度なアクセスや、不正なプログラム等によってサーバーへ過度な負荷を与える行為</li>
</ul>


<h2>外部サービス</h2>

<p>
本サイトでは以下の外部サービスを利用しています。
</p>

<ul>
<li>YouTube</li>
<li>GitHub</li>
<li>X（旧Twitter）</li>
<li>PythonAnywhere</li>
</ul>

<p>
各サービスの利用については、それぞれの利用規約・ポリシーに従ってください。
</p>


<h2>生成AIについて</h2>

<p>
本サイトでは、サイト制作の補助として生成AIを利用する場合があります。<br>
掲載内容については運営者が確認し、最終判断を行っています。<br>
また、生成AIによる画像は使用していません。
</p>


<h2>MIMI Timeを参考にした制作について</h2>

<p>
MIMI Timeのデザインやアイデア等を参考に制作すること自体は禁止していません。<br>
ただし、そのままの複製や、MIMI Timeと誤認を招くような構成はお控えください。<br>
参考にされる際、ご連絡は必須ではありませんが、お知らせいただけますと励みになります。<br>
参考にした場合は、可能であれば参考元としてMIMI Timeへの言及や出典の記載をお願いいたします。
</p>


<h2>免責事項</h2>

<p>
本サイトは正確な情報の提供に努めていますが、
その正確性・完全性・最新性を保証するものではありません。<br>
本サイトの利用によって生じたいかなる損害についても、運営者は責任を負いかねます。
</p>

<p>
また、本サイトは予告なく内容の変更・修正・公開停止を行う場合があります。
</p>


<h2>内容の変更</h2>

<p>
本ページの内容は、必要に応じて変更される場合があります。<br>
変更後の内容は、本ページへ掲載した時点で反映されるものとします。
</p>


<h2>お問い合わせ</h2>

<p>
本サイトに関するお問い合わせは、以下よりお願いいたします。
</p>

<p>
X（旧Twitter）でのお問い合わせ<br>
<a href="https://x.com/yu_sabu_P" target="_blank" rel="noopener noreferrer">
制作者のX（旧Twitter）へ連絡する
</a>
</p>

<p>
メールでのお問い合わせ<br>
<a href="mailto:kb2218.net@gmail.com">
メールで問い合わせる
</a>
</p>


<div class="back">
<a href="/main">
← MIMI Timeへ戻る
</a>
</div>


<footer>
© MIMI Time/yu-sabu
</footer>

<script>
if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/service-worker.js");
}
</script>

</body>
</html>
"""
POLICY_HTML = """
<!DOCTYPE html>
<html lang="ja">
<head>

<link rel="icon" href="/icon.png?v=2">
<link rel="apple-touch-icon" href="/icon.png?v=2">
<link rel="manifest" href="/manifest.json">
<meta name="theme-color" content="#0B0B1A">

<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">

<title>MIMI Time - 活動方針・運営について</title>

<style>
@import url('https://fonts.googleapis.com/css2?family=Zen+Maru+Gothic&display=swap');

body {
    max-width: 800px;
    margin: auto;
    padding: 40px 20px;
    font-family: 'Zen Maru Gothic', sans-serif;
    line-height: 1.9;
    color: #333;
    background: #fff;
}

h1 {
    text-align: center;
    margin-bottom: 10px;
}

.subtitle {
    text-align: center;
    color: #666;
    margin-bottom: 40px;
}

h2 {
    margin-top: 50px;
    padding-bottom: 8px;
    border-bottom: 1px solid #ddd;
}

p {
    margin: 16px 0;
}

ul {
    padding-left: 1.5em;
}

li {
    margin-bottom: 6px;
}

a {
    color: #555;
}

footer {
    margin-top: 60px;
    text-align: center;
    color: #777;
    font-size: 0.9em;
}

.back {
    margin-top: 40px;
    text-align: center;
}
</style>
</head>

<body>

<h1>MIMI Time</h1>
<p class="subtitle">活動方針・運営について</p>

<h2>ご利用について</h2>
<p>
本サイトの利用条件やガイドラインについては下記の「ご利用についてを見る」からご覧いただけます。<br>
MIMI Timeを参考にされる場合のガイドラインについてもこちらに記載しております。
</p>
<p>
<a href="/Rules">
ご利用についてを見る
</a><br>
</p>

<h2>このサイトについて</h2>
<p>
このページでは、MIMI Timeの活動方針や運営に関する考え方について公開しています。<br>
本ページはMIMI Time運営者個人の考えをまとめたものであり、MIMIさん本人および関係者様の考えを示すものではありません。<br>
MIMI Timeについて詳しく知りたい方は、ぜひご覧ください。<br>
</p>

<h2>MIMI Timeについて</h2>
<p>
MIMI Timeは、ボカロP「MIMI」さんの楽曲との新しい出会いを届けることを目的とした非公式ファンサイトです。<br>
時間帯ごとに変化する背景とともに、ランダムに選曲される楽曲との出会いを楽しめるよう制作しています。<br>
</p>
<h2>活動方針</h2>
<p>
MIMI Timeは、MIMIさんの楽曲との新しい出会いを届けることを目的として運営しています。<br>
楽曲や活動への想いを大切にし、ファンの皆様が安心して利用できるサイトを目指します。<br>
また、単に楽曲を紹介するだけではなく、時間帯ごとに変化する背景や演出を通して、楽曲の持つ雰囲気や魅力を感じられる体験を提供したいと考えています。<br>
サイトは非営利で運営しており、営利目的での利用は行いません。<br>
権利者様からのご連絡やご指摘をいただいた場合は、内容を確認のうえ可能な限り対応いたします。<br><br>
MIMI Timeが、まだ知らない楽曲との出会いのきっかけとなれば幸いです。<br>
</p>

<h2>運営について</h2>
<p>
MIMI Timeは個人によって運営されています。<br>
更新頻度は学業や私生活の状況によって変動する場合がありますが、可能な範囲で継続して運営を行います。<br>
また、将来的に運営の継続が困難になった場合は引き継ぎを含めた方法を検討します。<br>
</p>

<h2>サイトの歩み</h2>
<p>
2026年3月1日<br>
MIMI Time公開<br><br>
2026年6月9日<br>
MIMIさん活動10周年記念アップデート公開<br>
</p>

<h2>協力・謝辞</h2>
<p>
MIMI Timeは、多くの方々のご協力やご意見をいただきながら制作・運営を行っています。<br>
アイデアの提供など、制作に協力してくださった皆様にこの場をお借りして感謝申し上げます。<br><br>
最後に、今日という時間が、あなたにとって大切な一曲と出会えますように。
</p>

<h2>お問い合わせ</h2>
<p>
ご意見、ご質問、問題のご報告などがございましたら、以下のメールアドレスまたはXのDMよりご連絡ください。
</p>
<p>
X(旧Twitter)でのお問い合わせ<br>
<a href="https://x.com/yu_sabu_P" target="_blank">
制作者のTwitter(現X)で連絡する
</a><br>
メールでのお問い合わせ<br>

<a href="mailto:kb2218.net@gmail.com"target="_blank">
メールで連絡する
</a><br>
</p>

<hr>

<p>
<a href="/main">
← MIMI Timeへ戻る
</a>
</p>

<footer>
© MIMI Time/yu-sabu
</footer>

<script>
if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/service-worker.js");
}
</script>

</body>
</html>
"""

@app.route("/")
def loading():
    return render_template_string(LOADING_HTML)

@app.route("/main")

#@app.route("/")
def index():

    hour = get_current_hour()
    zone = get_time_zone(hour)
    now = datetime.now(JST)

    no_repeat = request.args.get("no_repeat") == "true"
    video_id = get_random_video(no_repeat)
    title = VIDEO_TITLES.get(video_id, "")
#     title = get_title(video_id)
    
    return render_template_string(
        HTML,
        label=TIME_LABEL[zone],
        zone=zone,
        time=now.strftime("%H:%M"),
        bg=BG_COLOR[zone],
        footer=FOOTER_TEXT[zone],
        video_id=video_id,
        title=title,
        text_main=TEXT_COLOR_MAIN[zone],
        text_sub=TEXT_COLOR_SUB[zone],
        text_faint=TEXT_COLOR_FAINT[zone],
        song_count=len(ALL_VIDEOS),
        song_list=SONG_LIST,
        update_history=load_update_history(),
    )


def load_update_history():
    path = os.path.join(os.path.dirname(__file__), "update.json")
    if not os.path.exists(path):
        return {"recent": [], "older": []}

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        return {
            "recent": data.get("recent", []),
            "older": data.get("older", []),
        }

    except (json.JSONDecodeError, OSError) as e:
        print(f"update.jsonの読み込みに失敗しました: {e}")
        return {"recent": [], "older": []}


def get_title(video_id):
    url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json"
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(url, headers=headers)
        data = r.json()
        return data["title"]
    except:
        return ""

def get_random_video(no_repeat=False):

    history = session.get("history", [])

    if no_repeat:
        # 直近10曲を除外
        candidates = [v for v in ALL_VIDEOS if v not in history]

        # すべて使うとリセット
        if not candidates:
            history = []
            candidates = ALL_VIDEOS
    else:
        candidates = ALL_VIDEOS

    selected = random.choice(candidates)
    print("selected:", selected)

    # 履歴に追加
    history.append(selected)

    # 直近10曲のみ保持
    history = history[-10:]

    session["history"] = history

    return selected


#-------------------------------------------------------------
@app.route("/Anniversary")
def Anniversary():
    return render_template_string(Anniversary_HTML)
# about接続用--------------------------------------------------
@app.route("/about")
def about():
    return render_template_string(ABOUT_HTML)
# 調整用----------------------------------------------------------------------------

@app.route("/Rules")
def Rules():
    return render_template_string(RULES_HTML,)

@app.route("/about2")
def about2():
    return render_template_string(POLICY_HTML,)

@app.errorhandler(404)
def not_found(e):
    
    error_log(
        f"404 Not Found: {request.method} {request.path}",
        e
        )
    
    return render_template_string("""
    <html>
    <head>
    
    <link rel="icon" href="/icon.png">
    <link rel="apple-touch-icon" href="/icon.png">
    
    <meta charset="UTF-8">
    <style>
    body {
        background:#0B0B1A;
        color:white;
        text-align:center;
        font-family:sans-serif;
        padding-top:100px;
    }
    a {
        color:#aaa;
        text-decoration:none;
    }
    </style>
    </head>
    <body>
        <h1>404 not found</h1>
        <p>ページが見つかりませんでした</p>
        <p>現在このページは表示できません</p>
        <br>
        <a href="/main">もう一度試す</a>
    </body>
    </html>
    """), 404

@app.errorhandler(500)
def server_error(e):
    
    error_log(
        f"500 Internal Server Error: {request.method} {request.path}",
        e
    )
    
    return render_template_string("""
    <html>
    <head>
    
    <link rel="icon" href="/icon.png">
    <link rel="apple-touch-icon" href="/icon.png">
    
    <meta charset="UTF-8">
    <style>
    body {
        background:#0B0B1A;
        color:white;
        text-align:center;
        font-family:sans-serif;
        padding-top:100px;
    }
    a {
        color:#aaa;
        text-decoration:none;
    }
    </style>
    </head>
    <body>
        <h1>500 Internal Server Error</h1>
        <p>サーバーでエラーが発生しました</p>
        <p>現在このページは表示できません</p>
        <br>
        <a href="/main">もう一度試す</a>
    </body>
    </html>
    """), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

