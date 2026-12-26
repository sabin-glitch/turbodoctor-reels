// „Turbină recondiționată: de ce schimbăm uleiul, filtrele și curățăm admisia” — videoclip explicativ pentru aplicația consilierilor (cererea 0d347f42, Piatra Neamț), 26.11.2026.
// Animația e compusă pe voce (tools/app_ulei_filtre/ulei.py): turbina și motorul din Blender, filtrul de ulei, filtrul de aer și traseul de admisie desenate.
// Compozitorul adaugă doar subtitrările (coborâte sub imagine, capTop) și cardul de final standard. Narator -> fundal fix (bgFix).
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => ({
  items: [],
  fx: [],
  bgFix: [[0, SEND]],
  capTop: 1570,
  tags: {
    0: { reconditionata: 'g', noua: 'g' }, 1: { motorul: 'c', acelasi: 'y' }, 2: { curatam: 'y', aceleasi: 'r', probleme: 'r', stricat: 'r' },
    3: { axul: 'c', suta: 'y', mii: 'y', rotatii: 'y', metalul: 'r' }, 4: { pelicula: 'y', ulei: 'y', subtire: 'c' }, 5: { uleiul: 'y', singurul: 'g' },
    6: { cedeaza: 'r', funingine: 'r', particule: 'r', metal: 'r' }, 7: { baia: 'c', canalele: 'c' }, 8: { vechi: 'r', particulele: 'r', lagarele: 'c', zgarie: 'r' },
    9: { filtrul: 'c', adunat: 'y' }, 10: { incarcat: 'r', nimic: 'r', nefiltrat: 'r' }, 11: { uleiul: 'y', filtrul: 'c', impreuna: 'g', turbina: 'g' },
    12: { compresorului: 'c', aerul: 'c' }, 13: { vechi: 'r', praful: 'r', toceste: 'r', paletele: 'c' }, 14: { infundat: 'r', gol: 'r', ulei: 'y', admisie: 'c' },
    15: { ulei: 'y', metal: 'r', admisie: 'c' }, 16: { furtunuri: 'c', intercooler: 'c' }, 17: { scoatem: 'y', accelerare: 'y', motor: 'r' },
    18: { arde: 'r', necontrolat: 'r', metalul: 'r', supapele: 'c', pistoanele: 'c' }, 19: { fara: 'r', pierdeti: 'r', turbina: 'c', motorul: 'r' },
    20: { conditiile: 'g' }, 21: { uleiul: 'y', filtrul: 'c', aer: 'c', verificam: 'g', curatam: 'g', admisia: 'c' }, 22: { plus: 'y', parte: 'g', reparatie: 'g' },
  },
});
