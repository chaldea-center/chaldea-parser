import re

from ..schemas.common import Region
from ..schemas.const_data import SvtAllowedExtraPassive, SvtLimitHide


MIN_APP = "2.5.22"


ADD_CES: dict[Region, dict[int, tuple[str | None,]]] = {
    # 2017.11
    Region.KR: {
        202022: ("ダンミル",),  # 5th 90082001
        202023: ("リヨ",),  # 6th 90082002
        202024: (None,),  # 7th 90082003
        202025: (None,),  # 8th 90082004
        # 23970: ("田",),  # Fate/Grand Order 藤丸立香はわからない 9310560, No.2402 for other regions
        202026: ("ダンミル",),  # 9th 90082005
    },
    # 2017.06
    Region.NA: {
        402020: (None,),  # 3th 90084002
        402021: (None,),  # 4th 90084003
        402022: (None,),  # 5th 90084004
        402023: (None,),  # 6th 90084001
        402024: (None,),  # 7th 90084005
        402025: (None,),  # 8th 90084006
        402026: (None,),  # 9th 90084007
    },
    # 2017.05
    Region.TW: {
        # 6th anniversary, same id with CN 102022, put if before CN
        302023: ("リヨ",),  # 6th 90086001
        302024: ("VOFAN",),  # 7th 90087002
        302025: ("矮柯Echo",),  # 8th 90087003
        302026: ("森倉円",),  # 9th 90087004
    },
    # 2016.08 (2016.09)
    Region.CN: {
        102019: ("STAR影法師",),  # 3rd 90086002
        102020: ("STAR影法師",),  # 4th 90086003
        102021: ("STAR影法師",),  # 5th 90086004
        102022: ("STAR影法師",),  # 6th 90086001
        102023: ("STAR影法師",),  # 7th 90086005
        102024: ("白浜鴎",),  # 2024 FES 90086006
        102025: ("STAR影法師",),  # 8th 90086007
        102026: ("春夏冬ゆう",),  # 9th 90086008
        102027: ("STAR影法師",),  # 10th 90086009
        102028: ("リヨ",),  # 10th 90086010
        102029: ("武内崇",),  # 10th 90086011: 英灵星行：阿尔托莉雅·潘德拉贡
    },
}


SVT_TRAIT_RELEASE_KEYS = [2780]

# Laplace - skip skills/tds
SVT_LIMIT_HIDES: dict[int, list[SvtLimitHide]] = {
    -1: [
        SvtLimitHide(
            limits=[-1],
            addPassives=[
                *[940274, 940321],  # Valentine 2023 NP300, Fate 20th
                *[940284, 940285, 940289, 940298, 940302, 940308],  # 巡霊の祝祭
                *[960502, 960503, 960504, 960505, 960506, 960507],  # 終局特異点
                *[940420, 940421, 940422, 940423, 940424, 940425],  # 終章
                *[970663],  # 夢火の導き Bond 15
            ],
        )
    ],
    800100: [
        SvtLimitHide(
            limits=[0, 1, 2, 3, 4, 11, 800130, 14, 800160, 15, 800170],
            tds=[800105, 800106, 800107, 800108, 800196, 800197],
            activeSkills={
                1: [459550, 744450, 2476450],
                2: [460250, 2550, 970660],
                3: [457000, 2162350, 133550],
            },
        ),
        SvtLimitHide(
            limits=[12, 800140, 13, 800150, 18, 800151],
            # 02 not in nice data, 03 not exist
            tds=[800100, 800101, 800104, 800102, 800107, 800108, 800196, 800197],
            activeSkills={
                1: [1000, 236000, 2476450],
                2: [2000, 2550, 970660],
                3: [133000, 133550],
            },
        ),
        SvtLimitHide(
            limits=[17, 800190, 19, 800200, 20, 800210],
            tds=[
                800100,
                800101,
                800104,
                800102,
                800105,
                800106,
                800108,
                800196,
                800197,
            ],
            activeSkills={
                1: [1000, 236000, 459550, 744450],
                2: [2000, 460250, 970660],
                3: [133000, 457000, 2162350],
            },
        ),
    ],
    304800: [
        SvtLimitHide(
            limits=[0, 1, 2, 11, 304830, 12, 304840],
            tds=[304802],
            activeSkills={3: [888575]},
        ),
        SvtLimitHide(
            limits=[3, 4, 13, 304850],
            tds=[304801],
            activeSkills={3: [888550]},
        ),
    ],
    205000: [
        SvtLimitHide(
            limits=[0, 1, 2],
            tds=[205002],
            activeSkills={3: [2281675]},
        ),
        SvtLimitHide(
            limits=[3, 4],
            tds=[205001],
            activeSkills={3: [2281650]},
        ),
    ],
    306200: [
        SvtLimitHide(
            limits=[0, 1, 2],
            tds=[306202, 306204],
        ),
        SvtLimitHide(
            limits=[3, 4],
            tds=[306201, 306202],  # Prefer the story-revealed version, 306204.
        ),
    ],
    106000: [
        SvtLimitHide(
            limits=[-1],
            tds=[106099],
        )
    ],
    4000100: [
        SvtLimitHide(
            limits=[0, 1, 2, 11, 4000130],
            activeSkills={1: [2512650], 2: [2513450], 3: [2514650]},
        ),
        SvtLimitHide(
            limits=[3, 4],
            activeSkills={1: [2516650], 2: [2517450], 3: [2518650]},
        ),
    ],
}

SVT_ALLOWED_EXTRA_PASSIVES = [
    SvtAllowedExtraPassive(
        eventId=80313, groupId=1, skillId=940194, fromPassive=True, svtIds=[0]
    ),
    SvtAllowedExtraPassive(
        eventId=80414, groupId=1, skillId=940274, fromPassive=True, svtIds=[0]
    ),
    SvtAllowedExtraPassive(
        eventId=80514, groupId=1, skillId=940382, fromPassive=False, svtIds=[0]
    ),
    SvtAllowedExtraPassive(
        eventId=80514, groupId=1, skillId=940383, fromPassive=False, svtIds=[0]
    ),
    SvtAllowedExtraPassive(
        eventId=80514, groupId=1, skillId=940384, fromPassive=False, svtIds=[0]
    ),
    SvtAllowedExtraPassive(
        eventId=80603, groupId=1, skillId=940429, fromPassive=False, svtIds=[0]
    ),
    SvtAllowedExtraPassive(
        eventId=80603, groupId=1, skillId=940430, fromPassive=False, svtIds=[0]
    ),
    SvtAllowedExtraPassive(
        eventId=80603, groupId=1, skillId=940431, fromPassive=False, svtIds=[0]
    ),
]


# Story upgrades with gameplay effects that are missing from relateQuestIds.
STORY_UPGRADE_QUESTS = {
    1: [1000624, 3000124, 3000607, 3001301, 1000631, 4000529],
    38: [3000915],  # Cú Chulainn
}

# Ordeal Call quests, radom enemy
# Need to update it if enemy trait changed, such as "Seven-Knight Servant"
MAIN_FREE_ENEMY_HASH = {
    93040105: "1_0649_51e792f",
    94089602: "1_0607_ca2dbef",
}


RANDOM_ENEMY_QUESTS = [
    # Ordeal Call
    93040105,  # オセアニア北部エリア
    94089602,  # アメリカ南部エリア
]


# u30fb: "・"
jp_chars = re.compile(r"[\u3040-\u309f\u30a0-\u30fa\u30fc-\u30ff]")


# <eventId, <buffGroupId, skillNum>>
EVENT_POINT_BUFF_GROUP_SKILL_NUM_MAP = {
    # summer 2023
    80442: {
        8044203: 2,
        8044202: 3,
        8044204: 4,
        8044205: 5,
        8044201: 6,
        8044206: 7,
    },
}


DESTINY_ORDER_CLASSES: dict[str, list[int]] = {
    "50021851": [1, 2, 3, 4, 5, 6, 7, 1004, 1005],
    "2023_8th_destiny": [1, 2, 3, 4, 5, 6, 7, 1004, 1005],
    "50024111": [1, 2, 3, 4, 5, 6, 7, 1004, 1005],
    "2024_9th_destiny": [1, 2, 3, 4, 5, 6, 7, 1004, 1005],
    "50029381": [1, 2, 3, 4, 5, 6, 7],
    "2025_10th_destiny_1": [1, 2, 3, 4, 5, 6, 7],
    "50029391": [9, 11, 10, 23, 25, 28, 33],
    "2025_10th_destiny_2": [9, 11, 10, 23, 25, 28, 33],
    "50042541": [1, 2, 3, 4, 5, 6, 7],
    "2026_08_11th_destiny_1": [1, 2, 3, 4, 5, 6, 7],
    "50042551": [9, 11, 10, 23, 25, 28, 33],
    "2026_08_11th_destiny_2": [9, 11, 10, 23, 25, 28, 33],
}

CN_REPLACE = {
    "西行者": "玄奘三藏",
    "匕见": "荆轲",
    "虎狼": "吕布",
    "歌果": "美杜莎",
    "雾都弃子": "开膛手杰克",
    "莲偶": "哪吒",
    "周照": "武则天",
    "瞑生院": "杀生院",
    "重瞳": "项羽",
    "忠贞": "秦良玉",
    "祖政": "始皇帝",
    "雏罂": "虞美人",
    "丹驹": "赤兔马",
    "琰女": "杨贵妃",
    "爱迪·萨奇": "爱德华·蒂奇",
    "萨奇": "蒂奇",
    "方巿": "徐福",
    "吾绰": "呼延灼",
    "晋帝": "司马懿",
    # item
    "祸骨": "凶骨",
}


# Grand Graph
_GRAND_DUEL_QUEST_REMAP: dict[int, int] = (
    {94145401 + i: 94145431 + i for i in range(7)}  # Grand Saber
    | {94146501 + i: 94146531 + i for i in range(7)}  # Grand Berserker
    | {94146801 + i: 94146831 + i for i in range(7)}  # Grand Lancer
    | {94148901 + i: 94148931 + i for i in range(7)}  # Grand Extra I 火
    | {94148911 + i: 94148941 + i for i in range(7)}  # Grand Extra I 地
    | {94149001 + i: 94149031 + i for i in range(7)}  # Grand Extra II 星
    | {94149011 + i: 94149041 + i for i in range(7)}  # Grand Extra II 水
    | {94149801 + i: 94149831 + i for i in range(7)}  # Grand Rider
    | {94150501 + i: 94150531 + i for i in range(7)}  # Grand Assassin
    | {94150801 + i: 94150841 + i for i in range(7)}  # Grand Archer
    | {94150811 + i: 94150841 + i for i in range(7)}  # Grand Archer
    | {94151201 + i: 94151241 + i for i in range(7)}  # Grand Caster
    | {94151211 + i: 94151241 + i for i in range(7)}  # Grand Caster
)


SAME_QUEST_REMAP: dict[int, int] = _GRAND_DUEL_QUEST_REMAP | {}

# Quests that require Simulate Simple AI for Laplace uploads.
LAPLACE_UPLOAD_ALLOW_AI_QUESTS: list[int] = [
    *range(94065101, 94065129 + 1),  # Tunguska
    *range(94090301, 94090330 + 1),  # Gudaguda2023
    *_GRAND_DUEL_QUEST_REMAP.keys(),
    *_GRAND_DUEL_QUEST_REMAP.values(),
    *range(94148302, 94148306 + 1),  # Noah's ark raid
    *range(4000801, 4000848 + 1),  # Final Chapter Fantasy Tree recollections
    *range(94163702, 94163708 + 1),  # Grand Substitute raid
    *range(94164200, 94164214 + 1),  # GUNMA Slobs with card resistance
    *range(94164215, 94164219 + 1),  # GUNMA Clone Nagayoshi with Guts
    *range(94164230, 94164234 + 1),  # GUNMA Gold Mega Slob with NP evasion
]

EXCLUDE_REWARD_QUESTS = [
    1000825,  # 终局特异点 section 12
    3000540,  # Atlantis section 18
    4000729,  # Duplicate rewards of 4000709
    4000799,  # Duplicate rewards of 4000709
    94040905,  # Battle In NewYork 2019
    94067707,  # Battle In NewYork 2022 > 2019 rerun story
    94077706,  # カルデア妖精騎士杯
    94087053,
    94087054,
    94087055,
    94087056,
    94087057,
    94087058,
    94087059,  # 【聖杯戦線 ～白天の城、黒夜の城～】night war bard
    94086956,
    94086957,
    94086959,
    94086960,
    94086961,
    94086964,
    94086965,
    94086966,
    94086969,
    94086970,  # 【聖杯戦線 ～白天の城、黒夜の城～】night main story
    94143891,  #  復刻:昭和キ神計画 留めおかまし大和魂
    94163710,  # Limited-time version of 94163709
    *SAME_QUEST_REMAP.values(),
    *range(94148911, 94148911 + 8),  # Grand Extra I 火&地 share
    *range(94149011, 94149011 + 8),  # Grand Extra II 星&水 share
    *range(94150811, 94150811 + 8),  # Grand Archer unknown duplicate share
]


FREE_EXCHANGE_SVT_EVENTS = [
    80450,  # 109, 3000日突破記念
    80374,  # 68, 2500万DL突破纪念活动
    80288,  # 25, 2000万DL突破活动
    80265,  # 60, 1800万下载突破纪念活动
    80220,  # 54, 1500万DL突破纪念活动
    80068,  # 42, 1000万下载突破纪念活动
]

# skip some old events without battle data
GUARANTEED_RARE_COPY_ENEMY_WARS = [
    # copy
    9033,  # ぐだぐだ帝都聖杯奇譚
    9057,  # 復刻:ぐだぐだ帝都聖杯奇譚
    9109,  # 鎌倉
    9125,  # ハロウィン・ライジング ～砂塵の女王と暗黒の使徒～
    # rare
    9058,  # レディ・ライネスの事件簿
    9130,  # 復刻版:レディ・ライネスの事件簿
    9071,  # ラスベガス
    9087,  # 復刻:ラスベガス
    9091,  # サーヴァント・サマーキャンプ！ ～カルデア・スリラーナイト～
    9113,  # 復刻:サーヴァント・サマーキャンプ！
    9166,  # 魔法使いの夜
    9193,  # カルデア・Ｕ－サマーアイランド
]

EXTRA_WAR_EVENT_MAPPING: dict[int, int] = {
    108: 80038,
    201: 80044,
    202: 80059,
    203: 80072,
    204: 80077,
    311: 80421,
    404: 80491,
    406: 80585,
    8396: 80543,
    8398: 80551,
    8399: 80555,
    8401: 80571,
    8402: 80571,
    8403: 80571,
    8404: 80577,
    8405: 80581,
    8406: 80584,
    8407: 80587,
}

SUB_EVENTS: dict[int, list[int]] = {
    80557: [80569, 80560, 80561, 80562, 80563, 80564, 80565, 80566, 80567, 80568],
    80613: [80615, 80616, 80617, 80618, 80619, 80620, 80621, 80622, 80623],
}

SVT_FACE_LIMITS: dict[int, list[int]] = {
    9935510: [1],  # ゲーティア
    9936700: [1],  # アルトリア・ペンドラゴン
    9936701: [1],  # アルトリア・ペンドラゴン
    9936870: [1],  # イリヤスフィール
    9936880: [1],  # クロエ・フォン・アインツベルン
    9936960: [1],  # 佐々木小次郎
    9936980: [3],  # エミヤ
    9936990: [2],  # 天草四郎
    9937000: [1],  # アルトリア・ペンドラゴン〔オルタ〕
    9937120: [1],  # エルキドゥ
    9937200: [1],  # 牛若丸
    9938960: [1],  # 真田エミ村
    9938980: [1],  # スーパー土方
    9939010: [1],  # 新宿のアーチャー
    9939020: [1],  # 新宿のアーチャー
    9939150: [2],  # 殺生院キアラ
    9939160: [1],  # パッションリップ
    9939360: [1],  # ダユー
    9939370: [1],  # メガロス
    9939570: [1],  # メイヴ監獄長
    9939580: [1],  # ネロ・クラウディウス
    9939690: [4],  # 宝蔵院胤舜
    9939700: [2],  # 酒呑童子
    9939710: [2],  # 源頼光
    9940370: [1],  # 黒聖杯
    9940380: [1],  # 火のアイリ
    9940390: [1],  # 水のアイリ
    9940400: [1],  # 風のアイリ
    9940410: [1],  # 土のアイリ
    9940530: [1],  # 茨木童子
    9940600: [1],  # 丑御前
    9941050: [4],  # アビゲイル・ウィリアムズ
    9941170: [3],  # アナスタシア
    9941180: [4],  # シグルド
    9941400: [1],  # ＢＢ
    9941540: [1],  # 始皇帝
    9941670: [1],  # ブラック・ケツァルマスク
    9941700: [1],  # おんせん魔猿
    9941710: [1],  # がんたん魔猿
    9941720: [1],  # ふろしき魔猿
    9941750: [1],  # 衛士長
    9941880: [1],  # カーマ
    9941900: [1],  # 哪吒
    9942010: [1],  # ウィリアム・シェイクスピア
    9942080: [1],  # アルジュナ〔オルタ〕
    9942150: [1],  # 宮本武蔵
    9942250: [1],  # キリシュタリア
    9942410: [1],  # タマモキャット
    9942510: [1],  # カリギュラ
    9943090: [1],  # アルトリア・キャスター
    9943220: [1],  # パーシヴァル
    9943280: [1],  # パーシヴァル
    9943320: [0],  # 妖精騎士ランスロット
    9943330: [2],  # メリュジーヌ
    9943410: [1],  # カーマ
    9943850: [1],  # ドン・キホーテ
    9943860: [1],  # 張角
    9943880: [1],  # ジェームズ・モリアーティ
    9944220: [2],  # 千利休
    9944690: [2],  # ソドムズビースト／ドラコー
    9944970: [1],  # ドライノッブ
    9944820: [1],  # メドゥーサ
    9945349: [2],  # 上杉謙信
    9945430: [1],  # アレッサンドロ・ディ・カリオストロ
    9945710: [1],  # カルナ
    9945740: [1],  # テノチティトラン
    9945760: [1],  # 謎のヒロインXX〔オルタ〕
    9945340: [2],  # 上杉謙信
    9945700: [1],  # ＢＢドバイ
    9945770: [1],  # 謎のヒロインXX〔オルタ〕
    9946210: [1],  # 小野小町
    9945780: [1],  # ＢＢドバイ
    9945790: [1],  # 岸波白野
    9945580: [1],  # 岸波白野
    9945450: [1],  # 巌窟王　モンテ・クリスト
    9946350: [2],  # メタトロン・ジャンヌ
    9946340: [1],  # メタトロン・ジャンヌ
}
