// LegalXAI (EuroVis 2027) — what the two demos record. Copy of the sessions used for legalxai_v2.mp4.
// LegalAnalytics (S08): process 5013050-64.2019.8.13.0079, Tema 1134.  LegalXplain (S10): process 0503423-20.2016.4.05.8100, Tema 852.
export default ({ cue, env }) => {
  const LA_CASE = env.LA_CASE ?? '5013050-64.2019.8.13.0079';
  const LX_CASE = env.LX_CASE ?? '0503423-20.2016.4.05.8100';
  const LA_URL = env.LA_URL ?? `http://localhost:5173/processo/${LA_CASE}/analise/`;
  const LX_URL = env.LX_URL ?? 'http://localhost:5175/';
const LX_PARA = ['O acórdão contraria a Constituição', 'CF/88, art. 102, III'];   // paragraph boxed with Seleção (first and last line)
const LX_BOX = (env.LX_BOX ?? '580,636,1020,830').split(',').map(Number);   // box drawn over an untagged paragraph (Seleção)

  const apps = {
    la: { loginUrl: 'http://localhost:5173/acesso/',
      login: async (p, u, pw) => { await p.getByPlaceholder('Email').fill(u); await p.getByPlaceholder('Senha').fill(pw);
        await p.locator('input[value="Entrar"], button:has-text("Entrar")').first().click(); },
      loggedIn: () => document.cookie.includes('legalanalytics_auth=') },
    lx: { loginUrl: 'http://localhost:5175/auth/login',
      login: async (p, u, pw) => { await p.getByPlaceholder('Email').fill(u); await p.getByPlaceholder('Senha').fill(pw);
        await p.locator('button[type=submit]').click(); },
      loggedIn: () => JSON.parse(localStorage.getItem('authStore') ?? '{}')?.state?.isAuthenticated },
  };

  const sessions = {
    la: {
      url: LA_URL,
      css: '.h-screen,.min-h-screen{height:900px !important}',
      settle: 6500,
      scenes: () => [
        ['S08', [
          [cue('S08', 'ranks'), (p, h) => h.moveTo('.ThemeCards', 0.8)],
          [cue('S08', 'selected'), (p, h) => h.click('.ThemeCardContent:has-text("1134") >> text=Ver explicação')],
          [cue('S08', 'extracted'), (p, h) => h.mark('text', '#parag1')],
          [cue('S08', 'extracted') + 0.2, (p, h) => h.smooth('#parag6', 1.4, 0.35)],
          [cue('S08', 'shaded') - 0.3, (p, h) => h.smooth('#parag20', 1.1)],
          [cue('S08', 'shaded') + 0.6, (p, h) => h.moveTo('#parag20', 0.7)],
          [cue('S08', 'shaded') + 1.0, (p, h) => h.mark('shaded', '#parag20')],
          [cue('S08', 'how') - 0.3, (p, h) => h.smooth('#parag87', 1.2)],         // 86–88: three paragraphs with near-identical blue
          [cue('S08', 'how') + 1.1, (p, h) => h.mark('trio', '#parag86', '#parag88')],
          [cue('S08', 'hard'), (p, h) => h.moveTo('#parag86', 0.6)],
          [cue('S08', 'apart'), (p, h) => h.moveTo('#parag87', 0.5)],
          [cue('S08', 'weight'), (p, h) => h.moveTo('#parag88', 0.5)],
          [cue('S08', 'role'), (p, h) => h.moveXY(1000, 300, 0.8)],
        ]],
      ],
    },
    lx: {
      url: LX_URL,
      zoomMouseFix: '.cursor-crosshair',   // Seleção box drawer uses clientX - rect.left
      // the reader needs the PDF in its store, so open it from the home sample list before the take starts
      prepare: async (p) => { await p.locator(`text=${LX_CASE}`).first().click(); await p.waitForURL(/\/reader\//);
        await p.locator('[data-explanation-index]').first().waitFor({ timeout: 120000 }); },
      settle: 2500,
      scenes: () => {
        const TAG = (name, n = 0) => `div.text-xs.font-medium:text-is("${name}") >> nth=${n}`;
        const CARD0 = '[data-explanation-index="0"]', PEDIDO = '[data-explanation-index="22"]';
        // tags on the PDF margin (left of the page), so the one added by Selection can be found by difference
        let BEFORE = [], NEW = null;
        const tagBoxes = (p) => p.evaluate(() => { const out = [];          // one round trip: [name, nth among same-name tags, x, y] in window px
          for (const name of ['Fato', 'Argumento', 'Pedido']) [...document.querySelectorAll('div.text-xs.font-medium')].filter(e => e.textContent.trim() === name)
            .forEach((e, i) => { const r = e.getBoundingClientRect(); if (r.width && r.x < 1400 && r.y > 0 && r.y < 1800) out.push({ name, i, x: r.x, y: r.y }); });
          return out; });
        const newTag = async (p) => { const now = await tagBoxes(p);
          const t = now.find(a => !BEFORE.some(b => b.name === a.name && Math.abs(b.x - a.x) < 4 && Math.abs(b.y - a.y) < 4));
          return t && { tag: TAG(t.name, t.i), y: t.y }; };
        const nearestCard = async (p, y) => { await p.waitForTimeout(400); const k = await p.evaluate((y) => { let best = null;
          for (const e of document.querySelectorAll('[data-explanation-index]')) { const d = Math.abs(e.getBoundingClientRect().y - y); if (!best || d < best.d) best = { d, k: e.dataset.explanationIndex }; }
          return best?.k; }, y);
          return k != null && `[data-explanation-index="${k}"]`; };
        const PED = ['pedido', 'pedjidoo', 'pegidou', 'pedi', 'peg'];
        return [
          ['S10', [
            [cue('S10', 'original'), (p, h) => h.moveXY(800, 640, 0.9)],
            [cue('S10', 'selects'), (p, h) => h.scrollIntoView(TAG('Fato'), 'center')],
            [cue('S10', 'tags'), (p, h) => h.moveTo(TAG('Argumento'), 0.6)],
            [cue('S10', 'tags') + 0.7, (p, h) => h.mark('tags', TAG('Argumento'), TAG('Argumento', 1))],
            [cue('S10', ['fato', 'fahtoo', 'fart', 'far']), (p, h) => h.moveTo(TAG('Fato'), 0.5)],
            [cue('S10', ['argument', 'argoomentoo']), (p, h) => h.moveTo(TAG('Argumento', 1), 0.5)],
            [cue('S10', PED) - 0.6, (p, h) => h.scrollIntoView(PEDIDO, 'center')],
            [cue('S10', PED), (p, h) => h.moveTo(`${PEDIDO} >> text=Pedido`, 0.6)],
            [cue('S10', 'clicking'), (p, h) => h.click(TAG('Argumento'))],
            [cue('S10', 'short'), (p, h) => h.click(`${CARD0} >> text=... ver mais`)],
            [cue('S10', 'short') + 1.0, (p, h) => h.mark('card', CARD0)],
            [cue('S10', 'selection'), (p, h) => h.click('button:has-text("Seleção")')],
            [cue('S10', 'mark'), async (p, h) => {                                                       // one untagged paragraph, boxed from its own text lines
              const r = await p.evaluate(([a, z]) => { const sp = [...document.querySelectorAll('.textLayer span')];
                const i = sp.findIndex(s => s.textContent.startsWith(a)), j = sp.findIndex((s, k) => k >= i && s.textContent.includes(z));
                if (i < 0 || j < 0) return null; const q = sp.slice(i, j + 1).map(s => s.getBoundingClientRect());
                return [Math.min(...q.map(b => b.left)), Math.min(...q.map(b => b.top)), Math.max(...q.map(b => b.right)), Math.max(...q.map(b => b.bottom))]; }, LX_PARA);
              if (!r) { console.error('S10 paragraph not found, using LX_BOX'); return h.dragXY(...LX_BOX, 0.9); }
              const [l, t, rr, b] = r.map(v => v / 2);                                                  // window px -> 1600x900 layout
              console.error('S10 paragraph box', [l, t, rr, b].map(Math.round));
              await h.dragXY(l - 12, t - 7, rr + 12, b + 7, 1.3); }],                                   // padding: 12 px on the sides, 7 above and below
            [cue('S10', 'explanation') - 0.3, async (p, h) => { BEFORE = await tagBoxes(p); await h.click('button:has-text("Explicar")'); }],
            [cue('S10', 'reads'), (p, h) => h.moveXY(560, 700, 0.8)],                                     // wait near the selected paragraph
            [cue('S10', 'later'), async (p, h) => {                                              // the new tag of the selection
              await p.locator('text=Justificação solicitada com sucesso').first().waitFor({ timeout: 5000 }).catch(() => console.error('S10 justification toast not seen'));
              NEW = await newTag(p); if (!NEW) return console.error('S10 new tag not found');
              await h.click(NEW.tag); NEW.card = await nearestCard(p, NEW.y); console.error('S10 new tag', NEW.tag, NEW.card, new Date().toISOString().slice(17, 23)); }],
            [cue('S10', 'justified'), async (p, h) => { if (NEW?.card) await h.click(`${NEW.card} >> text=... ver mais`); }],
            [cue('S10', 'justified') + 0.9, async (p, h) => { if (NEW?.card) await h.mark('sel', NEW.card); }],
            [cue('S10', 'deep'), (p, h) => h.click('button:has-text("Leitura")')],
            [cue('S10', 'deep') + 0.9, (p, h) => h.click(`${CARD0} >> button:has-text("Aprofundar a análise")`)],
            [cue('S10', 'three'), (p, h) => h.moveTo(`${CARD0} >> text=Análise`, 0.7)],
            [cue('S10', 'three') + 0.8, (p, h) => h.mark('deep', CARD0)],
            [cue('S10', 'sources', 2), (p, h) => h.moveXY(1400, 520, 0.8)],
          ]],
        ];
      },
    },
  };
  return { apps, sessions };
};
