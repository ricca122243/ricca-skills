# Прайс-сторис ELUNA с фото, космический стиль: тёмно-синий градиент, звёзды, луна. 1080×1920.
import base64, pathlib, sys
D = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
u = lambda n: f"data:image/{'png' if n.endswith('png') else 'jpeg'};base64," + base64.b64encode((D / n).read_bytes()).decode()

M = {
 'air': dict(acc='#D5DCEC', kicker='Eluna Air · 220 мм', tier='Базовая', h1='Лёгкий<br><em>старт.</em>',
   who='Для гостевой, детской или съёмной квартиры', price='125 000', old=None, disc=None,
   right='<span class="note">1800 × 2000 — 141 000 ₸</span>', hero='50% 50%', src='airv2', thumbs=['full', 'side', 'macro']),
 'balance': dict(acc='#9FC4FF', kicker='Eluna Balance · 230–250 мм', tier='Pro', h1='Поддержка<br><em>на каждый день.</em>',
   who='Для тех, кто спит на матрасе каждую ночь', price='220 000', old=None, disc=None,
   right='<span class="note">1800 × 2000 — 236 000 ₸</span>', hero='50% 45%', src='royal', thumbs=['full', 'side', 'macro']),
 'prime': dict(acc='#E3C98A', kicker='Eluna Prime · 280 мм', tier='Выбор ELUNA', h1='Выбирают<br><em>раз и надолго.</em>',
   who='Латекс и кокос с двух сторон', price='280 000', old='350 000', disc='Скидка 20 %',
   right='<span class="save">Экономия 70 000 ₸</span>', hero='50% 50%', src='balv2', thumbs=['full', 'side', 'macro']),
 'royal': dict(acc='#C9BCFF', kicker='Eluna Royal · 300 мм', tier='Флагман', h1='Всё лучшее ELUNA —<br><em>в одном матрасе.</em>',
   who='Собирается под ваш вес', price='1 240 000', old='1 380 000', disc='Скидка 10 %',
   right='<span class="save">Экономия 140 000 ₸</span>', hero='50% 50%', src='air', thumbs=['full', 'side', 'hand']),
}

INFO = {
 'air': ('Что внутри', [('Ортопена 20 мм', 'Мягкий верх.'), ('Армированные пружины', 'Держат форму.'),
         ('Кокос 10 мм', 'Одна сторона чуть жёстче.'), ('Две стороны', 'Зима и лето.')]),
 'balance': ('Что внутри', [('Два слоя кокоса', '20 и 10 мм.'), ('Армированные пружины', 'Надёжная опора.'),
         ('Усиленный каркас', 'Крепкие края.'), ('Ортопена 20 мм', 'Мягкий верх.')]),
 'prime': ('Что вы почувствуете', [('Лёгкий микромассаж', 'Латекс 20 мм с двух сторон.'),
         ('Спина ровно всю ночь', 'Кокос 20 мм держит опору.'), ('Не жарко', 'Чехол из хлопка ручной работы дышит.'),
         ('Партнёр не будит', 'Пружины в карманах, без скрипа.'), ('Зима и лето', 'Две стороны — тёплая и прохладная.'),
         ('Края не проседают', 'Еврокаркас, плотность 22.')]),
 'royal': ('Чем Royal лучше Prime', [('Memory-пена с гелем', 'Принимает форму тела, не греет.'),
         ('Латекс 30 мм', 'Мягче для плеч и бёдер.'), ('Пена Elax', 'Упругая, не проседает годами.'),
         ('Две жёсткости в одном', 'Своя половина каждому.'), ('Под вас', 'Любой размер и состав.'),
         ('Двойные пружины', 'Держат любой вес.')]),
}

FACTS = {
 'air': [('220 мм', 'высота'), ('2 стороны', 'зима / лето'), ('Мягкая', 'или средняя жёсткость')],
 'balance': [('230–250 мм', 'высота'), ('2 стороны', 'зима / лето'), ('Средняя', 'жёсткость')],
}

def card(k, c):
    deal = (f'<div class="deal"><span class="tag">{c["disc"]}</span><span class="was">было <s>{c["old"]} ₸</s></span></div>'
            if c['old'] else '')
    lbl, items = INFO[k]
    res = ''.join(f'<li><b>{a}</b><p>{b}</p></li>' for a, b in items)
    fa = ''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in FACTS.get(k, []))
    fa = f'<p class="lbl">В цифрах</p><ul class="facts">{fa}</ul>' if fa else ''
    th = ''.join(f'<div class="th" style="background-image:url({u(f"{c.get('src', k)}_{a}.jpg")})"></div>' for a in c['thumbs'])
    return f'''<div class="card" id="{k}" style="--acc:{c['acc']}">
  <div class="stars"></div><div class="moon"></div>
  <div class="logo"><img src="{u('mark.png')}" alt=""><span>ELUNA</span></div>
  <div class="ph"><div class="hero" style="background-image:url({u(c.get('src', k) + '_hero.jpg')});background-position:{c['hero']}"></div>
  <div class="ths">{th}</div></div>
  <div class="txt">
    <p class="kicker">{c['kicker']}<span>{c['tier']}</span></p>
    <h1>{c['h1']}</h1>
    <p class="who">{c['who']}</p>
    <p class="lbl">{lbl}</p><ul class="res">{res}</ul>{fa}
  <div class="price">
    {deal}
    <p class="new">{c['price']} ₸</p>
    <div class="row"><span class="sz">Цена за 1600 × 2000 мм</span>{c['right']}</div>
    <p class="wa">WhatsApp +7 707 955 08 08</p>
  </div>
  </div>
</div>'''

css = f'''
html,body{{margin:0;background:#000}}
.card{{position:relative;width:1080px;height:1920px;overflow:hidden;color:#EEF1F8;font-family:Inter,sans-serif;
  background:linear-gradient(180deg,#000 0%,#010208 30%,#030a2a 70%,#06113d 100%)}}
.stars{{position:absolute;inset:0;background:url({u('stars.png')}) 50% 0/auto 1920px repeat-x;opacity:.7}}
.moon{{position:absolute;right:-170px;top:-190px;width:520px;height:520px;background:url({u('moon.png')}) center/contain no-repeat;opacity:.9}}
.logo{{position:absolute;left:72px;top:200px;display:flex;align-items:center;gap:16px;font-family:Unbounded;font-weight:400;font-size:28px;letter-spacing:10px}}
.logo img{{width:46px;height:46px;object-fit:contain}}
.ph{{position:absolute;left:72px;top:290px;width:936px;height:500px;display:grid;grid-template-columns:624px 288px;gap:24px}}
.hero{{height:500px;border-radius:30px;background-size:cover;background-repeat:no-repeat;
  box-shadow:0 0 0 1px rgba(255,255,255,.10),0 40px 80px -30px rgba(0,0,0,.9)}}
.ths{{display:grid;grid-template-rows:repeat(3,1fr);gap:16px}}
.th{{height:auto;border-radius:22px;background-size:cover;background-position:center;box-shadow:0 0 0 1px rgba(255,255,255,.10)}}
.txt{{position:absolute;left:72px;right:72px;top:818px}}
.kicker{{margin:0;display:flex;justify-content:space-between;align-items:center;font-weight:500;font-size:25px;letter-spacing:6px;text-transform:uppercase;color:var(--acc)}}
.kicker span{{padding:8px 18px;border:1px solid var(--acc);border-radius:999px;font-size:19px;letter-spacing:4px;opacity:.85}}
h1{{margin:12px 0 0;font-family:Unbounded;font-weight:300;font-size:58px;line-height:1.08;letter-spacing:-1px}}
h1 em{{font-style:normal;color:var(--acc)}}
.who{{margin:12px 0 0;font-size:29px;color:#C9D0E2}}
.lbl{{margin:24px 0 0;font-weight:600;font-size:23px;letter-spacing:5px;text-transform:uppercase;color:var(--acc)}}
.res{{margin:10px 0 0;padding:0;list-style:none;display:grid;grid-template-columns:1fr 1fr;column-gap:40px}}
.res li{{padding:12px 0 13px;border-top:1px solid rgba(213,220,236,.18)}}
.res b{{display:block;font-family:Unbounded;font-weight:400;font-size:27px;line-height:1.2;color:#fff}}
.res p{{margin:5px 0 0;font-size:23px;line-height:1.28;color:#C2C9DB}}
.facts{{margin:10px 0 0;padding:16px 0 0;list-style:none;display:grid;grid-template-columns:repeat(3,1fr);gap:20px;border-top:1px solid rgba(213,220,236,.18)}}
.facts b{{display:block;font-family:Unbounded;font-weight:300;font-size:34px;line-height:1.05;color:var(--acc);white-space:nowrap}}
.facts span{{display:block;margin-top:6px;font-size:23px;color:#C2C9DB}}
.price{{margin-top:22px;padding-top:22px;border-top:1px solid rgba(213,220,236,.25)}}
.deal{{display:flex;align-items:center;gap:22px;margin-bottom:10px}}
.tag{{padding:9px 22px 10px;border-radius:999px;background:var(--acc);color:#06113d;font-family:Unbounded;font-weight:500;font-size:24px}}
.was{{font-size:26px;color:#AEB6CC}} .was s{{font-family:Unbounded;font-weight:300;font-size:32px;color:#F2EEE4;margin-left:8px;text-decoration-thickness:3px;text-decoration-color:#FF6B6B}}
.new{{margin:0;font-family:Unbounded;font-weight:300;font-size:92px;line-height:1.05;color:#fff;white-space:nowrap}}
.row{{display:flex;justify-content:space-between;align-items:baseline;margin-top:12px}}
.sz{{font-size:28px;font-weight:500;color:#fff}}
.note{{font-size:25px;color:#C2C9DB}} .save{{font-size:28px;font-weight:600;color:#9FE3BF}}
.wa{{margin:8px 0 0;font-size:25px;color:#AEB6CC}}
'''
html = f'''<!doctype html><html lang="ru"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Unbounded:wght@300;400;500&family=Inter:wght@400;500;600&display=swap">
<style>{css}</style></head><body>{''.join(card(k, c) for k, c in M.items())}</body></html>'''
OUT.write_text(html, encoding='utf-8'); print('ok', len(html) // 1024, 'KB')
