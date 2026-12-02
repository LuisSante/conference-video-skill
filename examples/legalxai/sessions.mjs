// LegalXAI (EuroVis 2027) — what the two demos record. Copy of the sessions used for legalxai_v2.mp4.
// LegalAnalytics (S08): process 5013050-64.2019.8.13.0079, Tema 1134.  LegalXplain (S10): process 0503423-20.2016.4.05.8100, Tema 852.
export default ({ cue, env }) => {
  const LA_CASE = env.LA_CASE ?? '5013050-64.2019.8.13.0079';
  const LX_CASE = env.LX_CASE ?? '0503423-20.2016.4.05.8100';
  const LA_URL = env.LA_URL ?? `http://localhost:5173/processo/${LA_CASE}/analise/`;
  const LX_URL = env.LX_URL ?? 'http://localhost:5175/';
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
      // the reader needs the PDF in its store, so open it from the home sample list before the take starts
      prepare: async (p) => { await p.locator(`text=${LX_CASE}`).first().click(); await p.waitForURL(/\/reader\//);
        await p.locator('[data-explanation-index]').first().waitFor({ timeout: 120000 }); },
      settle: 2500,
      scenes: () => {
        const TAG = (name, n = 0) => `div.text-xs.font-medium:text-is("${name}") >> nth=${n}`;
        const CARD0 = '[data-explanation-index="0"]', PEDIDO = '[data-explanation-index="22"]';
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
            [cue('S10', 'mark'), (p, h) => h.dragXY(...LX_BOX, 0.9)],
            [cue('S10', 'explanation') - 0.3, (p, h) => h.click('button:has-text("Explicar")')],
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
