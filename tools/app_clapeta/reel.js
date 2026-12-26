// „Clapeta de evacuare: ce rol are și de ce se înlocuiește când se blochează” — videoclip explicativ pentru aplicația consilierilor (cererea 36dac8f8), 24.12.2026.
// Animația e compusă pe voce (tools/app_clapeta/clapeta.py): motorul, turbina, filtrul de particule și clapeta din Blender, restul desenat.
// Compozitorul adaugă doar subtitrările (coborâte sub imagine, capTop) și cardul de final standard. Narator -> fundal fix (bgFix).
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => ({
  items: [],
  fx: [],
  bgFix: [[0, SEND]],
  capTop: 1570,
  tags: {
    0: { merge: 'g', niciun: 'y', martor: 'y', eroare: 'r', clapeta: 'y', evacuare: 'y' }, 1: { putini: 'y' }, 2: { ce: 'c', nu: 'y', anunta: 'y', lasati: 'r' },
    3: { clapeta: 'y', evacuare: 'y', disc: 'c', filtrul: 'c', particule: 'c' }, 4: { motor: 'c', electric: 'c', calculatorul: 'c' }, 5: { deschisa: 'g', liber: 'g', inchide: 'y', partial: 'y', franate: 'y' },
    6: { zgomotul: 'r', poluare: 'g' }, 7: { diesel: 'c', inapoi: 'y', admisie: 'y' }, 8: { nu: 'y', ard: 'y', tempereaza: 'g', scad: 'g', oxizii: 'r', azot: 'r', nocivi: 'r' },
    9: { dupa: 'y', filtrul: 'c', particule: 'c', curate: 'g' }, 10: { nu: 'r', singure: 'y' }, 11: { inchide: 'y', putin: 'y', presiune: 'y', admisie: 'g' }, 12: { calculatorul: 'c', tot: 'y', timpul: 'y' },
    13: { compara: 'y', cere: 'c', reala: 'y' }, 14: { nu: 'r', potrivesc: 'r', eroare: 'r' }, 15: { martorul: 'y', repeta: 'y', confirma: 'r' }, 16: { diagnoza: 'g', inaintea: 'y', bordului: 'y', avertisment: 'y' },
    17: { deschis: 'r', normal: 'g' }, 18: { nu: 'r', fierbinte: 'r', oxizii: 'r', azot: 'r', cresc: 'r' }, 19: { calculatorul: 'c', recircularea: 'y', nu: 'r' }, 20: { martorul: 'y', limita: 'r', puterea: 'r', inspectia: 'y', tehnica: 'y' },
    21: { inchis: 'r', grav: 'r', nu: 'r' }, 22: { presiunea: 'r', temperatura: 'r', greu: 'r', mult: 'r' }, 23: { filtrul: 'c', particule: 'c', repede: 'r', prost: 'r' }, 24: { turbina: 'c', presiuni: 'r', uzeaza: 'r' },
    25: { fierbinti: 'r', funingine: 'r', condens: 'c' }, 26: { axul: 'y', intepeneste: 'r', cedeaza: 'r' }, 27: { singura: 'y', piesa: 'y', inlocuirea: 'g' }, 28: { nu: 'r', singura: 'y', deschisa: 'r', inchisa: 'r' },
    29: { doar: 'y', eroare: 'y', protejati: 'g', filtrul: 'g', particule: 'g', turbina: 'g', motorul: 'g' },
  },
});
