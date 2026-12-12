    const M = aw(0, 'Îi') - .06, HE = upto(aw(0, 'Îi'), 1.5), B = upto(aw(6, 'Nu'), 3.2);
    return { tag: 'ANALIZĂ TEHNICĂ · ANTIGELUL DISPARE', hookEnd: HE,
      hook: [{ t: .06, end: M, txt: 'MAI COMPLETEZI ANTIGEL', y: 1120, size: 86, sparks: true }, { t: aw(0, 'mergi') - .03, end: M, txt: 'MAI MERGI O SĂPTĂMÂNĂ', y: 1245, size: 86, col: YEL },
        { t: aw(0, 'Îi') - .03, end: HE, txt: '„ÎI E SETE”?', y: 1200, size: 150, col: RED, big: true }],
      booms: [{ t: aw(6, 'Nu') - .03, end: B, txt: 'NU DESCHIDE VASUL', y: 1120, size: 100, col: RED, big: true }, { t: aw(6, 'cât') - .03, end: B, txt: 'CÂT E FIERBINTE!', y: 1250, size: 104, col: YEL }],
      stages: [[aw(1, 'Dacă') - .05, 'CAUZA'], [aw(4, 'Completarea') - .05, 'RISCUL'], [aw(5, 'Ține') - .05, 'SIGURANȚA']],
      tags: { 1: { scade: 'r', cauza: 'y' }, 2: { exterior: 'c', interna: 'c' }, 4: { verificarea: 'g', grave: 'r' }, 5: { tine: 'y', minte: 'y' } },
      items: [ KIN(aw(1, 'cauza'), 'GĂSEȘTE CAUZA', { size: 118, y: 1180, dur: 1.1 }),
        LIST(aw(2, 'Poate'), 'CAUZE POSIBILE', [r(2, 'exterior', 'PIERDERE ÎN EXTERIOR'), r(2, 'internă', 'PROBLEMĂ INTERNĂ')], ew(2, 'internă') + .2),
        STAMP(aw(3, 'automat'), 'NU ÎNSEAMNĂ AUTOMAT'),
        STAMP(aw(4, 'grave'), 'PROBLEME GRAVE') ] };
