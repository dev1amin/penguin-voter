"""
Penguin Name Multi-Submitter
Adventure World - Rockhopper Penguin Baby: kibou
Gera identidades japonesas unicas, resolve captcha via Capzy, e submete votos.
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

from playwright.sync_api import sync_playwright
import random
import time
import requests
import os
import datetime
import logging
import stats

# ============================================================
# CONFIG
# ============================================================

FORM_URL = "https://form.run/@aws-pennamer-rockhopper"
PENGUIN_NAME = "キボウ"
PENGUIN_NAME_KANA = "キボウ"
NUM_SUBMISSIONS = 1000

# Capzy API — coloque sua key aqui ou na env var CAPZY_API_KEY
CAPZY_API_KEY = os.environ.get("CAPZY_API_KEY", "")  # definir via env (Easypanel) ou variavel de ambiente local
CAPZY_BASE = "https://api.capzy.ai"

# Timing humano: comeca devagar, vai acelerando ao longo do dia
MAX_DELAY = 22       # delay entre envios no inicio (segundos)
MIN_DELAY = 7        # delay entre envios no final
BREAK_CHANCE = 0.01  # 1% de chance de pausa longa (simula humano saindo)
BREAK_MIN = 60       # pausa longa minima (1 min)
BREAK_MAX = 180      # pausa longa maxima (3 min)
CONTEXT_ROTATE = 40  # novo contexto de browser a cada N envios

# Arquivo de log e progresso
LOG_FILE = "penguin_votes.log"
PROGRESS_FILE = "penguin_progress.txt"
TOTAL_FILE = "penguin_total.txt"
BATCH_SIZE = 1000  # votos por batch, depois reinicia automatico

# ============================================================
# POOLS DE DADOS JAPONESES
# ============================================================

FAMILY_NAMES = [
    ("佐藤", "サトウ", "satou"),
    ("鈴木", "スズキ", "suzuki"),
    ("高橋", "タカハシ", "takahashi"),
    ("田中", "タナカ", "tanaka"),
    ("渡辺", "ワタナベ", "watanabe"),
    ("伊藤", "イトウ", "itou"),
    ("山本", "ヤマモト", "yamamoto"),
    ("中村", "ナカムラ", "nakamura"),
    ("小林", "コバヤシ", "kobayashi"),
    ("加藤", "カトウ", "katou"),
    ("吉田", "ヨシダ", "yoshida"),
    ("山田", "ヤマダ", "yamada"),
    ("松本", "マツモト", "matsumoto"),
    ("井上", "イノウエ", "inoue"),
    ("木村", "キムラ", "kimura"),
    ("林", "ハヤシ", "hayashi"),
    ("清水", "シミズ", "shimizu"),
    ("山崎", "ヤマザキ", "yamazaki"),
    ("森", "モリ", "mori"),
    ("池田", "イケダ", "ikeda"),
    ("橋本", "ハシモト", "hashimoto"),
    ("阿部", "アベ", "abe"),
    ("石川", "イシカワ", "ishikawa"),
    ("前田", "マエダ", "maeda"),
    ("藤田", "フジタ", "fujita"),
    ("岡田", "オカダ", "okada"),
    ("後藤", "ゴトウ", "gotou"),
    ("長谷川", "ハセガワ", "hasegawa"),
    ("石井", "イシイ", "ishii"),
    ("村上", "ムラカミ", "murakami"),
    ("近藤", "コンドウ", "kondou"),
    ("坂本", "サカモト", "sakamoto"),
    ("遠藤", "エンドウ", "endou"),
    ("藤井", "フジイ", "fujii"),
    ("青木", "アオキ", "aoki"),
    ("三浦", "ミウラ", "miura"),
    ("西村", "ニシムラ", "nishimura"),
    ("福田", "フクダ", "fukuda"),
    ("太田", "オオタ", "oota"),
    ("岡", "オカ", "oka"),
]

GIVEN_NAMES = [
    ("亜紀", "アキ", "aki", "F"),
    ("美咲", "ミサキ", "misaki", "F"),
    ("結衣", "ユイ", "yui", "F"),
    ("さくら", "サクラ", "sakura", "F"),
    ("花", "ハナ", "hana", "F"),
    ("陽子", "ヨウコ", "youko", "F"),
    ("真由美", "マユミ", "mayumi", "F"),
    ("恵", "メグミ", "megumi", "F"),
    ("裕子", "ユウコ", "yuuko", "F"),
    ("千尋", "チヒロ", "chihiro", "F"),
    ("愛", "アイ", "ai", "F"),
    ("里奈", "リナ", "rina", "F"),
    ("彩", "アヤ", "aya", "F"),
    ("麻衣", "マイ", "mai", "F"),
    ("由美", "ユミ", "yumi", "F"),
    ("直美", "ナオミ", "naomi", "F"),
    ("明日香", "アスカ", "asuka", "F"),
    ("葵", "アオイ", "aoi", "F"),
    ("七海", "ナナミ", "nanami", "F"),
    ("遥", "ハルカ", "haruka", "F"),
    ("太郎", "タロウ", "tarou", "M"),
    ("健太", "ケンタ", "kenta", "M"),
    ("翔", "ショウ", "shou", "M"),
    ("大輝", "ダイキ", "daiki", "M"),
    ("蓮", "レン", "ren", "M"),
    ("悠真", "ユウマ", "yuuma", "M"),
    ("拓也", "タクヤ", "takuya", "M"),
    ("健一", "ケンイチ", "kenichi", "M"),
    ("直樹", "ナオキ", "naoki", "M"),
    ("誠", "マコト", "makoto", "M"),
    ("隆", "タカシ", "takashi", "M"),
    ("浩二", "コウジ", "kouji", "M"),
    ("和也", "カズヤ", "kazuya", "M"),
    ("亮", "リョウ", "ryou", "M"),
    ("啓介", "ケイスケ", "keisuke", "M"),
    ("雄太", "ユウタ", "yuuta", "M"),
    ("大地", "ダイチ", "daichi", "M"),
    ("海斗", "カイト", "kaito", "M"),
    ("悠斗", "ユウト", "yuuto", "M"),
    ("颯太", "ソウタ", "souta", "M"),
]

ADDRESSES = [
    {"postal": "1500001", "pref": "東京都", "city": "渋谷区", "street": "神宮前2-15-8"},
    {"postal": "1500002", "pref": "東京都", "city": "渋谷区", "street": "渋谷1-24-7"},
    {"postal": "1600022", "pref": "東京都", "city": "新宿区", "street": "新宿3-8-12"},
    {"postal": "1040061", "pref": "東京都", "city": "中央区", "street": "銀座4-6-18"},
    {"postal": "5300001", "pref": "大阪府", "city": "大阪市北区", "street": "梅田1-3-1"},
    {"postal": "5420085", "pref": "大阪府", "city": "大阪市中央区", "street": "心斎橋筋2-7-18"},
    {"postal": "6008216", "pref": "京都府", "city": "京都市下京区", "street": "東洞院通七条下る2-10"},
    {"postal": "4600008", "pref": "愛知県", "city": "名古屋市中区", "street": "栄3-5-12"},
    {"postal": "8100001", "pref": "福岡県", "city": "福岡市中央区", "street": "天神2-11-1"},
    {"postal": "0600061", "pref": "北海道", "city": "札幌市中央区", "street": "南一条西5-20"},
    {"postal": "9030815", "pref": "沖縄県", "city": "那覇市", "street": "首里金城町49番地"},
    {"postal": "2200011", "pref": "神奈川県", "city": "横浜市西区", "street": "高島2-19-12"},
    {"postal": "3300846", "pref": "埼玉県", "city": "さいたま市大宮区", "street": "大門町1-32"},
    {"postal": "2600013", "pref": "千葉県", "city": "千葉市中央区", "street": "中央3-10-8"},
    {"postal": "6500021", "pref": "兵庫県", "city": "神戸市中央区", "street": "三宮町1-9-1"},
    {"postal": "7300035", "pref": "広島県", "city": "広島市中区", "street": "本通8-28"},
    {"postal": "7600023", "pref": "香川県", "city": "高松市", "street": "寿町1-3-2"},
    {"postal": "9200981", "pref": "石川県", "city": "金沢市", "street": "片町1-7-15"},
    {"postal": "6492201", "pref": "和歌山県", "city": "西牟婁郡白浜町", "street": "堅田2399"},
    {"postal": "3900811", "pref": "長野県", "city": "松本市", "street": "中央1-20-7"},
    {"postal": "9800021", "pref": "宮城県", "city": "仙台市青葉区", "street": "中央2-4-5"},
    {"postal": "7700831", "pref": "徳島県", "city": "徳島市", "street": "寺島本町西1-5"},
    {"postal": "5140007", "pref": "三重県", "city": "津市", "street": "大谷町23番地"},
    {"postal": "9500088", "pref": "新潟県", "city": "新潟市中央区", "street": "万代1-3-30"},
    {"postal": "8600844", "pref": "熊本県", "city": "熊本市中央区", "street": "水道町4-39"},
]

REASON_OPENERS = [
    "キボウ（希望）という名前は、",
    "「キボウ」という名前に込めた想いは、",
    "この名前「キボウ」には、",
    "キボウと名付けたい理由は、",
    "「希望」の意味を持つキボウという名前は、",
    "キボウ——希望。この名前を選んだのは、",
]

REASON_BODIES = [
    "この小さな命が世界に希望の光を届けてくれると信じているからです。キタイワトビペンギンは絶滅危惧種であり、一羽一羽の誕生が種の未来を守る大きな一歩です。",
    "赤ちゃんの元気いっぱいに岩を飛び越える姿が、困難を乗り越える希望そのものだと感じたからです。その小さな体に宿る生命力に心を動かされました。",
    "アドベンチャーワールドで多くの人々に愛され、笑顔と勇気を届ける存在になってほしいという願いからです。ペンギンの赤ちゃんは見る人すべてに幸せを運んでくれます。",
    "自然界で力強く生きるキタイワトビペンギンの姿に、未来への希望を重ねたからです。厳しい環境の中でも仲間と共に生き抜く姿は、私たちに大切なことを教えてくれます。",
    "この赤ちゃんの誕生が、動物保護と自然環境への関心を高めるきっかけになってほしいと願っているからです。小さな命が大きな希望となり、多くの人の心に響くことを信じています。",
    "子どもたちがこの赤ちゃんを見て「希望」という言葉の温かさを感じてくれたらという想いからです。名前を通じて、命の尊さと未来への期待を伝えたいと思いました。",
    "ペンギンが海から陸に上がり、岩場を懸命に登る姿は、まさに希望に向かって進む姿そのものだからです。この赤ちゃんにも、どんな困難も乗り越えてほしいという気持ちを込めました。",
    "世界中で環境問題が深刻化する中、この赤ちゃんの誕生は自然界からの希望のメッセージだと感じたからです。その小さな存在が、多くの人に前向きな気持ちを届けてくれるはずです。",
]

REASON_CLOSERS = [
    "元気に育ち、たくさんの人々に愛される存在になることを心から願っています。",
    "キボウという名前と共に、健やかに成長してくれることを祈っています。",
    "この赤ちゃんが、アドベンチャーワールドの新しい希望の星になることを楽しみにしています。",
    "希望という名前にふさわしい、明るく力強い一生を送ってほしいです。",
    "キボウが多くの人々の心に希望を届ける存在になってくれたら、これほど嬉しいことはありません。",
    "小さなキボウが大きく育ち、仲間たちと幸せに暮らすことを心から応援しています。",
    "いつかキボウに会いに行ける日を楽しみにしています。",
    "この名前が赤ちゃんの未来を明るく照らすことを信じています。",
]


# ============================================================
# LOGGING + TIMING
# ============================================================

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(message)s',
        handlers=[
            logging.FileHandler(LOG_FILE, encoding='utf-8'),
            logging.StreamHandler(sys.stdout),
        ]
    )

def _get_delay(current, total):
    """Delay decrescente com jitter — comeca lento, vai acelerando."""
    progress = current / max(total, 1)
    base = MAX_DELAY - (MAX_DELAY - MIN_DELAY) * progress
    jitter = random.uniform(-base * 0.3, base * 0.3)
    delay = max(MIN_DELAY, base + jitter)
    if random.random() < BREAK_CHANCE:
        pause = random.uniform(BREAK_MIN, BREAK_MAX)
        logging.info(f"  [pausa] Simulando pausa humana de {pause:.0f}s...")
        delay += pause
    return delay

def _read_cumulative():
    """Le o total acumulado de todos os batches anteriores."""
    try:
        with open(TOTAL_FILE, 'r') as f:
            lines = f.readlines()
            for line in lines:
                if line.startswith("total_ok="):
                    ok = int(line.split("=")[1].strip())
                elif line.startswith("total_fail="):
                    fail = int(line.split("=")[1].strip())
                elif line.startswith("batches="):
                    batches = int(line.split("=")[1].strip())
            return ok, fail, batches
    except Exception:
        return 0, 0, 0

def _save_cumulative(total_ok, total_fail, batches):
    """Salva o total acumulado em disco."""
    with open(TOTAL_FILE, 'w', encoding='utf-8') as f:
        f.write(f"total_ok={total_ok}\n")
        f.write(f"total_fail={total_fail}\n")
        f.write(f"batches={batches}\n")
        f.write(f"updated={datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

def _update_progress(success, failed, total, start_time, cum_ok=0, cum_fail=0, batch_num=1):
    elapsed = time.time() - start_time
    rate = success / (elapsed / 3600) if elapsed > 0 else 0
    grand_total = cum_ok + success
    with open(PROGRESS_FILE, 'w', encoding='utf-8') as f:
        f.write(f"Penguin Vote Progress - {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"---\n")
        f.write(f"TOTAL GERAL: {grand_total} votos enviados\n")
        f.write(f"---\n")
        f.write(f"Batch atual: #{batch_num}\n")
        f.write(f"Batch progresso: {success}/{total}\n")
        f.write(f"Batch falhas: {failed}\n")
        f.write(f"Taxa: {rate:.1f}/hora\n")
        f.write(f"Tempo batch: {elapsed/3600:.1f}h\n")


# ============================================================
# CAPZY CAPTCHA SOLVER
# ============================================================

def solve_recaptcha(page):
    """Extrai o sitekey da pagina e resolve via Capzy API."""
    logging.info("  [captcha] Procurando sitekey...")
    sitekey = _extract_sitekey(page)
    if not sitekey:
        logging.info("  [captcha] Sitekey nao encontrado.")
        return None

    logging.info(f"  [captcha] Sitekey: {sitekey[:20]}...")
    page_url = page.url

    # Tenta v2 primeiro, se Capzy recomendar outro tipo, usa esse
    task_type = "ReCaptchaV2TaskProxyLess"
    for attempt_type in range(2):
        logging.info(f"  [captcha] Enviando para Capzy ({task_type})...")
        resp = requests.post(f"{CAPZY_BASE}/createTask", json={
            "clientKey": CAPZY_API_KEY,
            "task": {
                "type": task_type,
                "websiteURL": page_url,
                "websiteKey": sitekey,
            }
        }, timeout=30)
        data = resp.json()

        if data.get("errorId"):
            recommended = data.get("recommendedTaskType")
            if recommended and recommended != task_type:
                logging.info(f"  [captcha] Capzy recomendou {recommended}, tentando...")
                task_type = recommended
                continue
            logging.info(f"  [captcha] Erro ao criar task: {data.get('errorDescription', data)}")
            return None
        break

    task_id = data.get("taskId")
    if not task_id:
        logging.info(f"  [captcha] Sem taskId na resposta: {data}")
        return None

    logging.info(f"  [captcha] Task criada: {task_id}. Aguardando resolucao...")

    # 2. Poll ate resolver
    for attempt in range(60):
        time.sleep(3)
        resp = requests.post(f"{CAPZY_BASE}/getTaskResult", json={
            "clientKey": CAPZY_API_KEY,
            "taskId": task_id,
        }, timeout=30)
        result = resp.json()

        status = result.get("status", "")
        if status == "ready":
            token = result.get("solution", {}).get("gRecaptchaResponse")
            if token:
                logging.info(f"  [captcha] Resolvido! Token: {token[:40]}...")
                return token
            logging.info(f"  [captcha] Status ready mas sem token: {result}")
            return None

        if result.get("errorId"):
            logging.info(f"  [captcha] Erro: {result.get('errorDescription', result)}")
            return None

        if attempt % 5 == 0:
            logging.info(f"  [captcha] Aguardando... ({attempt * 3}s)")

    logging.info("  [captcha] Timeout apos 180s.")
    return None


def inject_captcha_token(page, token):
    """Injeta o token resolvido no formulario."""
    page.evaluate(f"""() => {{
        // Injeta em todos os textareas de recaptcha
        document.querySelectorAll('textarea[name="g-recaptcha-response"]').forEach(el => {{
            el.value = "{token}";
        }});

        // Tenta chamar o callback do recaptcha
        try {{
            if (typeof ___grecaptcha_cfg !== 'undefined') {{
                let clients = ___grecaptcha_cfg.clients;
                for (let cid in clients) {{
                    let client = clients[cid];
                    // Busca o callback recursivamente
                    let findCallback = (obj, depth) => {{
                        if (depth > 5 || !obj) return;
                        for (let key in obj) {{
                            if (typeof obj[key] === 'function' && key.length < 5) {{
                                try {{ obj[key]("{token}"); }} catch(e) {{}}
                            }} else if (typeof obj[key] === 'object') {{
                                findCallback(obj[key], depth + 1);
                            }}
                        }}
                    }};
                    findCallback(client, 0);
                }}
            }}
        }} catch(e) {{}}

        // Fallback: tenta grecaptcha.getResponse e callback padrao
        try {{
            if (window.grecaptcha) {{
                let widgetId = 0;
                let cb = grecaptcha.getResponse.bind(null, widgetId);
            }}
        }} catch(e) {{}}
    }}""")
    logging.info("  [captcha] Token injetado no formulario.")


def _extract_sitekey(page):
    """Extrai o reCAPTCHA sitekey do DOM."""
    # Metodo 1: data-sitekey no elemento .g-recaptcha
    sitekey = page.evaluate("""() => {
        let el = document.querySelector('[data-sitekey]');
        return el ? el.getAttribute('data-sitekey') : null;
    }""")
    if sitekey:
        return sitekey

    # Metodo 2: iframe do recaptcha (parametro k=)
    sitekey = page.evaluate("""() => {
        let frames = document.querySelectorAll('iframe[src*="recaptcha"]');
        for (let f of frames) {
            let m = f.src.match(/[?&]k=([^&]+)/);
            if (m) return m[1];
        }
        return null;
    }""")
    if sitekey:
        return sitekey

    # Metodo 3: procura no render config do grecaptcha
    sitekey = page.evaluate("""() => {
        try {
            if (typeof ___grecaptcha_cfg !== 'undefined') {
                let clients = ___grecaptcha_cfg.clients;
                for (let cid in clients) {
                    let c = clients[cid];
                    let find = (obj, depth) => {
                        if (depth > 5 || !obj) return null;
                        for (let key in obj) {
                            if (typeof obj[key] === 'string' && obj[key].match(/^6L[\\w-]{38}$/))
                                return obj[key];
                            if (typeof obj[key] === 'object') {
                                let r = find(obj[key], depth + 1);
                                if (r) return r;
                            }
                        }
                        return null;
                    };
                    let r = find(c, 0);
                    if (r) return r;
                }
            }
        } catch(e) {}
        return null;
    }""")
    return sitekey


# ============================================================
# IDENTITY GENERATOR
# ============================================================

def generate_identity():
    """Gera uma identidade japonesa unica."""
    family = random.choice(FAMILY_NAMES)
    given = random.choice(GIVEN_NAMES)
    addr = random.choice(ADDRESSES)

    family_kanji, family_kana, family_romaji = family
    given_kanji, given_kana, given_romaji, _ = given

    full_kanji = f"{family_kanji} {given_kanji}"
    full_kana_proper = f"{family_kana} {given_kana}"

    year = random.randint(1970, 2005)
    month = random.randint(1, 12)
    day = random.randint(1, 28)

    phone_prefix = random.choice(["070", "080", "090"])
    phone_rest = "".join([str(random.randint(0, 9)) for _ in range(8)])
    phone = f"{phone_prefix}{phone_rest}"

    email = _generate_email(family_romaji, given_romaji)
    reason = _generate_reason()

    return {
        "name_kanji": full_kanji,
        "name_kana": full_kana_proper,
        "year": str(year),
        "month": str(month),
        "day": str(day),
        "postal": addr["postal"],
        "pref": addr["pref"],
        "city": addr["city"],
        "street": addr["street"],
        "email": email,
        "phone": phone,
        "reason": reason,
    }


def _generate_email(family_romaji, given_romaji):
    """Gera email gmail variado baseado no nome."""
    num_digits = random.choice([0, 1, 2])
    suffix = "".join([str(random.randint(0, 9)) for _ in range(num_digits)]) if num_digits else ""

    patterns = [
        f"{given_romaji}{family_romaji}{suffix}",
        f"{family_romaji}{given_romaji}{suffix}",
        f"{given_romaji}.{family_romaji}{suffix}",
        f"{family_romaji}.{given_romaji}{suffix}",
        f"{given_romaji[0]}.{family_romaji}{suffix}",
        f"{family_romaji}{given_romaji[0]}{suffix}",
        f"{given_romaji}{suffix}",
        f"{given_romaji}_{family_romaji}{suffix}",
    ]

    chosen = random.choice(patterns)
    return f"{chosen}@gmail.com"


def _generate_reason():
    """Gera motivo unico combinando partes aleatorias."""
    opener = random.choice(REASON_OPENERS)
    body = random.choice(REASON_BODIES)
    closer = random.choice(REASON_CLOSERS)
    return f"{opener}{body}{closer}"


# ============================================================
# FORM FILLER
# ============================================================

def _fill_date_sequentially(page, identity):
    """Preenche ano, mes e dia sequencialmente usando IDs e JS direto para Vue reactivity."""

    # Detectar os selects de data por ID ou posicao
    date_info = page.evaluate("""() => {
        let all = Array.from(document.querySelectorAll('select'));
        let result = {year: null, month: null, day: null};
        for (let s of all) {
            let id = s.id || '';
            if (id.includes('year') || s.className.includes('year')) {
                result.year = {id: s.id, opts: Array.from(s.options).map(o => ({v: o.value, t: o.text})).slice(0, 5)};
            } else if (id.includes('month') || s.className.includes('month')) {
                result.month = {id: s.id, opts: Array.from(s.options).map(o => ({v: o.value, t: o.text}))};
            } else if (id.includes('day') || s.className.includes('day')) {
                result.day = {id: s.id, opts: Array.from(s.options).map(o => ({v: o.value, t: o.text}))};
            }
        }
        // Fallback: selects sem nome que nao sao region
        if (!result.year) {
            for (let s of all) {
                if (s.name && s.name.includes('region')) continue;
                let opts = Array.from(s.options).map(o => o.value);
                if (opts.length > 30 && (opts.includes('1990') || opts.includes('2000'))) {
                    result.year = {id: s.id, opts: Array.from(s.options).map(o => ({v: o.value, t: o.text})).slice(0, 5)};
                    break;
                }
            }
        }
        return result;
    }""")

    logging.info(f"  [date] Detectados: year={date_info.get('year',{}).get('id','?')}, month={date_info.get('month',{}).get('id','?')}, day={date_info.get('day',{}).get('id','?')}")

    # 1. Preencher ANO
    year_id = date_info.get("year", {}).get("id")
    if not year_id:
        logging.info("  [date] Select de ano nao encontrado!")
        return

    year_sel = page.locator(f"#{year_id}")
    year_sel.select_option(identity["year"])
    year_sel.dispatch_event("change")
    logging.info(f"  [date] Ano selecionado: {identity['year']}")
    page.wait_for_timeout(2000)

    # 2. Preencher MES — recarregar opcoes apos ano mudar
    month_id = date_info.get("month", {}).get("id")
    if not month_id:
        logging.info("  [date] Select de mes nao encontrado!")
        return

    month_sel = page.locator(f"#{month_id}")

    # Dump das opcoes disponiveis para achar o formato correto
    for wait in range(15):
        month_opts = page.evaluate(f"""() => {{
            let s = document.getElementById('{month_id}');
            if (!s) return [];
            return Array.from(s.options).map(o => ({{v: o.value, t: o.text}}));
        }}""")
        real_opts = [o for o in month_opts if o["v"] and o["v"] != "" and o["v"] != "--"]
        if len(real_opts) >= 12:
            break
        logging.info(f"  [date] Esperando opcoes do mes... ({wait+1}, {len(real_opts)} opts)")
        page.wait_for_timeout(1000)

    logging.info(f"  [date] Opcoes do mes: {month_opts[:5]}")

    # Tentar varios formatos do mes
    month_val = identity["month"]
    month_padded = month_val.zfill(2)
    selected = False
    for try_val in [month_val, month_padded, f"{month_val}月"]:
        matching = [o for o in month_opts if o["v"] == try_val]
        if matching:
            # Usar JS para setar valor e trigger Vue
            page.evaluate(f"""() => {{
                let s = document.getElementById('{month_id}');
                s.value = '{try_val}';
                s.dispatchEvent(new Event('input', {{bubbles: true}}));
                s.dispatchEvent(new Event('change', {{bubbles: true}}));
                // Vue 2 trigger
                if (s.__vue__) {{
                    try {{ s.__vue__.$emit('input', '{try_val}'); }} catch(e) {{}}
                    try {{ s.__vue__.$emit('change', '{try_val}'); }} catch(e) {{}}
                }}
            }}""")
            logging.info(f"  [date] Mes selecionado via JS: {try_val}")
            selected = True
            break

    if not selected:
        # Fallback: selecionar por label/text
        for try_val in [month_val, month_padded]:
            try:
                month_sel.select_option(label=try_val)
                month_sel.dispatch_event("change")
                logging.info(f"  [date] Mes selecionado por label: {try_val}")
                selected = True
                break
            except Exception:
                continue

    if not selected:
        # Ultimate fallback: selecionar pelo indice (mes 1 = indice 1, etc.)
        try:
            month_int = int(month_val)
            if len(real_opts) >= month_int:
                opt_val = real_opts[month_int - 1]["v"]
                page.evaluate(f"""() => {{
                    let s = document.getElementById('{month_id}');
                    s.value = '{opt_val}';
                    s.dispatchEvent(new Event('input', {{bubbles: true}}));
                    s.dispatchEvent(new Event('change', {{bubbles: true}}));
                }}""")
                logging.info(f"  [date] Mes selecionado por indice: {opt_val}")
                selected = True
        except Exception as e:
            logging.info(f"  [date] Fallback indice falhou: {e}")

    if not selected:
        logging.info(f"  [date] FALHOU em selecionar mes. Opcoes: {month_opts}")

    page.wait_for_timeout(2000)

    # 3. Preencher DIA
    day_id = date_info.get("day", {}).get("id")
    if not day_id:
        logging.info("  [date] Select de dia nao encontrado!")
        return

    day_sel = page.locator(f"#{day_id}")

    for wait in range(15):
        day_opts = page.evaluate(f"""() => {{
            let s = document.getElementById('{day_id}');
            if (!s) return [];
            return Array.from(s.options).map(o => ({{v: o.value, t: o.text}}));
        }}""")
        real_day_opts = [o for o in day_opts if o["v"] and o["v"] != "" and o["v"] != "--"]
        if len(real_day_opts) >= 28:
            break
        logging.info(f"  [date] Esperando opcoes do dia... ({wait+1}, {len(real_day_opts)} opts)")
        page.wait_for_timeout(1000)

    logging.info(f"  [date] Opcoes do dia: {day_opts[:5]}")

    day_val = identity["day"]
    day_padded = day_val.zfill(2)
    day_selected = False
    for try_val in [day_val, day_padded, f"{day_val}日"]:
        matching = [o for o in day_opts if o["v"] == try_val]
        if matching:
            page.evaluate(f"""() => {{
                let s = document.getElementById('{day_id}');
                s.value = '{try_val}';
                s.dispatchEvent(new Event('input', {{bubbles: true}}));
                s.dispatchEvent(new Event('change', {{bubbles: true}}));
                if (s.__vue__) {{
                    try {{ s.__vue__.$emit('input', '{try_val}'); }} catch(e) {{}}
                    try {{ s.__vue__.$emit('change', '{try_val}'); }} catch(e) {{}}
                }}
            }}""")
            logging.info(f"  [date] Dia selecionado via JS: {try_val}")
            day_selected = True
            break

    if not day_selected:
        try:
            day_int = int(day_val)
            if len(real_day_opts) >= day_int:
                opt_val = real_day_opts[day_int - 1]["v"]
                page.evaluate(f"""() => {{
                    let s = document.getElementById('{day_id}');
                    s.value = '{opt_val}';
                    s.dispatchEvent(new Event('input', {{bubbles: true}}));
                    s.dispatchEvent(new Event('change', {{bubbles: true}}));
                }}""")
                logging.info(f"  [date] Dia selecionado por indice: {opt_val}")
                day_selected = True
        except Exception as e:
            logging.info(f"  [date] Fallback dia indice falhou: {e}")

    if not day_selected:
        logging.info(f"  [date] FALHOU em selecionar dia. Opcoes: {day_opts}")

    logging.info(f"  [date] Data preenchida: {identity['year']}/{identity['month']}/{identity['day']}")


def fill_and_submit(page, identity, index):
    """Preenche, resolve captcha, e submete automaticamente."""
    logging.info(f"[RK47] Submissao {index + 1}/{BATCH_SIZE} | {identity['name_kanji']} | {identity['email']}")

    page.goto(FORM_URL, wait_until="networkidle")
    page.wait_for_timeout(3000)

    # --- Preencher campos ---
    _safe_fill(page, 'input[name="_field_1653_name"]', PENGUIN_NAME)
    _safe_fill(page, 'textarea[name="_field_1654"]', identity["reason"])
    _safe_fill(page, 'input[name="_field_136_name"]', identity["name_kanji"])
    _safe_fill(page, 'input[name="_field_137_name_katakana"]', identity["name_kana"])

    # Data: selects sem atributo name — carregam dinamicamente (year -> month -> day)
    try:
        _fill_date_sequentially(page, identity)
    except Exception as e:
        logging.info(f"  [!] Erro data nascimento: {e}")

    _safe_fill(page, 'input[name="_field_140_postal_code"]', identity["postal"])
    page.wait_for_timeout(1500)
    # Postal code auto-fills pref/city — only fill if still empty
    pref_val = page.locator('select[name="_field_140_region"]').first.input_value() if page.locator('select[name="_field_140_region"]').count() > 0 else ""
    if not pref_val or pref_val == "":
        _safe_select_label(page, 'select[name="_field_140_region"]', identity["pref"])
    muni_val = page.locator('input[name="_field_140_municipality"]').first.input_value() if page.locator('input[name="_field_140_municipality"]').count() > 0 else ""
    if not muni_val or muni_val == "":
        _safe_fill(page, 'input[name="_field_140_municipality"]', identity["city"])
    _safe_fill(page, 'input[name="_field_140_block_number"]', identity["street"])

    _safe_fill(page, 'input[name="_field_141"]', identity["email"])
    _safe_fill(page, 'input[name="_field_142"]', identity["phone"])

    # --- Aceitar termos ---
    try:
        # Clicar no label ou no checkbox diretamente
        agreement_label = page.locator('label:has-text("同意する")')
        if agreement_label.count() > 0:
            agreement_label.first.click()
            logging.info("  [terms] Clicado no label '同意する'")
        else:
            cb = page.locator('input[name="_field_143"]')
            if cb.count() > 0:
                cb.first.evaluate("el => el.checked = true")
                cb.first.dispatch_event("change")
                logging.info("  [terms] Checkbox marcado via JS")
            else:
                # Fallback: qualquer checkbox que nao seja honeypot
                checkboxes = page.locator('input[type="checkbox"]')
                for i in range(checkboxes.count()):
                    el = checkboxes.nth(i)
                    name = el.get_attribute("name") or ""
                    if "gotcha" not in name and "recaptcha" not in name.lower():
                        el.evaluate("el => el.checked = true")
                        el.dispatch_event("change")
                        logging.info("  [terms] Checkbox fallback marcado")
                        break
    except Exception as e:
        logging.info(f"  [!] Erro termos: {e}")

    logging.info("  [form] Campos preenchidos.")

    # --- Resolver captcha ---
    captcha_token = solve_recaptcha(page)
    if captcha_token:
        inject_captcha_token(page, captcha_token)
        page.wait_for_timeout(1000)
    else:
        # Fallback: tenta clicar no checkbox do reCAPTCHA pra trigger manual
        logging.info("  [captcha] Sem token — tentando clicar no checkbox do recaptcha...")
        try:
            recaptcha_frame = page.frame_locator('iframe[src*="recaptcha"]').first
            recaptcha_frame.locator('.recaptcha-checkbox-border, #recaptcha-anchor').click()
            page.wait_for_timeout(5000)
        except Exception:
            logging.info("  [captcha] Nao consegui clicar no recaptcha. Submissao pode falhar.")

    # --- Clicar confirmar ---
    logging.info("  [form] Tentando confirmar...")
    page.wait_for_timeout(1500)

    # Dispara validacao em todos os campos (trigger input/change events)
    page.evaluate("""() => {
        document.querySelectorAll('input, textarea, select').forEach(el => {
            el.dispatchEvent(new Event('input', {bubbles: true}));
            el.dispatchEvent(new Event('change', {bubbles: true}));
            el.dispatchEvent(new Event('blur', {bubbles: true}));
        });
    }""")
    page.wait_for_timeout(1000)

    confirm_btn = page.locator('[data-testid="confirm-or-submit-button"], button:has-text("入力内容を確認")')
    if confirm_btn.count() > 0:
        # Checar se esta disabled
        is_disabled = confirm_btn.first.get_attribute("disabled")
        if is_disabled:
            logging.info("  [form] Botao ainda disabled. Forcando enable...")
            confirm_btn.first.evaluate("""el => {
                el.disabled = false;
                el.classList.remove('disabled');
            }""")
            page.wait_for_timeout(500)

        confirm_btn.first.click(force=True)
        logging.info("  [form] Clicou confirmar!")
        page.wait_for_timeout(3000)

        # --- Clicar enviar ---
        logging.info("  [form] Clicando enviar...")
        submit_btn = page.locator('button:has-text("送信"), input[value="送信"], [data-testid="confirm-or-submit-button"]')
        if submit_btn.count() > 0:
            submit_btn.first.click(force=True)
        else:
            page.locator('button[type="submit"]').first.click(force=True)
    else:
        submit_btn = page.locator('button:has-text("送信"), button[type="submit"]')
        if submit_btn.count() > 0:
            submit_btn.first.click(force=True)

    # --- Aguardar resultado --- (True = confirmou na tela de agradecimento)
    return _wait_for_result(page)


def _wait_for_result(page):
    """True SO quando a submissao confirma: URL vira /thanks|/complete, ou aparece
    a tela de agradecimento. Erro de validacao ou timeout real => False.

    IMPORTANTE: ao enviar, o form navega pro /thanks e o page.evaluate lanca
    'Execution context was destroyed' — isso e o SINAL de sucesso, nao de falha.
    Por isso: checa page.url PRIMEIRO (nao lanca) e, na excecao, ESPERA em vez de
    desistir. (Era esse except->return que subcontava envios que de fato caiam.)"""
    for attempt in range(40):
        try:
            # URL primeiro — nao lanca durante navegacao
            if "/thanks" in page.url or "/complete" in page.url:
                logging.info("  [OK] Submissao CONFIRMADA (/thanks).")
                return True

            visible_text = page.evaluate("() => document.body.innerText || ''")

            if "ご応募ありがとう" in visible_text or "送信が完了" in visible_text:
                logging.info("  [OK] Submissao CONFIRMADA (tela de agradecimento).")
                return True

            # Erro de validacao visivel (so depois de dar tempo) => nao enviou
            if attempt >= 12 and ("未入力" in visible_text or "正しく入力" in visible_text):
                logging.warning("  [X] Form com erro de validacao — NAO enviado.")
                return False
        except Exception:
            # Contexto destruido = pagina navegando pro thank-you. Bom sinal: espera.
            pass

        page.wait_for_timeout(1000)

    logging.warning("  [X] Timeout sem confirmacao — contando como NAO enviado.")
    return False


def _safe_fill(page, selector, value):
    try:
        el = page.locator(selector)
        if el.count() > 0:
            el.first.fill(value)
    except Exception as e:
        logging.info(f"  [!] Nao consegui preencher {selector}: {e}")


def _safe_select(page, selector, value):
    try:
        el = page.locator(selector)
        if el.count() > 0:
            el.first.select_option(value)
    except Exception as e:
        logging.info(f"  [!] Nao consegui selecionar {selector}: {e}")


def _safe_select_label(page, selector, label):
    try:
        el = page.locator(selector)
        if el.count() > 0:
            el.first.select_option(label=label)
    except Exception as e:
        logging.info(f"  [!] Nao consegui selecionar {selector} label={label}: {e}")


# ============================================================
# MAIN
# ============================================================

def _run_batch(browser, batch_num, cum_ok, cum_fail):
    """Roda um batch de BATCH_SIZE submissoes. Retorna (success, failed)."""
    start_time = time.time()
    success = 0
    failed = 0
    context = None
    page = None

    for i in range(BATCH_SIZE):
        if i % CONTEXT_ROTATE == 0:
            if context:
                try:
                    context.close()
                except Exception:
                    pass
            vw = random.randint(1200, 1400)
            vh = random.randint(800, 1000)
            context = browser.new_context(
                viewport={"width": vw, "height": vh},
                locale="ja-JP",
            )
            page = context.new_page()
            logging.info(f"  [ctx] Novo contexto ({vw}x{vh}) — batch #{batch_num} bloco {i // CONTEXT_ROTATE + 1}")

        identity = generate_identity()
        global_num = cum_ok + cum_fail + success + failed + 1

        ok = False
        for attempt in range(2):
            try:
                fill_and_submit(page, identity, i)
                ok = True
                break
            except Exception as e:
                logging.warning(f"  [ERRO] #{global_num} tentativa {attempt+1}: {e}")
                if attempt == 0:
                    try:
                        page.wait_for_timeout(3000)
                    except Exception:
                        pass

        if ok:
            success += 1
        else:
            failed += 1
            logging.error(f"  [FALHA] #{global_num} falhou apos 2 tentativas.")

        _update_progress(success, failed, BATCH_SIZE, start_time, cum_ok, cum_fail, batch_num)

        if i < BATCH_SIZE - 1:
            delay = _get_delay(i, BATCH_SIZE)
            total_geral = cum_ok + success
            logging.info(f"  [wait] #{global_num} (total={total_geral}) — proximo em {delay:.0f}s")
            time.sleep(delay)

    if context:
        try:
            context.close()
        except Exception:
            pass

    return success, failed


def _seconds_until_midnight():
    now = stats.now_local()
    nxt = (now + datetime.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    return max(1, int((nxt - now).total_seconds()))


def main():
    setup_logging()
    target = stats.DAILY_TARGET

    st = stats.load()
    logging.info(f"[RK47] Penguin Name Voter — {PENGUIN_NAME_KANA} — META DIARIA {target}/dia (00->00)")
    logging.info(f"[RK47] Acumulado de sempre: {st['all_time_ok']} ok, {st['all_time_fail']} fail")
    logging.info(f"[RK47] Hoje ja: {stats.today_ok()}/{target}")
    logging.info(f"[RK47] Inicio: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = None
        page = None
        since_rotate = 0
        idle_logged = False

        while True:
            done_today = stats.today_ok()

            # Meta do dia batida -> dorme ate a proxima meia-noite (checa em blocos de 5min)
            if done_today >= target:
                if not idle_logged:
                    logging.info(f"[RK47] META DO DIA ATINGIDA: {done_today}/{target}. Dormindo ate 00:00.")
                    idle_logged = True
                if context:
                    try:
                        context.close()
                    except Exception:
                        pass
                    context = None
                    page = None
                    since_rotate = 0
                time.sleep(min(300, _seconds_until_midnight()))
                continue
            idle_logged = False

            # Rotaciona o contexto do browser periodicamente
            if context is None or since_rotate >= CONTEXT_ROTATE:
                if context:
                    try:
                        context.close()
                    except Exception:
                        pass
                vw = random.randint(1200, 1400)
                vh = random.randint(800, 1000)
                context = browser.new_context(viewport={"width": vw, "height": vh}, locale="ja-JP")
                page = context.new_page()
                since_rotate = 0
                logging.info(f"  [ctx] Novo contexto ({vw}x{vh})")

            identity = generate_identity()
            global_num = done_today + 1

            ok = False
            for attempt in range(2):
                try:
                    if fill_and_submit(page, identity, done_today):
                        ok = True
                        break
                    # Submeteu mas NAO confirmou -> tenta mais uma vez
                    logging.warning(f"  [?] hoje #{global_num} sem confirmacao (tentativa {attempt+1})")
                except Exception as e:
                    logging.warning(f"  [ERRO] hoje #{global_num} tentativa {attempt+1}: {e}")
                if attempt == 0:
                    try:
                        page.wait_for_timeout(3000)
                    except Exception:
                        pass

            done_today = stats.record(ok)
            since_rotate += 1

            if not ok:
                logging.error(f"  [FALHA] hoje #{global_num} nao confirmou apos 2 tentativas.")

            if done_today < target:
                delay = _get_delay(done_today, target)
                logging.info(f"  [wait] hoje {done_today}/{target} — proximo em {delay:.0f}s")
                time.sleep(delay)

        browser.close()


if __name__ == "__main__":
    main()
