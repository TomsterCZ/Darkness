# Předlohy pro izometrický sklep

Všechny rozměry jsou ve **2×** (hra je kreslí v polovině). Každý obrázek je PNG s průhledným pozadím.

## Mřížka
- Políčko je kosočtverec **136 × 68 px** (poměr 2 : 1).
- Zdi jsou **nízké** (zídka zhruba po pás): výška **64 px**.
- Postava je vysoká zhruba **144 px**.
- **Úchyt** (modrý křížek) je u všech obrázků stejný: spodní, přední roh políčka, dole uprostřed obrázku.
  Hra obrázek postaví tak, aby úchyt seděl na roh políčka, takže kreslit se musí přesně do předlohy.

## Soubory
| Soubor | Plátno | Co do něj patří |
|---|---|---|
| `floor_136x68.png` | 136 × 68 | dlaždice podlahy (2–4 varianty) |
| `seal_136x68.png` | 136 × 68 | dlaždice s pečetí; symbol uvnitř žluté čáry; zhasnutá + rozsvícená |
| `wall_136x132.png` | 136 × 132 | blok zídky na jedno políčko (2–3 varianty: hladká, mech, praskliny) |
| `door_sw_136x132.png`, `door_se_136x132.png` | 136 × 132 | blok zídky s dveřmi na levé / pravé přední stěně; zavřené + otevřené |
| `crate_136x132.png` | 136 × 132 | bedna, menší než políčko (12 % odsazení z každé strany, výška 46 px); volitelně varianta „na pečeti“ |
| `hero_frame_136x220.png` | 136 × 220 | jeden snímek postavy; nohy na modrém úchytu (střed políčka), výška po zelenou čáru |

## Pravidla, aby překrývání sedělo
1. Každá věc, která stojí (zeď, bedna, dveře, postava), je **samostatný obrázek na jedno políčko**. Nic se nemaluje do společného pozadí.
2. Nic nesmí přesahovat šířku 136 px svého plátna ani nad horní hranu vlastního bloku (kromě postavy).
3. Sousední bloky zdi na sebe musí navazovat beze švu: stejná výška, stejná horní hrana, stejná barva spár na hranách.
4. Světlo vždy zleva shora. Levá stěna světlejší, pravá tmavší (jako v předloze). Stín jen uvnitř vlastního políčka.
5. Ozdoby (pochodeň, pavučina, mech) jako průhledný překryv **jednoho** bloku, ne přes víc políček.

## Postava
Potřebuje chůzi ve **4 šikmých směrech** (dolů vpravo, dolů vlevo, nahoru vpravo, nahoru vlevo), klid v každém směru
a ideálně pózu tlačení. Snímky ve stejném plátně 136 × 220 se stejným úchytem.

`templates_sheet.png` ukazuje všechny předlohy a jak se skládají dohromady.
Předlohy generuje `tools/make_templates.py`.
