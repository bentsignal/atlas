# Wikidata conflict review · 18 December 2026

Local review copy. The [published data](../public/data/conflicts.json) uses Wikidata through 1945, with reviewed English Wikipedia facts before 1800, and UCDP from 1946. The COW comparison used a separate temporary build. Only counts are shown for that build. Do not publish the local comparison without permission.

[Extension to 1000](#extension-to-1000) · [Min cross-check](#min-cross-check) · [Included wars](#included-wars) · [Annual checks](#annual-checks) · [Supplemental participants](#supplemental-participants) · [Exclusions](#exclusions) · [Participant drops](#participant-drops)

## Early war coverage audit

The [checklist](chronoglobe_pipeline/wikidata_checklist.csv) has 429 war or series entries and 17 additional rows for folded components. Against commit `78e830e`, 151 entries were present directly or through another war, 167 gained mapped participation and 111 remain unselected as distinct wars. Of the 167, 160 were missing and seven had partial coverage through other campaigns. Every fix adds at least one conflict, polygon and year combination. A fix can cover only one side or part of a war. A missing umbrella can have several mapped campaigns.

### Scope and review

1. Check the English Wikipedia lists for [1000–1499](https://en.wikipedia.org/w/index.php?oldid=1392106136) and [1500–1799](https://en.wikipedia.org/w/index.php?oldid=1382955639). Screen linked names, aliases and belligerents against the largest historical keys. Include all 33 entries overlapping the period on the [death-toll list](https://en.wikipedia.org/w/index.php?oldid=1390831904). These exceed 10,000 reported deaths. The counts are a selection aid only. No early candidate in the cached Wikidata selection has P1120 at that threshold.
2. Rank `entity ?? id` by its maximum `areaKm2` over 1000–1799 in `cliopatria-early.geojson`. Use the largest 30 across the period, counting each key once. Check direct P710 matches against the active state mapping in each year too. These checks yield 279 chronology entries and 96 additional P710 entries. Another 21 campaign checks cover regional examples and gaps in the large series. The lists overlap, so each war has one checklist origin. Individual battles and sieges are outside the general screen, with a few reviewed operations to represent distinct campaigns. Inconsistent names, redirects, unlinked parties and incomplete lists limit recall.
3. Match the war QID through the article sitelink. Use the original candidate, exclusions and parent assignments to identify the cause. Of the repairs, 66 had no P710, 45 lacked two mapped states, 44 lacked a start or end, seven fell outside the class filter, four were series and one had an explicit exclusion. The 111 outstanding items include 24 with missing dates, 22 review exclusions, 19 without P710, 18 series, 13 without two mapped parties, ten without a distinct identified war QID, three outside the class filter and two without an English sitelink. The note records the reason for withholding or restricting each claim.
4. Use the [state table](chronoglobe_pipeline/wikidata_states.csv) and [decisions](chronoglobe_pipeline/wikidata_wars.csv) first. The [curated table](chronoglobe_pipeline/wikidata_curated.csv) supplies 342 intervals for 128 wars. The article URLs identify the date and belligerent sources. See [selection and grading](README.md#reviewing-missing-early-wars). The checklist dates describe the reviewed item, sometimes clipped to the candidate range. Individual campaign intervals and polygon lifetimes determine what appears.

The 30 keys in rank order, omitting the `hb:` prefix, are
`mongol-empire`, `russia`, `yuan-china`, `china`, `spanish-overseas-territories`,
`portuguese-overseas-territories`, `ming-china`, `timurid-empire`, `northern-yuan`, `golden-horde`,
`khanate-of-sibir`, `ottoman-empire`, `great-seljuk-empire`, `khwarazm`, `four-oirats`,
`ilkhanate`, `mughal-empire`, `dzungar-khanate`, `afsharid-persia`, `kimek-kipchak-confederation`,
`ghaznavid-empire`, `safavid-dynasty`, `song`, `khalkha-mongols`, `kazakh-khanate`,
`tumed`, `qara-khitai`, `white-horde`, `later-jin-dynasty` and `chagatai-khanate`.
This ranks map units. It can count a successor separately or combine unrelated overseas possessions. Spanish and Portuguese imperial participation uses the reviewed metropole keys.

### Comparison with the baseline

Run `uv run python compare_wars.py path/to/baseline.json` from `pipeline` with a copy of `public/data/conflicts.json` from `78e830e`. The [comparison](compare_wars.py) uses the same Wikidata cache as the build. Run `uv run python -m unittest test_wikidata` for the offline validation and grading checks.

The build covers 451 wars and 723 of 800 years before 1800. The first year is 1000. The 7,714 participation-years include 292 uncertain (3.8%), 5,126 estimates (66.5%) and 2,296 documented (29.8%). The 1,643 additions include 229 uncertain (13.9%), 1,029 estimates (62.6%) and 385 documented (23.4%). Another 111 existing estimates gained dated evidence. The map gains 1,139 previously unrecorded polygon-years.

Each addition counts one war, mapped polygon and year. Assign the whole war to one principal theater, including participating states based elsewhere. These are additions before subtracting corrections. The bins use calendar hundreds.

| Years | Europe | East Asia | West Asia | South Asia | Southeast Asia | Central Asia | Africa | Americas | Added |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1000–1099 | 5 | 0 | 3 | 5 | 0 | 0 | 0 | 0 | 13 |
| 1100–1199 | 0 | 45 | 41 | 0 | 0 | 0 | 0 | 0 | 86 |
| 1200–1299 | 37 | 164 | 43 | 0 | 26 | 0 | 18 | 0 | 288 |
| 1300–1399 | 20 | 35 | 21 | 12 | 4 | 0 | 0 | 0 | 92 |
| 1400–1499 | 49 | 12 | 12 | 2 | 21 | 2 | 0 | 7 | 105 |
| 1500–1599 | 175 | 24 | 36 | 34 | 27 | 10 | 19 | 14 | 339 |
| 1600–1699 | 196 | 130 | 27 | 54 | 28 | 28 | 1 | 8 | 472 |
| 1700–1799 | 129 | 8 | 25 | 32 | 15 | 17 | 15 | 7 | 248 |
| Total | 611 | 418 | 208 | 139 | 121 | 57 | 53 | 36 | 1,643 |

Resolve indices to names and use the new parent in overlapping years before comparing the early records. Eight former rows merge when phases share a parent and polygon. Restrict Spain in the Irish Nine Years’ War to the [Kinsale expedition](https://en.wikipedia.org/wiki/Siege_of_Kinsale), removing nine inferred years. The net gain over 6,088 records is 1,626. For 1800–2024 compare the multiset of year, polygon, full conflict metadata including name and both endpoints, level and grade. All 6,031 entries and both continuity maps match exactly.

### Checks and limits

- [Ming–Qing transition](https://en.wikipedia.org/wiki/Transition_from_Ming_to_Qing) has a circa date. In 1640 Ming also appears in the [peasant rebellions](https://en.wikipedia.org/wiki/Late_Ming_peasant_rebellions). The Later Jin polygon represents the Qing court from 1636 until Cliopatria switches keys in 1645. The [Imjin War](https://en.wikipedia.org/wiki/Imjin_War) includes the earlier invasion and continuing Japanese and Joseon participation. Limit Ming expeditions to 1592–93 and 1597–98.
- The [Song conquest](https://en.wikipedia.org/wiki/Mongol_conquest_of_the_Song_dynasty) leaves gaps between campaign phases. Song disappears after 1278. Yuan uses the combined Mongol key through 1293. A combined polygon cannot identify which forces fought. The Maratha key is absent in 1691–1717 during part of the [Deccan fighting](https://en.wikipedia.org/wiki/Deccan_wars).
- The [Saadi expedition](https://en.wikipedia.org/wiki/Moroccan_invasion_of_the_Songhai_Empire) includes Songhai through Tondibi and Mali at Djenné in 1599. The Aztec conquest was present. The [Inca conquest](https://en.wikipedia.org/wiki/Spanish_conquest_of_the_Inca_Empire) includes Spanish campaigns without treating the entire occupation as continuous fighting. The last expedition lacks a separate Inca polygon.
- Keep the Dutch truce, the breaks between French religious wars and the gaps between Mongol invasions. The 1795 Miao rebellion is reviewed only through 1799. The earlier Haitian uprising and the later Qing intervention in Nepal remain gaps. A missing row means no selected record.

## Extension to 1000

This section records the initial extension at `78e830e`. The coverage audit above supersedes its counts and the earlier decision to omit both Dutch revolt labels.

The 18 December build includes 298 wars with participation before 1800, covering 680 of 800 years. The first mapped record is in 1006. Of these wars 294 are new. Four existing entries gained earlier years — the Vietnamese civil war, White Lotus Rebellion, Quasi-War and War of the Second Coalition. All 6,031 annual participation records from 1800 onward match the previous build after resolving renumbered conflicts and clipping start dates at 1800.

Each participation-year counts one conflict and one mapped border entity in one year. The 6,088 early records include 63 uncertain, 4,225 estimated and 1,800 documented entries. Of the three early wars spanning more than 30 inclusive years, matching dated events cover 4 years of the First War of Scottish Independence, 1 of the Lancastrian War and 31 of the Thirty Years' War. The reviewed campaign dates below supplement that evidence.

| Period | Participation-years | Uncertain | Estimate | Documented |
|---|---:|---:|---:|---:|
| 1000–1099 | 165 | 0.0% | 84.2% | 15.8% |
| 1100–1199 | 272 | 0.0% | 88.6% | 11.4% |
| 1200–1299 | 477 | 0.8% | 85.3% | 13.8% |
| 1300–1399 | 829 | 0.0% | 83.6% | 16.4% |
| 1400–1499 | 975 | 2.4% | 75.4% | 22.3% |
| 1500–1599 | 945 | 0.6% | 71.9% | 27.5% |
| 1600–1699 | 1,458 | 0.0% | 54.4% | 45.6% |
| 1700–1799 | 967 | 3.1% | 55.6% | 41.3% |

The 15 largest wars by distinct pre-1800 border keys, with ties broken by participation-years, follow. Key changes within a war can count a continuing state twice here. For example the Spanish succession spans the change from England to Great Britain. Unmapped participants do not count.

| War | Mapped participants | Participation-years |
|---|---:|---:|
| Second Crusade | 15 | 45 |
| Thirty Years' War | 14 | 279 |
| Seven Years' War | 14 | 86 |
| Long War (1593–1606) | 13 | 178 |
| War of the Spanish Succession | 11 | 125 |
| Second Northern War | 11 | 66 |
| War of the Second Coalition | 11 | 20 |
| Great Northern War | 10 | 112 |
| Edwardian War | 9 | 176 |
| First Crusade | 9 | 33 |
| War of the Lombards | 8 | 120 |
| Hungarian–Ottoman War (1389–1396) | 8 | 62 |
| Ottoman–Safavid War (1578–1590) | 8 | 44 |
| War of the League of Cognac | 8 | 40 |
| Great Turkish War | 7 | 103 |

The [state table](chronoglobe_pipeline/wikidata_states.csv) has 364 early intervals for 288 participant QIDs on 238 Cliopatria keys. All 52,731 assignments match an active polygon. The intervals describe when a mapping is usable. Participation still requires a named party and a selected conflict.

- Keep England on the Angevin key only while Cliopatria combines the crown and its continental possessions. Great Britain changes from the English key to the UK key in 1709. Count the Iberian Union, Jagiellonian realms and Kalmar Union once each when multiple parties share their polygon. A colored union cannot identify which constituent fought.
- Do not extend the Holy Roman Empire over separately drawn estates or use its small Bohemian remnant for the whole empire in 1619–1621. Omit British America (Q258532) because the British colonies polygon includes unrelated territories. Drop the Danish colonial empire alias (Q302132), whose only candidate is the excluded American Indian Wars series. Add the separately drawn Tây Sơn dynasty for the earlier years of the reviewed Vietnamese civil war.
- Apply the [war decisions](chronoglobe_pipeline/wikidata_wars.csv) before folding components. The [Hundred Years' War](https://royalarmouries.org/objects-and-stories/stories/the-hundred-years-war-1337-1453) is represented by eligible phases. Omit both overlapping labels for the [Dutch Revolt](https://www.encyclopedia.com/history/encyclopedias-almanacs-transcripts-and-maps/dutch-revolt-1568-1648), including its twelve-year truce. No separately dated phase passes the state or death threshold here. Keep the North American campaign in 1754–1755 and merge it into the Seven Years' War from 1756.
- The [participation table](chronoglobe_pipeline/wikidata_participation.csv) removes the truce after 1323 from the [Scottish war](https://www.scottisharchivesforschools.org/WarsOfIndependence/Unit10FordunsChronicle.asp) and the Tours truce from the [Lancastrian phase](https://www.history.org.uk/files/download/19506/1512745789/Hundred_Years_War_Sources_14151453.pdf). It limits [Scottish armies in France](https://info.scot/library/history/events/scots-in-france) to 1419–1424. The [Thirty Years' War](https://www.worldhistory.org/Thirty_Years%2527_War/) distinguishes Danish, Swedish and direct French interventions. Smolensk and the Portuguese Restoration remain independent wars.
- Other checks include [Song intervention against Jin](https://en.wikipedia.org/wiki/Jin%E2%80%93Song_wars#Mongol%E2%80%93Song_alliance), [the Long Turkish War](https://en.wikipedia.org/wiki/Long_Turkish_War), [Russian expeditions in the Great Turkish War](https://en.wikipedia.org/wiki/Great_Turkish_War), [the Great Northern War](https://en.wikipedia.org/wiki/Great_Northern_War), [Spanish succession](https://www.nam.ac.uk/explore/spanish-succession), [the Seven Years' War](https://www.nam.ac.uk/explore/seven-years-war) and [foreign entry into the American Revolution](https://www.armyupress.army.mil/Portals/7/military-review/Archives/English/Online-Exclusive/2025/First-Alliances/First-Alliances-UA.pdf). At the 1800 boundary see [Vietnam](https://www.ebsco.com/research-starters/history/vietnamese-civil-wars/), [White Lotus](https://onlinelibrary.wiley.com/doi/abs/10.1002/9781444338232.wbeow693) and [the Second Coalition](https://tile.loc.gov/storage-services/service/gdc/gdclccn/a2/20/01/00/7/a22001007/a22001007.pdf).

The [Portuguese expedition in Ethiopia](https://imaginariusbellica-remilitari.fcsh.unl.pt/blog.aspx?cid=114&lang=pt&pid=66) belongs with the Ethiopian–Adal War. Do not count those local parties again across the entire Indian Ocean conflict. Other campaign checks include [French operations off Crete](https://v2.ims.forth.gr/el/download?url=uploads%2Fpubs%2F978-960-524-691-4.pdf#page=132), [the relief of Candia](https://history.stjohn.org.au/wp-content/uploads/2020/10/SJH_2019_vol19.pdf#page=31), [the Spanish role in 1769](https://en.wikipedia.org/wiki/Apostate_War) and [Byzantine financing of the Sicilian Vespers](https://cristoraul.org/english/readinghall/THIRDMILLENNIUMLIBRARY/MEDIEVAL-HISTORY/PDF/AHistoryOfTheCrusades14th15thC.pdf#page=71).

Coverage depends heavily on dated Wikidata statements, English article links and separately drawn states. Missing years cannot establish peace. Without a reviewed date or matching event, a span only supports an estimate, or an uncertain claim if flagged. Few uncertainty flags can also reflect sparse source annotations. In particular the [breakup of Georgia](https://iverieli.nplg.gov.ge/bitstream/1234/529030/1/Pro_Georgia_2016_N26.pdf#page=118) has no matching dated combat events in this query. The Georgian civil war's P580 starts in 1462 while its English label says 1463. Limit the unified kingdom to the [documented defeats of George VIII](https://georgianencyclopedia.ge/en/pdf-export/22938#page=1) in 1463 and 1465.

## Original 1800–1945 review

The tables below record the 17 December build before the early extension.

The combined query returned 1,136 unique candidates. Of those, 237 appear as separate wars and 899 were excluded or merged. The 694 items overlapping 1800–1899 include 51 also found by the 1900–1945 query. Every year through 1945 has at least one mapped participant. The published file contains 749 conflicts through 2024.

## Extension to 1800

The extension adds 171 distinct wars. Counts use the first mapped year, including wars in progress at the 1800 boundary. They exclude six existing entries that gained earlier years — the Caste War of Yucatán, Aceh War, Boxer Rebellion, Philippine–American War, Second Boer War and Thousand Days’ War.

| Decade | 1800s | 1810s | 1820s | 1830s | 1840s | 1850s | 1860s | 1870s | 1880s | 1890s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Added | 14 | 9 | 18 | 18 | 15 | 20 | 20 | 21 | 11 | 25 |

After resolving indices, the only changes in 1900–2024 are GW 563 and 564 in the Second Boer War in 1900 and 1901. CShapes still shows the South African Republic and Orange Free State then. July 1902 shows colonies. The 1946–2024 records and the GW-to-ISO3 join are unchanged.

### Border and participation decisions

- [State QIDs](chronoglobe_pipeline/wikidata_states.csv) use a GW code for continuing units, with [57 one-to-one links](chronoglobe_pipeline/cliopatria_gw.csv) to Cliopatria. Other early polities use their own `hb:` keys. For example, Q214102 maps to `hb:united-states` via GW 2, while Q81931 maps only to `hb:confederate-states`. The [reviewed spells](chronoglobe_pipeline/wikidata_participation.csv) also cover government armies and component campaigns when P710 is sparse.
- Use Cliopatria’s inclusive annual polygons through 1885. They lack exact July dates. Use CShapes on July 1 from 1886. A party can fight during the year and have no separate polygon at the snapshot. No substitution by location, controller or modern successor. The map and counts describe recorded participation, with large gaps in civil and colonial coverage.
- Cliopatria groups most of Prussia with the German Confederation in 1848–49, 1864 and 1866. Map Q38872 to that composite, which overstates the precision of the territory involved. Use the North German Confederation in 1870 and German Empire in 1871. Earlier Prussia is shown only where independently drawn. It has no separate polygon for 1812–13.
- The Napoleonic parent covers [coalitions III–VII](https://www.napoleon-empire.org/en/coalitions.php), including the Hundred Days, and the Peninsular, Russian and related campaigns. Participants can switch sides. The Second Coalition precedes it. The War of 1812 remains distinct. Spanish American independence uses a second reviewed parent, with campaign dates for the different republics. No continuous fighting is implied between the last campaigns and the 1829 expedition.
- The Third Italian War joins the Austro-Prussian War. Montenegro’s separate entry covers 1876, then its fighting joins the Russo-Turkish War. The Spanish–American War includes fighting beyond Cuba, and the Platine War continued beyond Uruguay’s civil war. Both retain separate entries despite P361. The [Crimean War](https://www.nam.ac.uk/explore/crimean-war) has staggered entry dates. For the Mahdist War, include [Egyptian frontier troops](https://collection.nam.ac.uk/detail.php?acc=1979-07-111-6). Exclude Indian support personnel from the [Boer War](https://www.nam.ac.uk/explore/boer-war). The [1899 Samoa intervention](https://npgallery.nps.gov/pdfhost/docs/NRHP/Text/90000854.pdf#page=14) counts Britain and the US.
- Before 1900, 187 distinct actor QIDs lack a reviewed state mapping, including individuals, alliances, forces and alternate labels. Examples include the First Philippine Republic, Mahdist Sudan, Circassia, Dahomey and the Indigenous nations in the War of 1812. Another 32 reviewed QIDs lack an active polygon in at least one requested year. These include Canada in 1885, the Transvaal during the First Boer War, Paraguay in 1870, Hanover and Saxony in 1866, and Taiping before 1853. See [every dropped interval](#participant-drops). Canada’s 1885 North-West Rebellion has no other mapped participant.

## Min cross-check

[Eric Min, Interstate War Battle Dataset v1](https://doi.org/10.7910/DVN/KLQFAP) ([TSV](https://dataverse.harvard.edu/api/access/datafile/4435240), CC0) was cached as `data/raw/min-battles-v1.tsv` for review only. Group the 365 rows starting in 1823–1899 by `iwdNum`, check the named sides and compare battle years against each side’s displayed years. The years column includes battle end years. It gives neither continuous participation nor annual intensity.

Of 29 groups, 27 have corresponding wars, one has only a partial match (21) and one is excluded (6). Some matches still have year or participant differences. The subsequent [certainty step](README.md#war-participation-certainty) uses named sides and battle years solely to corroborate existing participation.

| ID | Min war | Battle years | Wikidata item | Review |
|---:|---|---|---|---|
| 1 | Franco-Spanish | 1823 | [Royalist War](https://www.wikidata.org/wiki/Q5887690) | Spain in both years. France only in 1823, including [Trocadero](https://www.wikidata.org/wiki/Q104541845). |
| 2 | First Russo-Turkish | 1828–1829 | [Ninth Russo-Turkish War](https://www.wikidata.org/wiki/Q287942) | Russia and the Ottoman Empire. Ordinal in the title differs. |
| 3 | Mexican-American | 1846–1848 | [Mexican-American War](https://www.wikidata.org/wiki/Q6683) | US and Mexico. California Republic only in 1846. |
| 4 | Austro-Sardinian | 1848–1849 | [First Italian War of Independence](https://www.wikidata.org/wiki/Q920894) | Austria and Sardinia. Other Italian allies only in 1848. |
| 5 | First Schleswig-Holstein | 1848–1850 | [First Schleswig War](https://www.wikidata.org/wiki/Q685683) | Denmark and Holstein. Prussian forces in 1848–49. Min also labels the Schleswig-Holstein side Prussian after the 1850 peace. |
| 6 | Roman Republic | 1849 | — | Excluded. No dated war item in the selection. The Papal States polygon cannot identify the Roman Republic that France and the Two Sicilies fought. |
| 7 | La Plata | 1851–1852 | [Platine War](https://www.wikidata.org/wiki/Q3042457) | Argentina and Brazil. Uruguay also appears. |
| 8 | Crimean | 1853–1855 | [Crimean War](https://www.wikidata.org/wiki/Q254106) | Russia versus Min’s composite Allies. Ottoman and Egyptian forces from 1853, Britain and France from 1854, Sardinia from 1855. |
| 9 | Anglo-Persian | 1856–1857 | [Anglo-Persian War](https://www.wikidata.org/wiki/Q617772) | Britain and Persia. Company forces also appear. |
| 10 | Italian Unification | 1859 | [Second Italian War of Independence](https://www.wikidata.org/wiki/Q540978) | Austria against France and Sardinia. |
| 11 | First Spanish-Moroccan | 1860 | [Hispano-Moroccan War](https://www.wikidata.org/wiki/Q1540737) | Spain and Morocco. War began in 1859. |
| 12 | Italian-Roman | 1860 | [Piedmontese invasion of the Papal States](https://www.wikidata.org/wiki/Q140467876) | Papal States and Sardinia. |
| 13 | Neapolitan | 1860–1861 | [Expedition of the Thousand](https://www.wikidata.org/wiki/Q228284) | Sardinia and Two Sicilies in 1860. Both polygons end before the 1861 snapshot, even though the sieges continued. |
| 14 | Franco-Mexican | 1862–1867 | [Second French intervention in Mexico](https://www.wikidata.org/wiki/Q952881) | France and Mexico. Wikidata dates the intervention from 1861. |
| 15 | Ecuadorian-Colombian | 1862–1863 | [Ecuadorian–Colombian War](https://www.wikidata.org/wiki/Q3118971) | Colombia and Ecuador in 1863. [Tulcán](https://en.wikipedia.org/wiki/Ecuadorian%E2%80%93Colombian_War) in 1862 precedes the dated item. |
| 16 | Second Schleswig-Holstein | 1864 | [Second Schleswig War](https://www.wikidata.org/wiki/Q154981) | Denmark against Austria and Prussia. |
| 17 | Lopez | 1864–1870 | [Paraguayan War](https://www.wikidata.org/wiki/Q58947) | Brazil and Paraguay from 1864. Argentina joins in 1865 despite Min’s grouped label. No Paraguay polygon for the March 1870 final battle. |
| 18 | Naval War | 1865–1866 | [Chincha Islands War](https://www.wikidata.org/wiki/Q742813) | Spain and Peru from 1864. Chile joins in 1865, Ecuador and Bolivia in 1866. |
| 19 | Seven Weeks | 1866 | [Austro-Prussian War](https://www.wikidata.org/wiki/Q153650) | Austria and Prussia. Italian front folded in. No separate Hanover or Saxony polygon in 1866. |
| 20 | Franco-Prussian | 1870–1871 | [Franco-Prussian War](https://www.wikidata.org/wiki/Q46083) | France against the North German Confederation and southern allies, then the German Empire. |
| 21 | First Central American | 1871, 1876 | [Honduran-Salvadoran War of 1871](https://www.wikidata.org/wiki/Q124255535) | Partial. Honduras and El Salvador in 1871. No eligible dated item for [the 1876 interventions](https://www.gutenberg.org/files/62657/62657-h/62657-h.htm) involving Guatemala. No continuous 1871–76 war inferred. |
| 22 | Second Russo-Turkish | 1877–1878 | [Tenth Russo-Turkish War](https://www.wikidata.org/wiki/Q174205) | Russia and the Ottoman Empire. Romanian and second Serbian campaigns folded in. |
| 23 | War of the Pacific | 1879–1883 | [War of the Pacific](https://www.wikidata.org/wiki/Q152004) | Chile against Peru and Bolivia. Bolivia’s field army through 1880, Peru through 1883. Chile through the 1884 truce. |
| 24 | Conquest of Egypt | 1882 | [Anglo-Egyptian War](https://www.wikidata.org/wiki/Q616939) | Britain and Egypt. Indian Army expedition also mapped. |
| 25 | Sino-French | 1883–1885 | [Sino-French War](https://www.wikidata.org/wiki/Q706183) | France and Qing China in 1884–85. The 1883 Tonkin fighting precedes [the war item](https://www.wikidata.org/wiki/Q706183). |
| 26 | Second Central American | 1885 | [Barrios' War of Reunification](https://www.wikidata.org/wiki/Q5918797) | Guatemala and El Salvador. Honduras also appears. |
| 27 | First Sino-Japanese | 1885, 1894–1895 | [First Sino-Japanese War](https://www.wikidata.org/wiki/Q178687) | Qing China and Japan in 1894–95. Min’s Niuzhuang row says 1885. [Japanese archival chronology](https://www.jacar.go.jp/english/exhibition/jacarbl-fsjwar-e/smart/about/p004.html) gives 4 March 1895. |
| 28 | Greco-Turkish | 1897 | [Greco-Turkish War of 1897](https://www.wikidata.org/wiki/Q657055) | Greece and the Ottoman Empire. Cretan fighting overlaps in 1897. |
| 29 | Spanish-American | 1898 | [Spanish–American War](https://www.wikidata.org/wiki/Q12583) | US and Spain. Keep distinct from the Cuban independence war because it includes the Pacific theater. |

## Included wars

Intervals refer to displayed years. Parentheses narrow participation to a subset of the conflict years. Names follow active polygons and may change within a war. Dates and government participation include [reviewed corrections](chronoglobe_pipeline/wikidata_participation.csv). An empty year within a date range contributes no participant.

| War | Years | Type | Participating states |
|---|---|---|---|
| [Quasi-War](https://www.wikidata.org/wiki/Q655480) | 1800 | interstate | French Consulate, United States |
| [Vietnamese Civil War of 1789–1802](https://www.wikidata.org/wiki/Q10747202) | 1800–1802 | civil | Nguyễn Vietnam (1802), Tây Sơn Dynasty |
| [War of the Second Coalition](https://www.wikidata.org/wiki/Q26749) | 1800–1802 | interstate | Batavian Republic, French Consulate, Grand Duchy of Tuscany (1800–1801), Great Britain, Habsburg Monarchy (1800–1801), Helvetic Republic (1800–1801), Kingdom of Naples (1800–1801), Ottoman Empire (1800–1801), Portugal (1800–1801), Spain |
| [White Lotus Rebellion](https://www.wikidata.org/wiki/Q997220) | 1800–1804 | civil | Qing China |
| [First Barbary War](https://www.wikidata.org/wiki/Q468293) | 1801–1805 | interstate | Karamanli Tripolitania, Sweden (1801–1802), United States |
| [Haitian Revolution](https://www.wikidata.org/wiki/Q689128) | 1802–1803 | extrastate | French Consulate, Saint-Domingue (1802) |
| [Napoleonic Wars](https://www.wikidata.org/wiki/Q78994) | 1803–1815 | interstate | Austrian Empire (1809, 1812–1815), Batavian Republic (1803–1810), Bavaria (1806–1815), Denmark–Norway (1807–1813), Duchy of Brunswick (1815), Duchy of Nassau (1815), Duchy of Warsaw (1809–1813), East India Company (1810), France (1815), French Consulate (1803–1804), French Empire (1805–1814), Grand Duchy of Baden (1806–1815), Grand Duchy of Tuscany (1815), Habsburg Monarchy (1805), Kingdom of Naples (1805), Kingdom of Sardinia (1815), Kingdom of Saxony (1806–1814), Kingdom of Westphalia (1809–1813), Kingdom of Württemberg (1806–1815), Napoleonic Kingdom of Italy (1805–1813), Napoleonic Kingdom of Naples (1808–1814), Netherlands (1815), Ottoman Empire (1807–1809), Portugal (1807–1814), Prussia (1806–1807, 1814–1815), Russian Empire (1805–1809, 1812–1814), Spain (1804–1814), Sweden (1805–1809, 1813–1814), United Kingdom |
| [Second Anglo-Maratha War](https://www.wikidata.org/wiki/Q233642) | 1803–1805 | extrastate | East India Company, Maratha Empire |
| [First Serbian Uprising](https://www.wikidata.org/wiki/Q368689) | 1804–1813 | civil | Ottoman Empire, Principality of Serbia (1805–1813) |
| [Russo-Persian War of 1804–13](https://www.wikidata.org/wiki/Q1139887) | 1804–1813 | interstate | Persia, Russian Empire |
| [Eighth Russo-Turkish War](https://www.wikidata.org/wiki/Q209312) | 1806–1812 | interstate | Ottoman Empire, Russian Empire |
| [Tunisian-Algerian War of 1807](https://www.wikidata.org/wiki/Q22929334) | 1807 | interstate | Beylik of Tunis, Regency of Algiers |
| [Burmese–Siamese War of 1809–12](https://www.wikidata.org/wiki/Q20991944) | 1809–1812 | interstate | Konbaung Burma, Siam |
| [Spanish American wars of independence](https://www.wikidata.org/wiki/Q1123201) | 1809–1829 | extrastate | Bolivia (1825), Chile (1812–1814, 1820–1826), First Mexican Empire (1822–1823), Gran Colombia (1822–1826), Mexican insurgents (1813–1815), Mexico (1824–1825, 1829), New Granada (1811–1816), Peru (1822–1826), Río de la Plata (1811–1824), Spain (1809–1826, 1829), Venezuela (1811, 1814) |
| [Ottoman–Wahhabi war](https://www.wikidata.org/wiki/Q1809288) | 1811–1818 | interstate | Egypt, Emirate of Diriyah, Ottoman Empire |
| [War of 1812](https://www.wikidata.org/wiki/Q26013) | 1812–1815 | interstate | United Kingdom, United States |
| [Anglo-Nepalese War](https://www.wikidata.org/wiki/Q195378) | 1814–1816 | extrastate | East India Company, Nepal |
| [Swedish-Norwegian War 1814](https://www.wikidata.org/wiki/Q1780850) | 1814 | interstate | Norway, Sweden |
| [Second Barbary War](https://www.wikidata.org/wiki/Q233505) | 1815 | interstate | Regency of Algiers, United States |
| [Second Serbian Uprising](https://www.wikidata.org/wiki/Q243585) | 1815 | civil | Ottoman Empire, Principality of Serbia |
| [Portuguese Conquest of the Banda Oriental](https://www.wikidata.org/wiki/Q2356791) | 1816–1820 | interstate | Federal League (1816–1819), Portugal |
| [Caucasian War](https://www.wikidata.org/wiki/Q382116) | 1817–1864 | extrastate | Caucasian Imamate (1828–1858), Russian Empire |
| [Third Anglo-Maratha War](https://www.wikidata.org/wiki/Q617210) | 1817–1818 | extrastate | East India Company, Maratha Empire, United Kingdom |
| [Black War](https://www.wikidata.org/wiki/Q880629) | 1820–1832 | extrastate | United Kingdom |
| [Turco-Egyptian conquest of Sudan](https://www.wikidata.org/wiki/Q28162775) | 1820–1824 | extrastate | Egypt, Funj Sultanate (1820–1821) |
| [Greek War of Independence](https://www.wikidata.org/wiki/Q182062) | 1821–1829 | civil | Egypt (1824–1828), France (1827–1828), Greece (1822–1829), Ottoman Empire, Russian Empire (1827), United Kingdom (1827) |
| [Ottoman–Persian War of 1821–23](https://www.wikidata.org/wiki/Q2975313) | 1821–1823 | interstate | Ottoman Empire, Persia |
| [Brazilian War of Independence](https://www.wikidata.org/wiki/Q3082702) | 1822–1824 | extrastate | Empire of Brazil, Portugal |
| [Royalist War](https://www.wikidata.org/wiki/Q5887690) | 1822–1823 | civil | France (1823), Spain |
| [First Anglo-Burmese War](https://www.wikidata.org/wiki/Q29122) | 1824–1826 | extrastate | Burma, East India Company, Siam, United Kingdom |
| [Cisplatine War](https://www.wikidata.org/wiki/Q288251) | 1825–1828 | interstate | Empire of Brazil, Río de la Plata |
| [Java War of 1825-1830](https://www.wikidata.org/wiki/Q2045508) | 1825–1830 | extrastate | Netherlands |
| [Bruneian Civil War of 1826](https://www.wikidata.org/wiki/Q135797958) | 1826–1828 | civil | Sultanate of Brunei |
| [First Central American Civil War](https://www.wikidata.org/wiki/Q17633452) | 1826–1829 | civil | United Provinces of Central America |
| [Laotian Rebellion](https://www.wikidata.org/wiki/Q6407091) | 1826–1828 | civil | Kingdom of Champasak, Kingdom of Vientiane (1826–1827), Siam |
| [Russo-Persian War of 1826–28](https://www.wikidata.org/wiki/Q1420115) | 1826–1828 | interstate | Persia, Russian Empire |
| [1828 Peruvian–Bolivian War](https://www.wikidata.org/wiki/Q5816677) | 1828 | interstate | Bolivia, Peru |
| [Gran Colombia–Peru War](https://www.wikidata.org/wiki/Q1972316) | 1828–1829 | interstate | Gran Colombia, Peru |
| [Liberal Wars](https://www.wikidata.org/wiki/Q1237867) | 1828–1834 | civil | Portugal |
| [Ninth Russo-Turkish War](https://www.wikidata.org/wiki/Q287942) | 1828–1829 | interstate | Ottoman Empire, Russian Empire |
| [Chilean Civil War of 1829-1830](https://www.wikidata.org/wiki/Q5098735) | 1829–1830 | civil | Chile |
| [Belgian Revolution](https://www.wikidata.org/wiki/Q223933) | 1830–1831 | civil | Belgium, France (1831), Netherlands |
| [French conquest of Algeria](https://www.wikidata.org/wiki/Q2629782) | 1830–1847 | extrastate | France, Regency of Algiers (1830) |
| [November Uprising](https://www.wikidata.org/wiki/Q462964) | 1830–1831 | civil | Polish insurgents (1831), Russian Empire |
| [First Egyptian-Ottoman War](https://www.wikidata.org/wiki/Q2584439) | 1831–1833 | interstate | Egypt, Ottoman Empire |
| [Siamese–Vietnamese War of 1831-1834](https://www.wikidata.org/wiki/Q3381219) | 1831–1834 | interstate | Nguyễn Vietnam, Siam |
| [Black Hawk War](https://www.wikidata.org/wiki/Q879980) | 1832 | extrastate | United States |
| [First Carlist War](https://www.wikidata.org/wiki/Q2341073) | 1833–1840 | civil | Portugal (1835–1837), Spain |
| [Farroupilha Revolution](https://www.wikidata.org/wiki/Q209297) | 1835–1845 | civil | Empire of Brazil, Riograndense Republic (1836–1845) |
| [Peruvian Pacification War](https://www.wikidata.org/wiki/Q28131511) | 1835 | interstate | Bolivia, Peru |
| [Second Seminole War](https://www.wikidata.org/wiki/Q2976715) | 1835–1842 | extrastate | United States |
| [Texas Revolution](https://www.wikidata.org/wiki/Q638530) | 1835–1836 | civil | Mexico, Republic of Texas (1836) |
| [War of the Confederation](https://www.wikidata.org/wiki/Q601811) | 1836–1839 | interstate | Argentine Confederation (1837–1839), Chile, Peru-Bolivian Confederation |
| [Rebellions of 1837](https://www.wikidata.org/wiki/Q1560445) | 1837–1838 | extrastate | United Kingdom |
| [Pastry War](https://www.wikidata.org/wiki/Q856168) | 1838–1839 | interstate | France, Mexico |
| [First Anglo-Afghan War](https://www.wikidata.org/wiki/Q989092) | 1839–1842 | extrastate | Afghanistan (1839), East India Company, United Kingdom |
| [First Opium War](https://www.wikidata.org/wiki/Q191282) | 1839–1842 | interstate | Qing China, United Kingdom |
| [Second Egyptian-Ottoman War](https://www.wikidata.org/wiki/Q2600326) | 1839–1841 | interstate | Austrian Empire (1840), Egypt, Ottoman Empire, United Kingdom (1840) |
| [Uruguayan Civil War](https://www.wikidata.org/wiki/Q2672972) | 1839–1851 | civil | Argentine Confederation (1843–1851), France (1845–1846), United Kingdom (1845–1846), Uruguay |
| [Siamese–Vietnamese War of 1841–1845](https://www.wikidata.org/wiki/Q641185) | 1841–1845 | interstate | Cambodia, Nguyễn Vietnam, Siam |
| [Sino-Sikh War](https://www.wikidata.org/wiki/Q7524776) | 1841–1842 | interstate | Qing China, Sikh Empire |
| [Franco-Moroccan War](https://www.wikidata.org/wiki/Q3062439) | 1844 | interstate | France, Morocco |
| [Malespín's War](https://www.wikidata.org/wiki/Q117355480) | 1844–1845 | interstate | El Salvador, Honduras, Nicaragua |
| [War of Dominican Independence](https://www.wikidata.org/wiki/Q3439047) | 1844–1856 | interstate | Dominican Republic (1849, 1855–1856), Haiti (1844–1845), Second Empire of Haiti (1849, 1855–1856) |
| [Anglo-Bruneian War](https://www.wikidata.org/wiki/Q135798184) | 1845–1846 | interstate | Sarawak, Sultanate of Brunei, United Kingdom |
| [First Anglo-Sikh War](https://www.wikidata.org/wiki/Q582584) | 1845–1846 | extrastate | East India Company, Sikh Empire |
| [Flagstaff War](https://www.wikidata.org/wiki/Q2470023) | 1845–1846 | extrastate | United Kingdom |
| [Mexican-American War](https://www.wikidata.org/wiki/Q6683) | 1846–1848 | interstate | California Republic (1846), Mexico, United States |
| [Second Carlist War](https://www.wikidata.org/wiki/Q3025312) | 1846–1849 | civil | Spain |
| [Caste War of Yucatán](https://www.wikidata.org/wiki/Q772814) | 1847–1901 | civil | Mexico (1847–1864, 1868–1901), Second Mexican Empire (1865–1867) |
| [Sonderbund War](https://www.wikidata.org/wiki/Q688297) | 1847 | civil | Swiss Confederation |
| [First Italian War of Independence](https://www.wikidata.org/wiki/Q920894) | 1848–1849 | interstate | Austrian Empire, Grand Duchy of Tuscany (1848), Kingdom of Sardinia, Kingdom of the Two Sicilies (1848), Papal States (1848) |
| [First Schleswig War](https://www.wikidata.org/wiki/Q685683) | 1848–1851 | interstate | Denmark, Duchy of Holstein, German Confederation (1848–1849) |
| [Hungarian Revolution of 1848](https://www.wikidata.org/wiki/Q473716) | 1848–1849 | civil | Austrian Empire, Hungarian revolutionaries (1849), Russian Empire (1849) |
| [Second Anglo-Sikh war](https://www.wikidata.org/wiki/Q243590) | 1848–1849 | extrastate | East India Company, Sikh Empire (1848) |
| [Eighth Xhosa War](https://www.wikidata.org/wiki/Q20612501) | 1850–1853 | extrastate | United Kingdom |
| [Nian Rebellion](https://www.wikidata.org/wiki/Q965649) | 1851–1868 | civil | Qing China |
| [Platine War](https://www.wikidata.org/wiki/Q3042457) | 1851–1852 | interstate | Argentine Confederation, Empire of Brazil, Uruguay |
| [Taiping Rebellion](https://www.wikidata.org/wiki/Q192408) | 1851–1864 | civil | Qing China, Second French Empire (1862), Taiping Heavenly Kingdom (1853–1864), United Kingdom (1862) |
| [Montenegrin–Ottoman War of 1852–53](https://www.wikidata.org/wiki/Q4513933) | 1852–1853 | interstate | Montenegro (1853), Ottoman Empire |
| [Second Anglo-Burmese War](https://www.wikidata.org/wiki/Q233500) | 1852 | extrastate | Burma, East India Company, United Kingdom |
| [Crimean War](https://www.wikidata.org/wiki/Q254106) | 1853–1856 | interstate | Caucasian Imamate (1853–1854), Egypt, Kingdom of Sardinia (1855–1856), Ottoman Empire, Russian Empire, Second French Empire (1854–1856), United Kingdom (1854–1856) |
| [Miao rebellion of 1854–73](https://www.wikidata.org/wiki/Q2908906) | 1854–1873 | civil | Qing China |
| [Filibuster War](https://www.wikidata.org/wiki/Q5027839) | 1855–1857 | interstate | Costa Rica (1856–1857), El Salvador (1856–1857), Guatemala (1856–1857), Honduras (1856–1857), Nicaragua |
| [Anglo-Persian War](https://www.wikidata.org/wiki/Q617772) | 1856–1857 | interstate | East India Company, Persia, United Kingdom |
| [Panthay Rebellion](https://www.wikidata.org/wiki/Q1230569) | 1856–1873 | civil | Qing China |
| [Second Opium War](https://www.wikidata.org/wiki/Q418151) | 1856–1860 | interstate | Qing China, Second French Empire (1857–1860), United Kingdom, United States (1856) |
| [Indian Mutiny of 1857](https://www.wikidata.org/wiki/Q129864) | 1857–1858 | extrastate | East India Company, Mughal Empire (1857), Nepal, United Kingdom |
| [Reform War](https://www.wikidata.org/wiki/Q2091916) | 1857–1861 | civil | Mexico |
| [Cochinchina campaign](https://www.wikidata.org/wiki/Q2935371) | 1858–1862 | extrastate | Nguyễn Vietnam, Second French Empire, Spain |
| [Ecuadorian–Peruvian War of 1857–1860](https://www.wikidata.org/wiki/Q3119117) | 1858–1860 | interstate | Ecuador, Peru |
| [Banjarmasin War](https://www.wikidata.org/wiki/Q368594) | 1859–1863 | extrastate | Netherlands, Sultanate of Banjar (1859) |
| [Federal War](https://www.wikidata.org/wiki/Q1479636) | 1859–1863 | civil | Venezuela |
| [Hispano-Moroccan War](https://www.wikidata.org/wiki/Q1540737) | 1859–1860 | interstate | Morocco, Spain |
| [Second Italian War of Independence](https://www.wikidata.org/wiki/Q540978) | 1859 | interstate | Austrian Empire, Kingdom of Sardinia, Second French Empire |
| [Expedition of the Thousand](https://www.wikidata.org/wiki/Q228284) | 1860 | interstate | Kingdom of Sardinia, Kingdom of the Two Sicilies |
| [Piedmontese invasion of the Papal States](https://www.wikidata.org/wiki/Q140467876) | 1860 | interstate | Kingdom of Sardinia, Papal States |
| [American Civil War](https://www.wikidata.org/wiki/Q8676) | 1861–1865 | civil | Confederate States, United States |
| [Montenegrin–Ottoman War of 1861–62](https://www.wikidata.org/wiki/Q16724471) | 1861–1862 | interstate | Montenegro, Ottoman Empire |
| [Second French intervention in Mexico](https://www.wikidata.org/wiki/Q952881) | 1861–1867 | interstate | Mexico (1861–1864), Second French Empire, Second Mexican Empire (1865–1867) |
| [Dakota War of 1862](https://www.wikidata.org/wiki/Q1851858) | 1862 | extrastate | United States |
| [Transvaal Civil War](https://www.wikidata.org/wiki/Q7835391) | 1862–1864 | civil | South African Republic |
| [Dominican Restoration War](https://www.wikidata.org/wiki/Q3815421) | 1863–1865 | extrastate | Dominican Republic (1865), Spain |
| [Ecuadorian–Colombian War](https://www.wikidata.org/wiki/Q3118971) | 1863 | interstate | Ecuador, United States of Colombia |
| [Invasion of the Waikato](https://www.wikidata.org/wiki/Q5919478) | 1863–1864 | extrastate | United Kingdom |
| [January Uprising](https://www.wikidata.org/wiki/Q473670) | 1863–1864 | civil | Russian Empire |
| [Chincha Islands War](https://www.wikidata.org/wiki/Q742813) | 1864–1866 | interstate | Bolivia (1866), Chile (1865–1866), Ecuador (1866), Peru, Spain |
| [Paraguayan War](https://www.wikidata.org/wiki/Q58947) | 1864–1870 | interstate | Argentina (1865–1870), Empire of Brazil, Paraguay (1864–1869), Uruguay (1865–1870) |
| [Second Schleswig War](https://www.wikidata.org/wiki/Q154981) | 1864 | interstate | Austrian Empire, Denmark, German Confederation |
| [Uruguayan War](https://www.wikidata.org/wiki/Q3042463) | 1864–1865 | interstate | Empire of Brazil, Uruguay |
| [Austro-Prussian War](https://www.wikidata.org/wiki/Q153650) | 1866 | interstate | Austrian Empire, Bavaria, German Confederation, Grand Duchy of Baden, Italy, Kingdom of Württemberg |
| [Cretan revolt of 1866–1869](https://www.wikidata.org/wiki/Q2668235) | 1866–1869 | civil | Khedivate of Egypt (1867–1869), Ottoman Empire |
| [Red Cloud's War](https://www.wikidata.org/wiki/Q2060306) | 1866–1868 | extrastate | United States |
| [Boshin War](https://www.wikidata.org/wiki/Q309184) | 1868–1869 | civil | Empire of Japan, Tokugawa Shogunate |
| [Ten Years' War](https://www.wikidata.org/wiki/Q184637) | 1868–1878 | extrastate | Spain (1868–1872, 1877–1878), Spanish Republic (1873–1876) |
| [Franco-Prussian War](https://www.wikidata.org/wiki/Q46083) | 1870–1871 | interstate | Bavaria (1870), France (1871), German Empire (1871), Grand Duchy of Baden (1870), Kingdom of Württemberg (1870), North German Confederation (1870), Second French Empire (1870) |
| [Honduran-Salvadoran War of 1871](https://www.wikidata.org/wiki/Q124255535) | 1871 | interstate | El Salvador, Honduras |
| [Mokrani Revolt](https://www.wikidata.org/wiki/Q3458306) | 1871–1872 | extrastate | France |
| [Paris Commune](https://www.wikidata.org/wiki/Q133132) | 1871 | civil | France |
| [Modoc War](https://www.wikidata.org/wiki/Q2635052) | 1872–1873 | extrastate | United States |
| [Third Carlist War](https://www.wikidata.org/wiki/Q957532) | 1872–1876 | civil | Spain (1872), Spanish Republic (1873–1876) |
| [Aceh War](https://www.wikidata.org/wiki/Q277450) | 1873–1904 | extrastate | Netherlands, Sultanate of Aceh (1873–1885) |
| [Conquest of Darfur](https://www.wikidata.org/wiki/Q133799808) | 1873–1874 | extrastate | Khedivate of Egypt, Sultanate of Darfur |
| [Ethiopian–Egyptian War](https://www.wikidata.org/wiki/Q5403659) | 1874–1876 | interstate | Ethiopian Empire, Khedivate of Egypt |
| [Herzegovina Uprising](https://www.wikidata.org/wiki/Q2258726) | 1875–1878 | civil | Ottoman Empire |
| [Liberian–Grebo War](https://www.wikidata.org/wiki/Q134254356) | 1875–1876 | civil | Liberia |
| [Colombian Civil War of 1876](https://www.wikidata.org/wiki/Q3068530) | 1876–1877 | civil | Colombia |
| [First Serbian–Ottoman War](https://www.wikidata.org/wiki/Q686564) | 1876 | interstate | Ottoman Empire, Principality of Serbia |
| [Great Sioux War of 1876](https://www.wikidata.org/wiki/Q430053) | 1876–1877 | extrastate | United States |
| [Montenegrin–Ottoman War of 1876–78](https://www.wikidata.org/wiki/Q4513932) | 1876 | interstate | Montenegro, Ottoman Empire |
| [Nez Perce War](https://www.wikidata.org/wiki/Q1456086) | 1877 | extrastate | United States |
| [Tenth Russo-Turkish War](https://www.wikidata.org/wiki/Q174205) | 1877–1878 | interstate | Montenegro, Ottoman Empire, Principality of Serbia, Russian Empire, United Principalities |
| [Second Anglo-Afghan War](https://www.wikidata.org/wiki/Q233507) | 1878–1880 | extrastate | Afghanistan, United Kingdom |
| [Anglo-Zulu War](https://www.wikidata.org/wiki/Q228911) | 1879 | extrastate | United Kingdom, Zululand |
| [Little War](https://www.wikidata.org/wiki/Q400465) | 1879–1880 | extrastate | Spain |
| [Victorio's War](https://www.wikidata.org/wiki/Q4122567) | 1879–1880 | extrastate | Mexico, United States |
| [War of the Pacific](https://www.wikidata.org/wiki/Q152004) | 1879–1884 | interstate | Bolivia (1879–1880), Chile, Peru (1879–1883) |
| [First Boer War](https://www.wikidata.org/wiki/Q329203) | 1880–1881 | extrastate | United Kingdom |
| [French conquest of Tunisia](https://www.wikidata.org/wiki/Q385820) | 1881 | extrastate | Beylik of Tunis, France |
| [Mahdist War](https://www.wikidata.org/wiki/Q31944) | 1881–1899 | extrastate | Congo Free State (1897), Egypt (1886–1891, 1896–1899), Ethiopia (1886–1889), Ethiopian Empire (1885), Italy (1890, 1893–1894, 1896), Khedivate of Egypt (1881–1884), United Kingdom (1884–1885, 1888, 1896–1899) |
| [Anglo-Egyptian War](https://www.wikidata.org/wiki/Q616939) | 1882 | extrastate | British India, Khedivate of Egypt, United Kingdom |
| [First Mandigo War](https://www.wikidata.org/wiki/Q131455853) | 1882–1886 | extrastate | France |
| [First Madagascar expedition](https://www.wikidata.org/wiki/Q942561) | 1883–1885 | extrastate | France, Merina Kingdom |
| [Sino-French War](https://www.wikidata.org/wiki/Q706183) | 1884–1885 | interstate | France, Qing China |
| [Barrios' War of Reunification](https://www.wikidata.org/wiki/Q5918797) | 1885 | interstate | El Salvador, Guatemala, Honduras |
| [Third Anglo-Burmese War](https://www.wikidata.org/wiki/Q1209946) | 1885 | extrastate | United Kingdom |
| [Abushiri Revolt](https://www.wikidata.org/wiki/Q481590) | 1888–1889 | extrastate | German Empire |
| [Samoan Civil War](https://www.wikidata.org/wiki/Q881762) | 1888 | civil | German Empire |
| [First Franco-Dahomean War](https://www.wikidata.org/wiki/Q2092939) | 1890 | extrastate | France |
| [Anglo-Manipur War](https://www.wikidata.org/wiki/Q20313080) | 1891 | extrastate | United Kingdom |
| [Chilean Civil War of 1891](https://www.wikidata.org/wiki/Q2704441) | 1891 | civil | Chile |
| [Second Mandingo War](https://www.wikidata.org/wiki/Q139375315) | 1891–1895 | extrastate | France |
| [Second Franco-Dahomean War](https://www.wikidata.org/wiki/Q2090475) | 1892–1894 | extrastate | France |
| [1893 Franco-Siamese crisis](https://www.wikidata.org/wiki/Q1359846) | 1893 | interstate | France, Siam |
| [Federalist Riograndense Revolution](https://www.wikidata.org/wiki/Q2523337) | 1893–1895 | civil | Brazil |
| [Donghak Peasant Revolution](https://www.wikidata.org/wiki/Q701045) | 1894–1895 | civil | Japan, Korea |
| [First Sino-Japanese War](https://www.wikidata.org/wiki/Q178687) | 1894–1895 | interstate | China, Japan |
| [Second Madagascar expedition](https://www.wikidata.org/wiki/Q4127978) | 1894–1895 | extrastate | France, Madagascar |
| [Conquest of Kafiristan](https://www.wikidata.org/wiki/Q136955873) | 1895–1896 | extrastate | Afghanistan |
| [Cuban War of Independence](https://www.wikidata.org/wiki/Q1514908) | 1895–1898 | extrastate | Spain |
| [Dungan revolt (1895–1896)](https://www.wikidata.org/wiki/Q12056729) | 1895–1896 | civil | China |
| [First Italo-Ethiopian War](https://www.wikidata.org/wiki/Q989115) | 1895–1896 | interstate | Ethiopia, Italy |
| [Portuguese conquest of the Gaza Empire](https://www.wikidata.org/wiki/Q133886445) | 1895 | extrastate | Portugal |
| [Anglo-Zanzibar War](https://www.wikidata.org/wiki/Q170850) | 1896 | extrastate | United Kingdom, Zanzibar |
| [Philippine Revolution](https://www.wikidata.org/wiki/Q422082) | 1896–1898 | extrastate | Spain |
| [War of Canudos](https://www.wikidata.org/wiki/Q2350166) | 1896–1897 | civil | Brazil |
| [Benin Expedition of 1897](https://www.wikidata.org/wiki/Q3966451) | 1897 | extrastate | United Kingdom |
| [Greco-Turkish War of 1897](https://www.wikidata.org/wiki/Q657055) | 1897 | interstate | Greece, Ottoman Empire |
| [Third Mandingo War](https://www.wikidata.org/wiki/Q139406732) | 1897–1898 | extrastate | France |
| [Tirah Campaign](https://www.wikidata.org/wiki/Q17025641) | 1897–1898 | extrastate | British India, United Kingdom |
| [Bolivian Civil War](https://www.wikidata.org/wiki/Q5887712) | 1898–1899 | civil | Bolivia |
| [Spanish–American War](https://www.wikidata.org/wiki/Q12583) | 1898 | interstate | Spain, United States of America |
| [Boxer Rebellion](https://www.wikidata.org/wiki/Q150229) | 1899–1901 | interstate | Austria-Hungary (1900–1901), China, France (1900–1901), German Empire (1900–1901), Italy (1900–1901), Japan (1900–1901), Russian Empire (1900–1901), United Kingdom (1900–1901), United States of America (1900–1901) |
| [Philippine–American War](https://www.wikidata.org/wiki/Q214456) | 1899–1902 | extrastate | United States of America |
| [Second Boer War](https://www.wikidata.org/wiki/Q215112) | 1899–1902 | extrastate | Australia (1901–1902), Canada, Orange Free State (1899–1901), South African Republic (1899–1901), United Kingdom |
| [Second Samoan Civil War](https://www.wikidata.org/wiki/Q4120277) | 1899 | civil | United Kingdom, United States of America |
| [Thousand Days' War](https://www.wikidata.org/wiki/Q43378) | 1899–1902 | civil | Colombia |
| [War of the Golden Stool](https://www.wikidata.org/wiki/Q356920) | 1900 | extrastate | United Kingdom |
| [Korean invasion of Manchuria](https://www.wikidata.org/wiki/Q122891255) | 1901–1904 | interstate | China, Korea |
| [Second Portuguese–Ovimbundu War](https://www.wikidata.org/wiki/Q4314901) | 1902–1904 | extrastate | Portugal |
| [Ilinden–Preobrazhenie Uprising](https://www.wikidata.org/wiki/Q1145682) | 1903 | civil | Ottoman Empire |
| [Herero Wars](https://www.wikidata.org/wiki/Q16512674) | 1904–1908 | extrastate | German Empire |
| [Russo-Japanese War](https://www.wikidata.org/wiki/Q159950) | 1904–1905 | interstate | Japan, Russian Empire |
| [Majimaji War](https://www.wikidata.org/wiki/Q705553) | 1905–1907 | extrastate | German Empire |
| [Ottoman-Qajar War](https://www.wikidata.org/wiki/Q142568341) | 1906–1907 | interstate | Ottoman Empire, Persia |
| [Hauran Druze Rebellion](https://www.wikidata.org/wiki/Q5682791) | 1909–1910 | civil | Ottoman Empire |
| [Albanian revolt of 1910](https://www.wikidata.org/wiki/Q4709163) | 1910 | civil | Ottoman Empire |
| [Mexican Revolution](https://www.wikidata.org/wiki/Q214426) | 1910–1920 | civil | Mexico, United States of America (1914, 1916–1919) |
| [Italo-Turkish War](https://www.wikidata.org/wiki/Q203824) | 1911–1912 | interstate | Italy, Ottoman Empire |
| [Malissori uprising](https://www.wikidata.org/wiki/Q4709161) | 1911 | civil | Ottoman Empire |
| [Albanian revolt of 1912](https://www.wikidata.org/wiki/Q1280245) | 1912 | civil | Ottoman Empire |
| [First Balkan War](https://www.wikidata.org/wiki/Q177918) | 1912–1913 | interstate | Bulgaria, Greece, Montenegro, Ottoman Empire, Serbia |
| [Second Balkan War](https://www.wikidata.org/wiki/Q184183) | 1913 | interstate | Bulgaria, Greece, Montenegro, Ottoman Empire, Romania, Serbia |
| [World War I](https://www.wikidata.org/wiki/Q361) | 1914–1918 | interstate | Australia, Austria-Hungary, Belgium, Bulgaria (1915–1918), Canada, France, German Empire, Greece (1917–1918), Italy (1915–1918), Japan, Montenegro (1914–1916), New Zealand, Ottoman Empire, Portugal (1916–1918), Romania (1916–1918), Russian Empire (1914–1917), Serbia, South Africa, United Kingdom, United States of America (1917–1918) |
| [Zaian War](https://www.wikidata.org/wiki/Q8064768) | 1914–1921 | extrastate | France |
| [Khalifa Ben Asker's revolt](https://www.wikidata.org/wiki/Q133696330) | 1915–1918 | extrastate | France, Italy |
| [Sadiavahy Rebellion](https://www.wikidata.org/wiki/Q134700781) | 1915–1917 | extrastate | France |
| [Russian Civil War](https://www.wikidata.org/wiki/Q79911) | 1917–1922 | civil | Czechoslovakia (1919–1920), Estonia (1919–1920), Finland (1918), France (1918–1919), Greece (1919), Japan (1918–1922), Latvia (1919–1920), Poland (1919–1920), Russian Empire (1917), Soviet Russia (1918–1922), United Kingdom (1918–1920), United States of America (1918–1920) |
| [Ukrainian–Soviet War](https://www.wikidata.org/wiki/Q2419855) | 1917–1921 | interstate | German Empire (1918), Poland (1920), Russian Empire (1917), Soviet Russia (1918–1921) |
| [Franco-Turkish War](https://www.wikidata.org/wiki/Q1450532) | 1918 | interstate | France |
| [Hungarian–Romanian War](https://www.wikidata.org/wiki/Q252298) | 1918–1919 | interstate | Hungary (1919), Romania |
| [Lithuanian–Soviet War](https://www.wikidata.org/wiki/Q1604816) | 1918–1919 | interstate | Germany (1919), Lithuania, Soviet Russia |
| [Simko Shikak revolt](https://www.wikidata.org/wiki/Q7517909) | 1918–1922 | civil | Persia |
| [Hungarian-Czechoslovak-România War](https://www.wikidata.org/wiki/Q1747429) | 1919 | interstate | Czechoslovakia, Hungary |
| [Irish War of Independence](https://www.wikidata.org/wiki/Q208297) | 1919–1921 | extrastate | United Kingdom |
| [Polish–Czechoslovak War](https://www.wikidata.org/wiki/Q1933729) | 1919 | interstate | Czechoslovakia, Poland |
| [Polish–Lithuanian War](https://www.wikidata.org/wiki/Q1495944) | 1919–1920 | interstate | Lithuania, Poland |
| [Polish–Ukrainian War](https://www.wikidata.org/wiki/Q842774) | 1919 | interstate | Poland |
| [Third Anglo-Afghan War](https://www.wikidata.org/wiki/Q1259237) | 1919 | interstate | Afghanistan, United Kingdom |
| [Turkish War of Independence](https://www.wikidata.org/wiki/Q234738) | 1919–1922 | interstate | France (1919–1921), Greece, Ottoman Empire |
| [Franco-Syrian War](https://www.wikidata.org/wiki/Q2992403) | 1920 | interstate | France, Syria |
| [Iraqi revolt of 1920](https://www.wikidata.org/wiki/Q616851) | 1920 | extrastate | United Kingdom |
| [Rif War](https://www.wikidata.org/wiki/Q766437) | 1921–1927 | extrastate | France (1925–1927), Spain |
| [Irish Civil War](https://www.wikidata.org/wiki/Q748042) | 1922–1923 | civil | Ireland |
| [Khost rebellion of 1924–1925](https://www.wikidata.org/wiki/Q6402599) | 1924–1925 | civil | Afghanistan |
| [Great Syrian Revolt](https://www.wikidata.org/wiki/Q1968718) | 1925–1927 | extrastate | France |
| [Sheikh Said rebellion](https://www.wikidata.org/wiki/Q619712) | 1925 | civil | Turkey |
| [Cristero War](https://www.wikidata.org/wiki/Q279662) | 1926–1929 | civil | Mexico |
| [Ararat rebellion](https://www.wikidata.org/wiki/Q626264) | 1927–1931 | civil | Turkey |
| [Chinese Civil War](https://www.wikidata.org/wiki/Q179975) | 1927–1945 | civil | China (1927–1936, 1945), Soviet Union (1929) |
| [Afghan Civil War (1928–1929)](https://www.wikidata.org/wiki/Q10952572) | 1928–1929 | civil | Afghanistan |
| [Sino–Tibetan War](https://www.wikidata.org/wiki/Q4222429) | 1930–1932 | interstate | China, Tibet |
| [Japanese invasion of Manchuria](https://www.wikidata.org/wiki/Q1551794) | 1931–1932 | interstate | China, Japan |
| [Chaco War](https://www.wikidata.org/wiki/Q223126) | 1932–1935 | interstate | Bolivia, Paraguay |
| [Colombian-Peruvian War](https://www.wikidata.org/wiki/Q1536533) | 1932–1933 | interstate | Colombia, Peru |
| [Saudi–Yemeni War](https://www.wikidata.org/wiki/Q1367731) | 1934 | interstate | North Yemen, Saudi Arabia |
| [Second Italo-Ethiopian War](https://www.wikidata.org/wiki/Q94916) | 1935–1936 | interstate | Ethiopia, Italy |
| [1936–1939 Arab revolt in Palestine](https://www.wikidata.org/wiki/Q46057) | 1936–1939 | extrastate | United Kingdom |
| [Spanish Civil War](https://www.wikidata.org/wiki/Q10859) | 1936–1939 | civil | Germany, Italy, Soviet Union (1936–1938), Spain |
| [Islamic rebellion in Xinjiang (1937)](https://www.wikidata.org/wiki/Q6082785) | 1937 | civil | China, Soviet Union |
| [Second Sino-Japanese War](https://www.wikidata.org/wiki/Q170314) | 1937–1938 | interstate | China, Japan |
| [Soviet–Japanese border conflicts](https://www.wikidata.org/wiki/Q696389) | 1938–1939 | interstate | Japan, Mongolia (1939), Soviet Union |
| [Italian invasion of Albania](https://www.wikidata.org/wiki/Q714644) | 1939 | interstate | Albania, Italy |
| [World War II](https://www.wikidata.org/wiki/Q362) | 1939–1945 | interstate | Australia, Belgium (1940–1945), Brazil (1942–1945), Bulgaria (1941–1945), Canada, China, Czechoslovakia (1940–1945), Denmark (1940), Ethiopia (1940–1941), Finland, France, Germany (1939–1944), Greece (1940–1945), Hungary (1941–1945), Iran (1941), Iraq (1941), Italy (1940–1945), Japan, Luxembourg (1944–1945), Mexico (1942–1945), Mongolia (1945), Nepal (1944), Netherlands (1940–1945), New Zealand, Norway (1940–1945), Poland, Romania (1941–1945), South Africa, Soviet Union, Thailand (1940–1945), United Kingdom, United States of America (1941–1945), Yugoslavia (1941–1945) |
| [Ecuadorian–Peruvian War](https://www.wikidata.org/wiki/Q1500631) | 1941 | interstate | Ecuador, Peru |
| [Indonesian National Revolution](https://www.wikidata.org/wiki/Q1332160) | 1945 | extrastate | Netherlands, United Kingdom |
| [War in southern Vietnam](https://www.wikidata.org/wiki/Q3365438) | 1945 | extrastate | France, United Kingdom |

## Annual checks

Counts are distinct active state polygons at level 2 across all wars. The state list is from the published build. The COW column counts states using the same active borders.

| Year | Published | COW | Published states at war |
|---|---:|---:|---|
| 1904 | 7 | 9 | China, German Empire, Japan, Korea, Netherlands, Portugal, Russian Empire |
| 1912 | 7 | 11 | Bulgaria, Greece, Italy, Mexico, Montenegro, Ottoman Empire, Serbia |
| 1913 | 7 | 11 | Bulgaria, Greece, Mexico, Montenegro, Ottoman Empire, Rumania, Serbia |
| 1914 | 16 | 13 | Australia, Austria-Hungary, Belgium, Canada, France, German Empire, Japan, Mexico, Montenegro, New Zealand, Ottoman Empire, Russian Empire, Serbia, South Africa, United Kingdom, United States of America |
| 1917 | 20 | 17 | Australia, Austria-Hungary, Belgium, Bulgaria, Canada, France, German Empire, Greece, Italy, Japan, Mexico, New Zealand, Ottoman Empire, Portugal, Rumania, Russian Empire, Serbia, South Africa, United Kingdom, United States of America |
| 1918 | 23 | 17 | Australia, Austria-Hungary, Belgium, Bulgaria, Canada, Finland, France, German Empire, Greece, Italy, Japan, Lithuania, Mexico, New Zealand, Ottoman Empire, Persia, Portugal, Rumania, Serbia, South Africa, Soviet Russia, United Kingdom, United States of America |
| 1920 | 15 | 16 | Czechoslovakia, Estonia, France, Greece, Japan, Latvia, Lithuania, Mexico, Ottoman Empire, Persia, Poland, Soviet Russia, Syria, United Kingdom, United States of America |
| 1932 | 8 | 8 | Bolivia, China, Colombia, Japan, Paraguay, Peru, Soviet Union, Tibet |
| 1933 | 7 | 4 | Bolivia, China, Colombia, Japan, Paraguay, Peru, Soviet Union |
| 1934 | 7 | 7 | Bolivia, China, Japan, North Yemen, Paraguay, Saudi Arabia, Soviet Union |
| 1935 | 8 | 5 | Bolivia, China, Ethiopia, Italy, Japan, Mongolia, Paraguay, Soviet Union |
| 1936 | 9 | 7 | China, Ethiopia, Germany, Italy, Japan, Mongolia, Soviet Union, Spain, United Kingdom |
| 1937 | 8 | 7 | China, Germany, Italy, Japan, Mongolia, Soviet Union, Spain, United Kingdom |
| 1939 | 16 | 16 | Albania, Australia, Canada, China, Finland, France, Germany, Italy, Japan, Mongolia, New Zealand, Poland, South Africa, Soviet Union, Spain, United Kingdom |
| 1941 | 29 | 20 | Australia, Belgium, Bulgaria, Canada, China, Czechoslovakia, Ecuador, Ethiopia, Finland, France, Germany, Greece, Hungary, Iran, Iraq, Italy, Japan, Netherlands, New Zealand, Norway, Peru, Poland, Romania, South Africa, Soviet Union, Thailand, United Kingdom, United States of America, Yugoslavia |
| 1943 | 26 | 15 | Australia, Belgium, Brazil, Bulgaria, Canada, China, Czechoslovakia, Finland, France, Germany, Greece, Hungary, Italy, Japan, Mexico, Netherlands, New Zealand, Norway, Poland, Romania, South Africa, Soviet Union, Thailand, United Kingdom, United States of America, Yugoslavia |
| 1945 | 27 | 19 | Australia, Belgium, Brazil, Bulgaria, Canada, China, Czechoslovakia, Finland, France, Greece, Hungary, Italy, Japan, Luxembourg, Mexico, Mongolia, Netherlands, New Zealand, Norway, Poland, Romania, South Africa, Soviet Union, Thailand, United Kingdom, United States of America, Yugoslavia |

### Reading the differences

- **1904 and 1912–1913.** Russia and Japan both appear in the Russo-Japanese War. The Balkan League’s four states and the Ottoman Empire appear in 1912. Romania joins the second war in 1913. The early Wikidata series misses civil and colonial wars where dates, articles or state participants are absent. It also includes the Qing–Korean fighting in Manchuria.
- **1914–1918.** Canada, Australia, New Zealand and South Africa have separate GW polygons. Montenegro remains a participant through its January 1916 capitulation. US actions in Mexico put it on the 1914 map, but US entry into World War I is in 1917. China’s labour contribution does not count as combat. In 1918 the map also captures the start of Baltic and Central European conflicts.
- **1920.** Poland and Soviet Russia both appear. Wikidata identifies the [Polish–Soviet War](https://www.wikidata.org/wiki/Q186284) as part of the Russian Civil War. Their fighting is counted under that parent. The Czechoslovak Legion and the Franco-Syrian War also contribute.
- **1932–1937.** Bolivia and Paraguay appear throughout the Chaco War. Italy and Ethiopia appear in 1935–1936. The broader Soviet–Japanese border conflict starts in 1932 on Wikidata. Following the date-range rule counts years of intermittent skirmishing, including Mongolia from 1935. The 1937 map includes China and Japan in the Second Sino-Japanese War. Only its 1939–1945 overlap joins World War II.
- **1939–1945.** The USSR enters in 1939 with Poland and Finland. Italy’s April 1939 invasion of Albania is separate from its 1940 entry into World War II. The US enters in 1941. Iran and Iraq count during the 1941 fighting. Germany has no GW 255 polygon in July 1945 and is dropped, with neither occupation zone substituted.
- **1943.** The largest gap reflects different treatment of occupied countries whose forces kept fighting abroad, resistance and governments in exile (Belgium, Czechoslovakia, France, Greece, the Netherlands, Norway, Poland and Yugoslavia), plus Brazilian and Mexican naval participation and Thailand’s involvement. In 1945 Finland still fought the Lapland War. A missing state can reflect a source omission, the mapping policy or the July border snapshot. Neither series measures the location of fighting.
- Wikidata lacks many statement dates and even some principal participants. The pipeline uses [explicit state mappings](chronoglobe_pipeline/wikidata_states.csv), [war-level decisions](chronoglobe_pipeline/wikidata_wars.csv) and the participation review above. Selected government forces and participants from component events are manually identified. Neither an alliance name alone nor an event location adds states.

Date and participation checks include the [Canadian War Museum](https://www.warmuseum.ca/firstworldwar/introduction/who-fought/), [USHMM chronology](https://encyclopedia.ushmm.org/content/en/article/world-war-ii-key-dates), [USHMM on the Axis](https://encyclopedia.ushmm.org/content/en/article/axis-powers-in-world-war-ii), [US Army intervention history](https://www.armyupress.army.mil/Portals/7/combat-studies-institute/csi-books/yates.pdf), [Albanian Armed Forces Museum](https://www.muzeu-fa.gov.al/english/world-war-ii), [Thailand country profile](https://www.marines.mil/Portals/1/Publications/Thailand%20Profile.pdf), [Oxford on Maji Maji](https://academic.oup.com/edited-volume/61663/chapter-abstract/553482172), [Memórica on the Cristero War](https://memoricamexico.gob.mx/es/memorica/La_Guerra_Cristera_ENG) and [Afghanistan Analysts Network on Khost](https://www.afghanistan-analysts.org/en/themed-reports/context-and-culture-themed-reports/the-khost-rebellion-of-1924-the-centenary-of-an-overlooked-but-significant-episode-in-afghan-history/).

## Supplemental participants

The [participation review](chronoglobe_pipeline/wikidata_participation.csv) records the basis of each correction. The following entries supply state QIDs absent from the war’s P710 claims, queried alliance membership and merged participants. Other participation rows restrict dates or remove noncombatants. A listed state still needs an active polygon in each year.

| War | State | Reviewed dates | Basis |
|---|---|---|---|
| Aceh War | [Kingdom of the Netherlands](https://www.wikidata.org/wiki/Q29999) | 1873–1904 | Dutch forces against Aceh ([Q277450](https://www.wikidata.org/wiki/Q277450)) |
| Thousand Days' War | [Colombia](https://www.wikidata.org/wiki/Q739) | 1899–1902 | Colombian government against Liberals ([Q43378](https://www.wikidata.org/wiki/Q43378)) |
| Herero Wars | [German Empire](https://www.wikidata.org/wiki/Q43287) | 1904–1908 | German Empire in [Q178842](https://www.wikidata.org/wiki/Q178842) Battle of Waterberg |
| Majimaji War | [German Empire](https://www.wikidata.org/wiki/Q43287) | 1905–1907 | German colonial forces in German East Africa ([Q153963](https://www.wikidata.org/wiki/Q153963)) |
| Mexican Revolution | [Mexico](https://www.wikidata.org/wiki/Q96) | 1910–1920 | Federal forces against revolutionaries ([Q214426](https://www.wikidata.org/wiki/Q214426)) |
| Mexican Revolution | [United States](https://www.wikidata.org/wiki/Q30) | 1914 | Veracruz occupation within Mexican Border War [Q2615472](https://www.wikidata.org/wiki/Q2615472) |
| Mexican Revolution | [United States](https://www.wikidata.org/wiki/Q30) | 1916–1917 | Pershing expedition within [Q2615472](https://www.wikidata.org/wiki/Q2615472) |
| Mexican Revolution | [United States](https://www.wikidata.org/wiki/Q30) | 1918–1919 | Nogales and Ciudad Juárez border fighting [Q4870753](https://www.wikidata.org/wiki/Q4870753) |
| World War I | [Kingdom of Serbia](https://www.wikidata.org/wiki/Q241748) | 1914–1918 | Serbian campaign [Q841559](https://www.wikidata.org/wiki/Q841559) and Serbian army in exile |
| World War I | [Empire of Japan](https://www.wikidata.org/wiki/Q188712) | 1914–1918 | Japan P463 [Q215669](https://www.wikidata.org/wiki/Q215669) and siege of Tsingtao |
| World War I | [Canada](https://www.wikidata.org/wiki/Q16) | 1914–1918 | Canadian Expeditionary Force including [Q911448](https://www.wikidata.org/wiki/Q911448) |
| World War I | [Dominion of New Zealand](https://www.wikidata.org/wiki/Q2594990) | 1914–1918 | New Zealand Expeditionary Force including [Q1144824](https://www.wikidata.org/wiki/Q1144824) |
| World War I | [Union of South Africa](https://www.wikidata.org/wiki/Q193619) | 1914–1918 | South African campaigns [Q105409402](https://www.wikidata.org/wiki/Q105409402) |
| Russian Civil War | [Latvia](https://www.wikidata.org/wiki/Q211) | 1918–1920 | Latvian government in [Q543042](https://www.wikidata.org/wiki/Q543042) |
| Russian Civil War | [United States](https://www.wikidata.org/wiki/Q30) | 1918–1920 | North Russia and Siberia [Q2001082](https://www.wikidata.org/wiki/Q2001082) |
| Russian Civil War | [United Kingdom of Great Britain and Ireland](https://www.wikidata.org/wiki/Q174193) | 1918–1920 | British intervention [Q2001082](https://www.wikidata.org/wiki/Q2001082) |
| Russian Civil War | [French Third Republic](https://www.wikidata.org/wiki/Q70802) | 1918–1919 | Black Sea and northern intervention [Q2001082](https://www.wikidata.org/wiki/Q2001082) |
| Russian Civil War | [Empire of Japan](https://www.wikidata.org/wiki/Q188712) | 1918–1922 | Siberian intervention [Q658598](https://www.wikidata.org/wiki/Q658598) |
| Russian Civil War | [Kingdom of Greece](https://www.wikidata.org/wiki/Q209065) | 1919 | Greek expedition to southern Russia [Q2001082](https://www.wikidata.org/wiki/Q2001082) |
| Russian Civil War | [Czechoslovakia](https://www.wikidata.org/wiki/Q33946) | 1918–1920 | Czechoslovak Legion evacuation [Q2001082](https://www.wikidata.org/wiki/Q2001082) |
| Iraqi revolt of 1920 | [United Kingdom](https://www.wikidata.org/wiki/Q145) | 1920 | British suppression of Iraqi revolt [Q616851](https://www.wikidata.org/wiki/Q616851) |
| Irish Civil War | [Ireland](https://www.wikidata.org/wiki/Q27) | 1922–1923 | Free State National Army [Q748042](https://www.wikidata.org/wiki/Q748042) |
| Khost rebellion of 1924–1925 | [Afghanistan](https://www.wikidata.org/wiki/Q889) | 1924–1925 | Afghan government against Khost rebels [Q6402599](https://www.wikidata.org/wiki/Q6402599) |
| Great Syrian Revolt | [French Third Republic](https://www.wikidata.org/wiki/Q70802) | 1925–1927 | French mandate forces [Q1968718](https://www.wikidata.org/wiki/Q1968718) |
| Cristero War | [Mexico](https://www.wikidata.org/wiki/Q96) | 1926–1929 | Federal forces against Cristeros [Q279662](https://www.wikidata.org/wiki/Q279662) |
| Colombian-Peruvian War | [Colombia](https://www.wikidata.org/wiki/Q739) | 1932–1933 | Colombia fought for Leticia [Q1536533](https://www.wikidata.org/wiki/Q1536533) |
| Colombian-Peruvian War | [Peru](https://www.wikidata.org/wiki/Q419) | 1932–1933 | Peru fought for Leticia [Q1536533](https://www.wikidata.org/wiki/Q1536533) |
| Spanish Civil War | [Second Spanish Republic](https://www.wikidata.org/wiki/Q178038) | 1936–1939 | Republican government forces [Q3456351](https://www.wikidata.org/wiki/Q3456351) |
| 1936–1939 Arab revolt in Palestine | [United Kingdom](https://www.wikidata.org/wiki/Q145) | 1936–1939 | British forces against Arab insurgents [Q46057](https://www.wikidata.org/wiki/Q46057) |
| Islamic rebellion in Xinjiang (1937) | [Republic of China](https://www.wikidata.org/wiki/Q13426199) | 1937 | Xinjiang provincial government [Q4124953](https://www.wikidata.org/wiki/Q4124953) |
| Islamic rebellion in Xinjiang (1937) | [Soviet Union](https://www.wikidata.org/wiki/Q15180) | 1937 | Soviet intervention in Xinjiang [Q6082785](https://www.wikidata.org/wiki/Q6082785) |
| World War II | [Denmark](https://www.wikidata.org/wiki/Q35) | 1940 | Danish resistance to invasion [Q150939](https://www.wikidata.org/wiki/Q150939) |
| World War II | [Nepal](https://www.wikidata.org/wiki/Q837) | 1944 | Nepalese forces named at Kohima [Q383614](https://www.wikidata.org/wiki/Q383614) |
| World War II | [Mongolian People's Republic](https://www.wikidata.org/wiki/Q212056) | 1945 | Soviet–Japanese War [Q220602](https://www.wikidata.org/wiki/Q220602) |
| Italian invasion of Albania | [Albanian Kingdom](https://www.wikidata.org/wiki/Q777147) | 1939 | Albanian resistance to April invasion [Q74109](https://www.wikidata.org/wiki/Q74109) |
| Italian invasion of Albania | [Kingdom of Italy](https://www.wikidata.org/wiki/Q172579) | 1939 | Italian invasion in April [Q74109](https://www.wikidata.org/wiki/Q74109) |
| Vietnamese Civil War of 1789–1802 | [Tây Sơn dynasty](https://www.wikidata.org/wiki/Q1034173) | 1800–1802 | Tây Sơn forces until the fall of Hanoi |
| Vietnamese Civil War of 1789–1802 | [Nguyen dynasty](https://www.wikidata.org/wiki/Q6500483) | 1802 | Nguyễn dynasty established in the final campaign |
| War of the Second Coalition | [Habsburg monarchy](https://www.wikidata.org/wiki/Q153136) | 1800–1801 | Austrian army until Lunéville |
| White Lotus Rebellion | [Qing dynasty](https://www.wikidata.org/wiki/Q8733) | 1800–1804 | Qing suppression of the White Lotus |
| Napoleonic Wars | [French First Republic](https://www.wikidata.org/wiki/Q58296) | 1803–1804 | Renewal of war with Britain |
| Napoleonic Wars | [Kingdom of Bavaria](https://www.wikidata.org/wiki/Q154195) | 1805–1815 | Bavarian army from the Ulm campaign through the French invasion of 1815 |
| Napoleonic Wars | [Kingdom of Württemberg](https://www.wikidata.org/wiki/Q159631) | 1806–1815 | German contingents on both sides including Russia and the final invasion of France |
| Napoleonic Wars | [Grand Duchy of Baden](https://www.wikidata.org/wiki/Q186320) | 1806–1815 | German contingents on both sides including Russia and the final invasion of France |
| Napoleonic Wars | [Kingdom of Saxony](https://www.wikidata.org/wiki/Q153015) | 1806–1814 | Saxon army from Jena to the campaign in France |
| Napoleonic Wars | [Duchy of Warsaw](https://www.wikidata.org/wiki/Q152115) | 1807–1813 | Polish forces through Leipzig |
| Napoleonic Wars | [Kingdom of Westphalia](https://www.wikidata.org/wiki/Q153943) | 1808–1813 | Westphalian contingents in Spain and Russia |
| Napoleonic Wars | [Batavian Republic](https://www.wikidata.org/wiki/Q188553) | 1803–1806 | Dutch participation until the Kingdom of Holland |
| Napoleonic Wars | [Kingdom of Holland](https://www.wikidata.org/wiki/Q212278) | 1806–1810 | Dutch troops and naval action until annexation |
| First Serbian Uprising | [Ottoman Empire](https://www.wikidata.org/wiki/Q12560) | 1804–1813 | Ottoman forces and Serbian insurgent government |
| First Serbian Uprising | [Revolutionary Serbia](https://www.wikidata.org/wiki/Q16086793) | 1804–1813 | Ottoman forces and Serbian insurgent government |
| Eighth Russo-Turkish War | [Russian Empire](https://www.wikidata.org/wiki/Q34266) | 1806–1812 | Russian and Ottoman armies before the Treaty of Bucharest |
| Eighth Russo-Turkish War | [Ottoman Empire](https://www.wikidata.org/wiki/Q12560) | 1806–1812 | Russian and Ottoman armies before the Treaty of Bucharest |
| Spanish American wars of independence | [Congress of Chilpancingo](https://www.wikidata.org/wiki/Q2532976) | 1813–1815 | Mexican insurgent government until dissolution by Terán |
| Spanish American wars of independence | [Mexico](https://www.wikidata.org/wiki/Q96) | 1823–1825 | San Juan de Ulúa and the Barradas expedition |
| Spanish American wars of independence | [Mexico](https://www.wikidata.org/wiki/Q96) | 1829 | San Juan de Ulúa and the Barradas expedition |
| Spanish American wars of independence | [First Republic of Venezuela](https://www.wikidata.org/wiki/Q8935) | 1811–1812 | First Venezuelan republic |
| Spanish American wars of independence | [Second Republic of Venezuela](https://www.wikidata.org/wiki/Q8950) | 1813–1814 | Second Venezuelan republic |
| Ottoman–Wahhabi war | [Ottoman Empire](https://www.wikidata.org/wiki/Q12560) | 1811–1818 | Ottoman campaign by Muhammad Ali against Diriyah |
| Ottoman–Wahhabi war | [Egypt eyalet](https://www.wikidata.org/wiki/Q491507) | 1811–1818 | Ottoman campaign by Muhammad Ali against Diriyah |
| Ottoman–Wahhabi war | [First Saudi State](https://www.wikidata.org/wiki/Q146871) | 1811–1818 | Ottoman campaign by Muhammad Ali against Diriyah |
| Second Serbian Uprising | [Ottoman Empire](https://www.wikidata.org/wiki/Q12560) | 1815 | Fighting ended in 1815 before the autonomy settlement |
| Second Serbian Uprising | [Revolutionary Serbia](https://www.wikidata.org/wiki/Q16086793) | 1815 | Fighting ended in 1815 before the autonomy settlement |
| Greek War of Independence | [United Kingdom of Great Britain and Ireland](https://www.wikidata.org/wiki/Q174193) | 1827 | Navarino intervention |
| Greek War of Independence | [Russian Empire](https://www.wikidata.org/wiki/Q34266) | 1827 | Navarino intervention |
| Greek War of Independence | [France](https://www.wikidata.org/wiki/Q142) | 1827–1828 | Navarino and Morea expedition |
| Royalist War | [Spain](https://www.wikidata.org/wiki/Q29) | 1822–1823 | Spanish constitutional government |
| Brazilian War of Independence | [Kingdom of Portugal](https://www.wikidata.org/wiki/Q45670) | 1822–1824 | Portuguese garrisons and resistance |
| First Anglo-Burmese War | [East India Company](https://www.wikidata.org/wiki/Q83164) | 1824–1826 | Company armies |
| First Central American Civil War | [Federal Republic of Central America](https://www.wikidata.org/wiki/Q190025) | 1826–1829 | Federal army against provincial forces |
| Liberal Wars | [Kingdom of Portugal](https://www.wikidata.org/wiki/Q45670) | 1828–1834 | Miguelite and constitutional governments |
| 1828 Peruvian–Bolivian War | [Peru](https://www.wikidata.org/wiki/Q419) | 1828 | Peruvian invasion and Bolivian forces |
| 1828 Peruvian–Bolivian War | [Bolivia](https://www.wikidata.org/wiki/Q750) | 1828 | Peruvian invasion and Bolivian forces |
| Chilean Civil War of 1829-1830 | [Chile](https://www.wikidata.org/wiki/Q298) | 1829–1830 | Chilean factions at Ochagavía and Lircay |
| French conquest of Algeria | [Regency of Algiers](https://www.wikidata.org/wiki/Q3045696) | 1830 | Regency until the capitulation of Algiers |
| November Uprising | [Polish National Government](https://www.wikidata.org/wiki/Q3773905) | 1831 | Insurrectionary government in Warsaw |
| First Egyptian-Ottoman War | [Egypt eyalet](https://www.wikidata.org/wiki/Q491507) | 1831–1833 | Egyptian invasion of Ottoman Syria and Anatolia |
| First Egyptian-Ottoman War | [Ottoman Empire](https://www.wikidata.org/wiki/Q12560) | 1831–1833 | Egyptian invasion of Ottoman Syria and Anatolia |
| First Carlist War | [Spain](https://www.wikidata.org/wiki/Q29) | 1833–1840 | Spanish government against Carlists |
| First Carlist War | [Kingdom of Portugal](https://www.wikidata.org/wiki/Q45670) | 1835–1837 | Portuguese auxiliary division |
| First Anglo-Afghan War | [East India Company](https://www.wikidata.org/wiki/Q83164) | 1839–1842 | Company Army of the Indus |
| Uruguayan Civil War | [Uruguay](https://www.wikidata.org/wiki/Q77) | 1839–1851 | Rival Uruguayan administrations |
| Uruguayan Civil War | [Argentine Confederation](https://www.wikidata.org/wiki/Q832554) | 1843–1851 | Argentine support in the siege of Montevideo |
| Uruguayan Civil War | [United Kingdom of Great Britain and Ireland](https://www.wikidata.org/wiki/Q174193) | 1845–1846 | Anglo-French combat on the Paraná |
| Uruguayan Civil War | [France](https://www.wikidata.org/wiki/Q142) | 1845–1846 | Anglo-French combat on the Paraná |
| Sino-Sikh War | [Qing dynasty](https://www.wikidata.org/wiki/Q8733) | 1841–1842 | Qing and Sikh forces in Ladakh and Tibet |
| Sino-Sikh War | [Sikh Empire](https://www.wikidata.org/wiki/Q83572) | 1841–1842 | Qing and Sikh forces in Ladakh and Tibet |
| Second Carlist War | [Spain](https://www.wikidata.org/wiki/Q29) | 1846–1849 | Government campaign in Catalonia |
| Sonderbund War | [Switzerland](https://www.wikidata.org/wiki/Q39) | 1847 | Swiss federal army |
| Second Anglo-Sikh war | [Sikh Empire](https://www.wikidata.org/wiki/Q83572) | 1848–1849 | Sikh and Company armies |
| Second Anglo-Sikh war | [East India Company](https://www.wikidata.org/wiki/Q83164) | 1848–1849 | Sikh and Company armies |
| First Schleswig War | [Denmark](https://www.wikidata.org/wiki/Q35) | 1848–1851 | Denmark and Schleswig-Holstein to the dissolution of its army |
| First Schleswig War | [Duchy of Holstein](https://www.wikidata.org/wiki/Q704288) | 1848–1851 | Denmark and Schleswig-Holstein to the dissolution of its army |
| First Schleswig War | [Prussia](https://www.wikidata.org/wiki/Q38872) | 1848–1849 | Prussian campaigns before the Berlin peace |
| Hungarian Revolution of 1848 | [Hungarian State](https://www.wikidata.org/wiki/Q18331029) | 1849 | Russian intervention and independent Hungarian government |
| Eighth Xhosa War | [United Kingdom of Great Britain and Ireland](https://www.wikidata.org/wiki/Q174193) | 1850–1853 | British regulars in the Cape frontier war |
| Taiping Rebellion | [Qing dynasty](https://www.wikidata.org/wiki/Q8733) | 1851–1864 | Qing and Taiping armies |
| Taiping Rebellion | [Taiping Heavenly Kingdom](https://www.wikidata.org/wiki/Q3486676) | 1851–1864 | Qing and Taiping armies |
| Taiping Rebellion | [United Kingdom of Great Britain and Ireland](https://www.wikidata.org/wiki/Q174193) | 1862 | Anglo-French expeditions around Shanghai |
| Taiping Rebellion | [Second French Empire](https://www.wikidata.org/wiki/Q71092) | 1862 | Anglo-French expeditions around Shanghai |
| Nian Rebellion | [Qing dynasty](https://www.wikidata.org/wiki/Q8733) | 1851–1868 | Qing government against Nian forces |
| Montenegrin–Ottoman War of 1852–53 | [Principality of Montenegro](https://www.wikidata.org/wiki/Q779011) | 1852–1853 | Principality and Ottoman forces |
| Montenegrin–Ottoman War of 1852–53 | [Ottoman Empire](https://www.wikidata.org/wiki/Q12560) | 1852–1853 | Principality and Ottoman forces |
| Second Anglo-Burmese War | [East India Company](https://www.wikidata.org/wiki/Q83164) | 1852 | Company forces under Godwin |
| Miao rebellion of 1854–73 | [Qing dynasty](https://www.wikidata.org/wiki/Q8733) | 1854–1873 | Qing forces in Guizhou |
| Filibuster War | [Nicaragua](https://www.wikidata.org/wiki/Q811) | 1855–1857 | Nicaraguan factions and Walker government |
| Filibuster War | [Guatemala](https://www.wikidata.org/wiki/Q774) | 1856–1857 | Central American armies against Walker |
| Filibuster War | [Honduras](https://www.wikidata.org/wiki/Q783) | 1856–1857 | Central American armies against Walker |
| Filibuster War | [El Salvador](https://www.wikidata.org/wiki/Q792) | 1856–1857 | Central American armies against Walker |
| Filibuster War | [Costa Rica](https://www.wikidata.org/wiki/Q800) | 1856–1857 | Central American armies against Walker |
| Panthay Rebellion | [Qing dynasty](https://www.wikidata.org/wiki/Q8733) | 1856–1873 | Qing government in Yunnan |
| Indian Mutiny of 1857 | [Mughal Empire](https://www.wikidata.org/wiki/Q33296) | 1857 | Mughal court at Delhi until its capture |
| Reform War | [Mexico](https://www.wikidata.org/wiki/Q96) | 1857–1861 | Rival Mexican governments |
| Ecuadorian–Peruvian War of 1857–1860 | [Ecuador](https://www.wikidata.org/wiki/Q736) | 1858–1860 | Peruvian blockade and Guayaquil campaign |
| Ecuadorian–Peruvian War of 1857–1860 | [Peru](https://www.wikidata.org/wiki/Q419) | 1858–1860 | Peruvian blockade and Guayaquil campaign |
| Federal War | [Venezuela](https://www.wikidata.org/wiki/Q717) | 1859–1863 | Venezuelan federal and centralist forces |
| Second Italian War of Independence | [Kingdom of Sardinia](https://www.wikidata.org/wiki/Q165154) | 1859 | Piedmontese and French armies against Austria |
| Second Italian War of Independence | [Second French Empire](https://www.wikidata.org/wiki/Q71092) | 1859 | Piedmontese and French armies against Austria |
| Second Italian War of Independence | [Austrian Empire](https://www.wikidata.org/wiki/Q131964) | 1859 | Piedmontese and French armies against Austria |
| Montenegrin–Ottoman War of 1861–62 | [Principality of Montenegro](https://www.wikidata.org/wiki/Q779011) | 1861–1862 | Ottoman campaign against Montenegro |
| Montenegrin–Ottoman War of 1861–62 | [Ottoman Empire](https://www.wikidata.org/wiki/Q12560) | 1861–1862 | Ottoman campaign against Montenegro |
| Transvaal Civil War | [South African Republic](https://www.wikidata.org/wiki/Q550374) | 1862–1864 | Rival Transvaal commands |
| January Uprising | [Russian Empire](https://www.wikidata.org/wiki/Q34266) | 1863–1864 | Russian suppression of Polish insurrection |
| Invasion of the Waikato | [United Kingdom of Great Britain and Ireland](https://www.wikidata.org/wiki/Q174193) | 1863–1864 | Imperial regulars in the Waikato |
| Austro-Prussian War | [Prussia](https://www.wikidata.org/wiki/Q38872) | 1866 | German armies on both sides of the Seven Weeks War |
| Austro-Prussian War | [Kingdom of Bavaria](https://www.wikidata.org/wiki/Q154195) | 1866 | German armies on both sides of the Seven Weeks War |
| Austro-Prussian War | [Kingdom of Württemberg](https://www.wikidata.org/wiki/Q159631) | 1866 | German armies on both sides of the Seven Weeks War |
| Austro-Prussian War | [Grand Duchy of Baden](https://www.wikidata.org/wiki/Q186320) | 1866 | German armies on both sides of the Seven Weeks War |
| Austro-Prussian War | [Kingdom of Saxony](https://www.wikidata.org/wiki/Q153015) | 1866 | German armies on both sides of the Seven Weeks War |
| Austro-Prussian War | [Kingdom of Hanover](https://www.wikidata.org/wiki/Q164079) | 1866 | German armies on both sides of the Seven Weeks War |
| Third Carlist War | [Spain](https://www.wikidata.org/wiki/Q29) | 1872–1876 | Spanish government through the restoration |
| Aceh War | [Aceh Sultanate](https://www.wikidata.org/wiki/Q1061057) | 1873–1885 | Aceh Sultanate while separately drawn |
| Herzegovina Uprising | [Ottoman Empire](https://www.wikidata.org/wiki/Q12560) | 1875–1878 | Ottoman suppression in Herzegovina |
| Montenegrin–Ottoman War of 1876–78 | [Principality of Montenegro](https://www.wikidata.org/wiki/Q779011) | 1876 | Later fighting joins the 1877–1878 Russo-Turkish War [Q174205](https://www.wikidata.org/wiki/Q174205) |
| Montenegrin–Ottoman War of 1876–78 | [Ottoman Empire](https://www.wikidata.org/wiki/Q12560) | 1876 | Later fighting joins the 1877–1878 Russo-Turkish War [Q174205](https://www.wikidata.org/wiki/Q174205) |
| Colombian Civil War of 1876 | [United States of Colombia](https://www.wikidata.org/wiki/Q1061488) | 1876–1877 | Federal forces against Conservatives |
| Tenth Russo-Turkish War | [Principality of Serbia](https://www.wikidata.org/wiki/Q684030) | 1877–1878 | Serbian return and Montenegrin campaigns |
| Tenth Russo-Turkish War | [Principality of Montenegro](https://www.wikidata.org/wiki/Q779011) | 1877–1878 | Serbian return and Montenegrin campaigns |
| Mahdist War | [Khedivate of Egypt](https://www.wikidata.org/wiki/Q127861) | 1881–1885 | Khedival forces before the border transition |
| Anglo-Egyptian War | [Khedivate of Egypt](https://www.wikidata.org/wiki/Q127861) | 1882 | Egyptian army under Urabi |
| Barrios' War of Reunification | [Guatemala](https://www.wikidata.org/wiki/Q774) | 1885 | Guatemala and allied Honduran forces against El Salvador |
| Barrios' War of Reunification | [El Salvador](https://www.wikidata.org/wiki/Q792) | 1885 | Guatemala and allied Honduran forces against El Salvador |
| Barrios' War of Reunification | [Honduras](https://www.wikidata.org/wiki/Q783) | 1885 | Guatemala and allied Honduran forces against El Salvador |
| North-West Rebellion | [Canada](https://www.wikidata.org/wiki/Q16) | 1885 | Canadian militia against the provisional government |
| Abushiri Revolt | [German Empire](https://www.wikidata.org/wiki/Q43287) | 1888–1889 | German naval and colonial troops |
| First Franco-Dahomean War | [French Third Republic](https://www.wikidata.org/wiki/Q70802) | 1890 | French expedition against Dahomey |
| Anglo-Manipur War | [United Kingdom of Great Britain and Ireland](https://www.wikidata.org/wiki/Q174193) | 1891 | British expedition to Manipur |
| Chilean Civil War of 1891 | [Chile](https://www.wikidata.org/wiki/Q298) | 1891 | Chilean army and congressional navy |
| Federalist Riograndense Revolution | [First Brazilian Republic](https://www.wikidata.org/wiki/Q2414171) | 1893–1895 | Brazilian federal government |
| War of Canudos | [First Brazilian Republic](https://www.wikidata.org/wiki/Q2414171) | 1896–1897 | Republican expeditions began in 1896 |
| Donghak Peasant Revolution | [Joseon](https://www.wikidata.org/wiki/Q28179) | 1894–1895 | Joseon and Japanese troops suppressing Donghak |
| Donghak Peasant Revolution | [Empire of Japan](https://www.wikidata.org/wiki/Q188712) | 1894–1895 | Joseon and Japanese troops suppressing Donghak |
| Dungan revolt (1895–1896) | [Qing dynasty](https://www.wikidata.org/wiki/Q8733) | 1895–1896 | Qing armies in Gansu and Qinghai |
| Benin Expedition of 1897 | [United Kingdom of Great Britain and Ireland](https://www.wikidata.org/wiki/Q174193) | 1897 | Royal Navy expedition under Rawson |
| Tirah Campaign | [United Kingdom of Great Britain and Ireland](https://www.wikidata.org/wiki/Q174193) | 1897–1898 | British and Indian regiments in Tirah |
| Bolivian Civil War | [Bolivia](https://www.wikidata.org/wiki/Q750) | 1898–1899 | Bolivian government and federalists |
| Haitian Revolution | [French First Republic](https://www.wikidata.org/wiki/Q58296) | 1802–1803 | Leclerc expedition and French withdrawal |
| Haitian Revolution | [Saint-Domingue](https://www.wikidata.org/wiki/Q861551) | 1802–1803 | Saint-Domingue forces fighting France |
| Belgian Revolution | [Belgium](https://www.wikidata.org/wiki/Q31) | 1830–1831 | Belgian provisional government and Dutch forces |
| Belgian Revolution | [United Kingdom of the Netherlands](https://www.wikidata.org/wiki/Q15864) | 1830–1831 | Belgian provisional government and Dutch forces |
| Belgian Revolution | [July Monarchy](https://www.wikidata.org/wiki/Q58202) | 1831 | French intervention during the Ten Days campaign |
| Expedition of the Thousand | [Kingdom of Sardinia](https://www.wikidata.org/wiki/Q165154) | 1860–1861 | Piedmontese regulars against the Two Sicilies through Gaeta |
| Expedition of the Thousand | [Kingdom of the Two Sicilies](https://www.wikidata.org/wiki/Q180393) | 1860–1861 | Piedmontese regulars against the Two Sicilies through Gaeta |
| Paris Commune | [French Third Republic](https://www.wikidata.org/wiki/Q70802) | 1871 | French government at Versailles |
| French conquest of Tunisia | [Beylik of Tunis](https://www.wikidata.org/wiki/Q4899891) | 1881 | Tunisian resistance to the French invasion |

## Exclusions

All excluded items, including mergers, ordered by the largest available P1120 statement. A dash means no reported figure. The death figures can include civilians. They are neither summed nor used as annual battle deaths.

| Wikidata | Candidate | Deaths | Reason |
|---|---|---:|---|
| [Q2742886](https://www.wikidata.org/wiki/Q2742886) | Lithuanian Wars of Independence | 38000 | Lithuanian wars is a series. Keep individual wars with their own dates |
| [Q1327772](https://www.wikidata.org/wiki/Q1327772) | Dersim massacre | 13160 | Dersim massacre. Fatalities include civilians and the item has no state participants |
| [Q132131325](https://www.wikidata.org/wiki/Q132131325) | German military expedition against Mankon and Bafut | 1062 | no English article |
| [Q99542627](https://www.wikidata.org/wiki/Q99542627) | Arbegnoch rebellion of 1939 | 924 | <2 mapped states and P1120 missing or <1,000 |
| [Q25664002](https://www.wikidata.org/wiki/Q25664002) | Q25664002 | 300 | no English article |
| [Q313329](https://www.wikidata.org/wiki/Q313329) | Spartacist uprising | 200 | <2 mapped states and P1120 missing or <1,000 |
| [Q687490](https://www.wikidata.org/wiki/Q687490) | Bava-Beccaris Massacre | 80 | <2 mapped states and P1120 missing or <1,000 |
| [Q139381350](https://www.wikidata.org/wiki/Q139381350) | July 1936 coup d'état in Cartagena | 2 | no English article |
| [Q26257664](https://www.wikidata.org/wiki/Q26257664) | Vichuga Uprising | 1 | no English article |
| [Q125918324](https://www.wikidata.org/wiki/Q125918324) | 1809 Santa Cruz de la Sierra uprising | — | no English article |
| [Q28708702](https://www.wikidata.org/wiki/Q28708702) | 1810 Menorcan revolt | — | no English article |
| [Q3119011](https://www.wikidata.org/wiki/Q3119011) | 1815 War in Vendée and Chouannerie | — | no English article |
| [Q3119014](https://www.wikidata.org/wiki/Q3119014) | 1832 War in the Vendée and Chouannerie | — | no English article |
| [Q4554418](https://www.wikidata.org/wiki/Q4554418) | 1835–1858 revolt in Ottoman Tripolitania | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4554486](https://www.wikidata.org/wiki/Q4554486) | 1838 Druze revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4554590](https://www.wikidata.org/wiki/Q4554590) | 1841 rebellion in Guria | — | <2 mapped states and P1120 missing or <1,000 |
| [Q130474831](https://www.wikidata.org/wiki/Q130474831) | 1844 Cartagena uprising | — | no English article |
| [Q11945465](https://www.wikidata.org/wiki/Q11945465) | 1845 Catalan conscription revolt | — | no English article |
| [Q5887710](https://www.wikidata.org/wiki/Q5887710) | 1848–1856 Argentine Civil War | — | no English article |
| [Q17156269](https://www.wikidata.org/wiki/Q17156269) | 1854 Macedonian rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q28503088](https://www.wikidata.org/wiki/Q28503088) | 1855 Carlist uprising | — | no English article |
| [Q579577](https://www.wikidata.org/wiki/Q579577) | 1859 Perugia uprising | — | part of Second Italian War of Independence (Q540978) |
| [Q3772246](https://www.wikidata.org/wiki/Q3772246) | 1860 civil conflict in Mount Lebanon and Damascus | — | <2 mapped states and P1120 missing or <1,000 |
| [Q58895491](https://www.wikidata.org/wiki/Q58895491) | 1867 Macedonian rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q28503485](https://www.wikidata.org/wiki/Q28503485) | 1869 Carlist uprising | — | no English article |
| [Q12277460](https://www.wikidata.org/wiki/Q12277460) | 1878 Macedonian rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q12019518](https://www.wikidata.org/wiki/Q12019518) | 1882 Herzegovina uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4556915](https://www.wikidata.org/wiki/Q4556915) | 1895 Counter-Revolution in Hawaii | — | <2 mapped states and P1120 missing or <1,000 |
| [Q16737770](https://www.wikidata.org/wiki/Q16737770) | 1896–1897 Macedonian Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q85720836](https://www.wikidata.org/wiki/Q85720836) | 1904–1905 uprising in Madagascar | — | <2 mapped states and P1120 missing or <1,000 |
| [Q65077988](https://www.wikidata.org/wiki/Q65077988) | 1911 Paraguayan Civil War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q87906540](https://www.wikidata.org/wiki/Q87906540) | 1913 Euphrates rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q22249185](https://www.wikidata.org/wiki/Q22249185) | 1917 Kanak revolt | — | no English article |
| [Q4560689](https://www.wikidata.org/wiki/Q4560689) | 1919 Syrian Revolt | — | part of Franco-Syrian War (Q2992403) |
| [Q4560844](https://www.wikidata.org/wiki/Q4560844) | 1920 Jabal al-Gharbi Civil War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2919984](https://www.wikidata.org/wiki/Q2919984) | 1921 Svanetian Uprising | — | part of Russian Civil War (Q79911) |
| [Q11514810](https://www.wikidata.org/wiki/Q11514810) | 1925 Hama uprising | — | part of Great Syrian Revolt (Q1968718) |
| [Q142177102](https://www.wikidata.org/wiki/Q142177102) | 1926 communist uprising in Java | — | <2 mapped states and P1120 missing or <1,000 |
| [Q114413755](https://www.wikidata.org/wiki/Q114413755) | 1929 Vela de Coro invasion | — | no English article |
| [Q1094043](https://www.wikidata.org/wiki/Q1094043) | 1931 Cyprus revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q68006695](https://www.wikidata.org/wiki/Q68006695) | 1931 Saudi–Yemeni border skirmish | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4502042](https://www.wikidata.org/wiki/Q4502042) | 1932 armed uprising in Mongolia | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4563705](https://www.wikidata.org/wiki/Q4563705) | 1935–1936 Iraqi Shia revolts | — | <2 mapped states and P1120 missing or <1,000 |
| [Q150812](https://www.wikidata.org/wiki/Q150812) | 1939 Invasion of Poland | — | part of World War II (Q362) |
| [Q4565206](https://www.wikidata.org/wiki/Q4565206) | 1943 Barzani revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q85850081](https://www.wikidata.org/wiki/Q85850081) | 1945 Hazara Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1132835](https://www.wikidata.org/wiki/Q1132835) | 1946 Iran crisis | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2073490](https://www.wikidata.org/wiki/Q2073490) | 31 March Incident | — | <2 mapped states and P1120 missing or <1,000 |
| [Q142642613](https://www.wikidata.org/wiki/Q142642613) | Abu Jummayza's uprising | — | part of Mahdist War (Q31944) |
| [Q6102364](https://www.wikidata.org/wiki/Q6102364) | Acayucan Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2606574](https://www.wikidata.org/wiki/Q2606574) | Acre War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4211700](https://www.wikidata.org/wiki/Q4211700) | Actions in Inner Mongolia | — | <2 mapped states and P1120 missing or <1,000 |
| [Q137339918](https://www.wikidata.org/wiki/Q137339918) | Adamawa Wars | — | series of wars |
| [Q4688008](https://www.wikidata.org/wiki/Q4688008) | Aerial engagements of the Second Sino-Japanese War | — | part of Second Sino-Japanese War (Q170314) |
| [Q108695974](https://www.wikidata.org/wiki/Q108695974) | Afghan Civil War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q139073891](https://www.wikidata.org/wiki/Q139073891) | Afghan Civil War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q120468005](https://www.wikidata.org/wiki/Q120468005) | Afghan Conquest of Balkh | — | <2 mapped states and P1120 missing or <1,000 |
| [Q122182060](https://www.wikidata.org/wiki/Q122182060) | Afghan Conquest of Kunduz | — | <2 mapped states and P1120 missing or <1,000 |
| [Q66310588](https://www.wikidata.org/wiki/Q66310588) | Afghan tribal revolts of 1944–1947 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4689049](https://www.wikidata.org/wiki/Q4689049) | Afghan–Sikh Wars | — | series of wars |
| [Q4695762](https://www.wikidata.org/wiki/Q4695762) | Ahmed Barzani revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q16350587](https://www.wikidata.org/wiki/Q16350587) | Aizpute War | — | no English article |
| [Q134113531](https://www.wikidata.org/wiki/Q134113531) | Alajuela uprising | — | no English article |
| [Q16487947](https://www.wikidata.org/wiki/Q16487947) | Alakat Rebellion | — | no English article |
| [Q131724619](https://www.wikidata.org/wiki/Q131724619) | Albanian Civil War | — | part of World War II (Q362) |
| [Q18712737](https://www.wikidata.org/wiki/Q18712737) | Albanian revolt of 1845 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4709160](https://www.wikidata.org/wiki/Q4709160) | Albanian revolt of 1847 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4709162](https://www.wikidata.org/wiki/Q4709162) | Albanian revolts of 1833–1839 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q13041162](https://www.wikidata.org/wiki/Q13041162) | Albanian uprisings in the Ottoman Empire | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6100688](https://www.wikidata.org/wiki/Q6100688) | Alemdar Incident | — | no English article |
| [Q12203897](https://www.wikidata.org/wiki/Q12203897) | Algerian popular resistance against French invasion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q137710627](https://www.wikidata.org/wiki/Q137710627) | Ali Batı Revolt | — | part of Turkish War of Independence (Q234738) |
| [Q67944962](https://www.wikidata.org/wiki/Q67944962) | Alizai rebellion of 1923 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2995631](https://www.wikidata.org/wiki/Q2995631) | Amapá Question | — | <2 mapped states and P1120 missing or <1,000 |
| [Q20616389](https://www.wikidata.org/wiki/Q20616389) | Amatola War | — | no English article |
| [Q28677469](https://www.wikidata.org/wiki/Q28677469) | Ambriz question | — | no English article |
| [Q849680](https://www.wikidata.org/wiki/Q849680) | American Indian Wars | — | American Indian Wars is a series |
| [Q722051](https://www.wikidata.org/wiki/Q722051) | Anglo-Ashanti wars | — | Four separate campaigns with long gaps |
| [Q2248139](https://www.wikidata.org/wiki/Q2248139) | Anglo-Burmese Wars | — | Retain individual Anglo-Burmese wars |
| [Q28162777](https://www.wikidata.org/wiki/Q28162777) | Anglo-Egyptian conquest of Sudan | — | part of Mahdist War (Q31944) |
| [Q4763632](https://www.wikidata.org/wiki/Q4763632) | Anglo-French Wars | — | series of wars |
| [Q696848](https://www.wikidata.org/wiki/Q696848) | Anglo-Iraqi War | — | part of World War II (Q362) |
| [Q4763642](https://www.wikidata.org/wiki/Q4763642) | Anglo-Khasi War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q47608983](https://www.wikidata.org/wiki/Q47608983) | Anglo-Opobo War | — | no English article |
| [Q2441248](https://www.wikidata.org/wiki/Q2441248) | Anglo-Russian War | — | part of Napoleonic Wars (Q78994) |
| [Q541369](https://www.wikidata.org/wiki/Q541369) | Anglo-Soviet invasion of Iran | — | part of World War II (Q362) |
| [Q4065191](https://www.wikidata.org/wiki/Q4065191) | Anglo-Spanish War | — | part of War of the Second Coalition (Q26749) |
| [Q19950012](https://www.wikidata.org/wiki/Q19950012) | Anglo-Spanish War of 1804-1809 | — | no English article |
| [Q1116646](https://www.wikidata.org/wiki/Q1116646) | Anglo-Swedish War | — | No Anglo-Swedish combat in the nominal war |
| [Q31301](https://www.wikidata.org/wiki/Q31301) | Anglo-Turkish War | — | part of Napoleonic Wars (Q78994) |
| [Q126959794](https://www.wikidata.org/wiki/Q126959794) | Anglo-Turkish War (1918–1923) | — | part of Turkish War of Independence (Q234738) |
| [Q141649233](https://www.wikidata.org/wiki/Q141649233) | Anglo-Yemeni War | — | Intermittent Aden border clashes and diplomacy over sixteen years |
| [Q868962](https://www.wikidata.org/wiki/Q868962) | Anti-Fengtian War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q12128040](https://www.wikidata.org/wiki/Q12128040) | Anti-Hetman Uprising | — | part of Ukrainian–Soviet War (Q2419855) |
| [Q4122577](https://www.wikidata.org/wiki/Q4122577) | Anti-Rent War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q58424905](https://www.wikidata.org/wiki/Q58424905) | Anyang Revolt | — | no English article |
| [Q617827](https://www.wikidata.org/wiki/Q617827) | Apache Wars | — | <2 mapped states and P1120 missing or <1,000 |
| [Q28663968](https://www.wikidata.org/wiki/Q28663968) | April Revolution | — | <2 mapped states and P1120 missing or <1,000 |
| [Q239060](https://www.wikidata.org/wiki/Q239060) | Arab Revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q124638953](https://www.wikidata.org/wiki/Q124638953) | Aras War | — | no English article |
| [Q2697981](https://www.wikidata.org/wiki/Q2697981) | Argentine Civil Wars | — | <2 mapped states and P1120 missing or <1,000 |
| [Q617409](https://www.wikidata.org/wiki/Q617409) | Argentine War of Independence | — | part of Spanish American wars of independence (Q1123201) |
| [Q2015687](https://www.wikidata.org/wiki/Q2015687) | Armenian–Azerbaijani War | — | part of World War I (Q361) |
| [Q4795451](https://www.wikidata.org/wiki/Q4795451) | Aro-Ibibio Wars | — | series of wars |
| [Q698312](https://www.wikidata.org/wiki/Q698312) | Aroostook War | — | Aroostook boundary confrontation without a battle |
| [Q4796575](https://www.wikidata.org/wiki/Q4796575) | Arsk Uprising | — | part of Russian Civil War (Q79911) |
| [Q722041](https://www.wikidata.org/wiki/Q722041) | Ashanti–Akim–Akwapim War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q722047](https://www.wikidata.org/wiki/Q722047) | Ashanti–Fante War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q63197581](https://www.wikidata.org/wiki/Q63197581) | Assyrian rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q760629](https://www.wikidata.org/wiki/Q760629) | August Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2889339](https://www.wikidata.org/wiki/Q2889339) | Australian frontier wars | — | Frontier campaigns across a century |
| [Q306123](https://www.wikidata.org/wiki/Q306123) | Austrian Civil War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3800865](https://www.wikidata.org/wiki/Q3800865) | Austrian invasion of the Papal States | — | no English article |
| [Q141248979](https://www.wikidata.org/wiki/Q141248979) | Babanzade Rebellions (1806–1812) | — | <2 mapped states and P1120 missing or <1,000 |
| [Q799801](https://www.wikidata.org/wiki/Q799801) | Bafut Wars | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2880458](https://www.wikidata.org/wiki/Q2880458) | Balaiada | — | <2 mapped states and P1120 missing or <1,000 |
| [Q165725](https://www.wikidata.org/wiki/Q165725) | Balkan Wars | — | series of wars |
| [Q768496](https://www.wikidata.org/wiki/Q768496) | Banana Wars | — | <2 mapped states and P1120 missing or <1,000 |
| [Q56701827](https://www.wikidata.org/wiki/Q56701827) | Banditry in Eastern Bulgaria | — | no English article |
| [Q2321496](https://www.wikidata.org/wiki/Q2321496) | Bannock War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q807741](https://www.wikidata.org/wiki/Q807741) | Barbary Wars | — | Retain the two Barbary wars separately |
| [Q132132698](https://www.wikidata.org/wiki/Q132132698) | Barbary–Portuguese conflicts | — | Barbary campaigns span successive wars |
| [Q56280276](https://www.wikidata.org/wiki/Q56280276) | Barra War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4104041](https://www.wikidata.org/wiki/Q4104041) | Bartholomew's Night in Beijing | — | no English article |
| [Q4126372](https://www.wikidata.org/wiki/Q4126372) | Bashkir rebellion of 1834—1835 | — | no English article |
| [Q255352](https://www.wikidata.org/wiki/Q255352) | Basmachi movement | — | part of World War I (Q361) |
| [Q1348785](https://www.wikidata.org/wiki/Q1348785) | Basuto Gun War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q105578528](https://www.wikidata.org/wiki/Q105578528) | Batak War | — | no English article |
| [Q16243567](https://www.wikidata.org/wiki/Q16243567) | Bathurst War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q339159](https://www.wikidata.org/wiki/Q339159) | Battle of Borneo | — | <2 mapped states and P1120 missing or <1,000 |
| [Q25570036](https://www.wikidata.org/wiki/Q25570036) | Battle of Ceraja and Sllatina | — | no English article |
| [Q107395070](https://www.wikidata.org/wiki/Q107395070) | Battle of Col Moschin | — | no English article |
| [Q2888837](https://www.wikidata.org/wiki/Q2888837) | Battle of Greece | — | part of World War II (Q362) |
| [Q19831524](https://www.wikidata.org/wiki/Q19831524) | Battle of Musa Dagh | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2308326](https://www.wikidata.org/wiki/Q2308326) | Bayreuth bacon uprising | — | no English article |
| [Q4875121](https://www.wikidata.org/wiki/Q4875121) | Bazar Valley Campaign | — | <2 mapped states and P1120 missing or <1,000 |
| [Q56350614](https://www.wikidata.org/wiki/Q56350614) | Beberibe Convention | — | <2 mapped states and P1120 missing or <1,000 |
| [Q120801227](https://www.wikidata.org/wiki/Q120801227) | Belgian–Dutch War | — | no English article |
| [Q12444297](https://www.wikidata.org/wiki/Q12444297) | Bhumij Revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q855099](https://www.wikidata.org/wiki/Q855099) | Bhumkal | — | no English article |
| [Q56321141](https://www.wikidata.org/wiki/Q56321141) | Binamo-Panyeu War | — | no English article |
| [Q85850270](https://www.wikidata.org/wiki/Q85850270) | Bitlis uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q85850271](https://www.wikidata.org/wiki/Q85850271) | Bitlis uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4920891](https://www.wikidata.org/wiki/Q4920891) | Black Hawk War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4921256](https://www.wikidata.org/wiki/Q4921256) | Black May | — | <2 mapped states and P1120 missing or <1,000 |
| [Q667203](https://www.wikidata.org/wiki/Q667203) | Blood Hole Massacre | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3870643](https://www.wikidata.org/wiki/Q3870643) | Bloody Christmas | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4929666](https://www.wikidata.org/wiki/Q4929666) | Blue Revolution | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4930681](https://www.wikidata.org/wiki/Q4930681) | Bluff War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q889182](https://www.wikidata.org/wiki/Q889182) | Bockenkrieg | — | <2 mapped states and P1120 missing or <1,000 |
| [Q106547395](https://www.wikidata.org/wiki/Q106547395) | Bolama question | — | <2 mapped states and P1120 missing or <1,000 |
| [Q68475](https://www.wikidata.org/wiki/Q68475) | Bolivian War of Independence | — | part of Spanish American wars of independence (Q1123201) |
| [Q11702346](https://www.wikidata.org/wiki/Q11702346) | Boné Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6134827](https://www.wikidata.org/wiki/Q6134827) | Borges' autonomist uprising in Santiago del Estero | — | no English article |
| [Q2586110](https://www.wikidata.org/wiki/Q2586110) | Bosnian uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q113496908](https://www.wikidata.org/wiki/Q113496908) | Boumaza Revolution | — | no English article |
| [Q4147516](https://www.wikidata.org/wiki/Q4147516) | British campaign in the Baltic | — | part of Russian Civil War (Q79911) |
| [Q89640491](https://www.wikidata.org/wiki/Q89640491) | British campaigns against the Al-Qasimi | — | no English article |
| [Q592550](https://www.wikidata.org/wiki/Q592550) | British expedition to Tibet | — | <2 mapped states and P1120 missing or <1,000 |
| [Q587151](https://www.wikidata.org/wiki/Q587151) | British invasions of the River Plate | — | part of Napoleonic Wars (Q78994) |
| [Q141453941](https://www.wikidata.org/wiki/Q141453941) | British-Finnish War | — | no English article |
| [Q3395274](https://www.wikidata.org/wiki/Q3395274) | Brsjak Revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4985764](https://www.wikidata.org/wiki/Q4985764) | Buffalo Hunters' War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q51716525](https://www.wikidata.org/wiki/Q51716525) | Bukovyna Peasant Uprising 1848-1849 | — | no English article |
| [Q4999449](https://www.wikidata.org/wiki/Q4999449) | Burmese invasions of Assam | — | <2 mapped states and P1120 missing or <1,000 |
| [Q104843541](https://www.wikidata.org/wiki/Q104843541) | Burmese–Siamese War of 1802-1805 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4116387](https://www.wikidata.org/wiki/Q4116387) | Burmese–Siamese Wars | — | series of wars |
| [Q16967004](https://www.wikidata.org/wiki/Q16967004) | California Indian Wars | — | series of wars |
| [Q141426292](https://www.wikidata.org/wiki/Q141426292) | California revolt of 1836 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q126874103](https://www.wikidata.org/wiki/Q126874103) | Campaign of Kabylia | — | no English article |
| [Q5033910](https://www.wikidata.org/wiki/Q5033910) | Canton Merchant Volunteers Corps Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4125](https://www.wikidata.org/wiki/Q4125) | Canut revolts | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3491701](https://www.wikidata.org/wiki/Q3491701) | Carlist landing in La Ràpita | — | no English article |
| [Q1178424](https://www.wikidata.org/wiki/Q1178424) | Carlist Wars | — | series of wars |
| [Q2070956](https://www.wikidata.org/wiki/Q2070956) | Carpathian Sich | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4216153](https://www.wikidata.org/wiki/Q4216153) | Cartagena Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q611027](https://www.wikidata.org/wiki/Q611027) | Castellammarese War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q115514014](https://www.wikidata.org/wiki/Q115514014) | Cauca War | — | no English article |
| [Q1052060](https://www.wikidata.org/wiki/Q1052060) | Cayuse War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q717809](https://www.wikidata.org/wiki/Q717809) | Central Plains War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q133821317](https://www.wikidata.org/wiki/Q133821317) | Chambelona War | — | Chambelona revolt. US forces protected property rather than fighting rebels |
| [Q14947002](https://www.wikidata.org/wiki/Q14947002) | Chechen–Russian conflict | — | Chechen–Russian conflict spans multiple wars and peacetime |
| [Q4126370](https://www.wikidata.org/wiki/Q4126370) | Chernigov Regiment revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q67206124](https://www.wikidata.org/wiki/Q67206124) | Chesapeake campaign | — | part of War of 1812 (Q26013) |
| [Q11621222](https://www.wikidata.org/wiki/Q11621222) | Chiang-Gui Wars | — | series of wars |
| [Q16573180](https://www.wikidata.org/wiki/Q16573180) | Chile Chico War | — | no English article |
| [Q4516015](https://www.wikidata.org/wiki/Q4516015) | Chimurenga | — | <2 mapped states and P1120 missing or <1,000 |
| [Q17039254](https://www.wikidata.org/wiki/Q17039254) | Chinese Miners' Revolt at Bau | — | <2 mapped states and P1120 missing or <1,000 |
| [Q27733417](https://www.wikidata.org/wiki/Q27733417) | Chișinău railway station shooting, 6 January 1918 | — | no English article |
| [Q249960](https://www.wikidata.org/wiki/Q249960) | Chouannerie | — | <2 mapped states and P1120 missing or <1,000 |
| [Q112136172](https://www.wikidata.org/wiki/Q112136172) | Chuar Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5116140](https://www.wikidata.org/wiki/Q5116140) | Chumash Revolt of 1824 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q138280002](https://www.wikidata.org/wiki/Q138280002) | Circassian–Georgian wars | — | series of wars |
| [Q22668044](https://www.wikidata.org/wiki/Q22668044) | Civil War and military intervention in Belarus | — | no English article |
| [Q3118960](https://www.wikidata.org/wiki/Q3118960) | Civil War between Centralists and Federalists | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3354799](https://www.wikidata.org/wiki/Q3354799) | Clearing the Channel Coast | — | <2 mapped states and P1120 missing or <1,000 |
| [Q15053704](https://www.wikidata.org/wiki/Q15053704) | Coalition Wars | — | Separate Revolutionary and Napoleonic periods |
| [Q142359949](https://www.wikidata.org/wiki/Q142359949) | Coastal Defense | — | no English article |
| [Q10779797](https://www.wikidata.org/wiki/Q10779797) | Cochinchina Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5140854](https://www.wikidata.org/wiki/Q5140854) | Coeur d'Alene War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q8683](https://www.wikidata.org/wiki/Q8683) | Cold War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q692869](https://www.wikidata.org/wiki/Q692869) | Colombian Civil War of 1851 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3118955](https://www.wikidata.org/wiki/Q3118955) | Colombian Civil War of 1854 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3067868](https://www.wikidata.org/wiki/Q3067868) | Colombian Civil War of 1859–62 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3118957](https://www.wikidata.org/wiki/Q3118957) | Colombian Civil War of 1884-1885 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3118956](https://www.wikidata.org/wiki/Q3118956) | Colombian Civil War of 1895 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3063789](https://www.wikidata.org/wiki/Q3063789) | Colombian War of Independence | — | part of Spanish American wars of independence (Q1123201) |
| [Q2602070](https://www.wikidata.org/wiki/Q2602070) | Colorado War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1112912](https://www.wikidata.org/wiki/Q1112912) | Coluna Prestes | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5150525](https://www.wikidata.org/wiki/Q5150525) | Comanche Wars | — | Comanche Wars span distinct campaigns and long gaps |
| [Q5150532](https://www.wikidata.org/wiki/Q5150532) | Comanche–Mexico Wars | — | <2 mapped states and P1120 missing or <1,000 |
| [Q133892235](https://www.wikidata.org/wiki/Q133892235) | Conquest of Báruè | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1411096](https://www.wikidata.org/wiki/Q1411096) | Conquest of California | — | part of Mexican-American War (Q6683) |
| [Q119717019](https://www.wikidata.org/wiki/Q119717019) | Conquest of Kandahar | — | <2 mapped states and P1120 missing or <1,000 |
| [Q122100](https://www.wikidata.org/wiki/Q122100) | Continuation War | — | part of World War II (Q362) |
| [Q16544085](https://www.wikidata.org/wiki/Q16544085) | Corridor of Death | — | no English article |
| [Q5174694](https://www.wikidata.org/wiki/Q5174694) | Cossack Uprisings | — | series of wars |
| [Q5887735](https://www.wikidata.org/wiki/Q5887735) | Coto War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1186260](https://www.wikidata.org/wiki/Q1186260) | Creek War | — | part of War of 1812 (Q26013) |
| [Q3458267](https://www.wikidata.org/wiki/Q3458267) | Cretan revolt of 1878 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q930925](https://www.wikidata.org/wiki/Q930925) | Cretan Revolt of 1897–1898 | — | part of Greco-Turkish War of 1897 (Q657055) |
| [Q125318409](https://www.wikidata.org/wiki/Q125318409) | Crimean Tatar uprising | — | no English article |
| [Q1340848](https://www.wikidata.org/wiki/Q1340848) | Crimes of the final phase | — | no English article |
| [Q124260696](https://www.wikidata.org/wiki/Q124260696) | Crushing of the Munich Soviet Republic | — | no English article |
| [Q5202160](https://www.wikidata.org/wiki/Q5202160) | Czortków Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q124811443](https://www.wikidata.org/wiki/Q124811443) | Dagestan Campaign | — | <2 mapped states and P1120 missing or <1,000 |
| [Q112164430](https://www.wikidata.org/wiki/Q112164430) | Dagestan movement | — | <2 mapped states and P1120 missing or <1,000 |
| [Q20987619](https://www.wikidata.org/wiki/Q20987619) | Dagestan uprising | — | part of Russian Civil War (Q79911) |
| [Q5208625](https://www.wikidata.org/wiki/Q5208625) | Dagohoy rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q123173174](https://www.wikidata.org/wiki/Q123173174) | Dagomba-German War | — | no English article |
| [Q140244023](https://www.wikidata.org/wiki/Q140244023) | Dahomey conquest of Save | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1157501](https://www.wikidata.org/wiki/Q1157501) | Dahomey Uprising | — | no English article |
| [Q137565526](https://www.wikidata.org/wiki/Q137565526) | Dakota-Ojibwe War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q130243763](https://www.wikidata.org/wiki/Q130243763) | Dano-Swedish War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1269777](https://www.wikidata.org/wiki/Q1269777) | Dano-Swedish War of 1808-1809 | — | part of Napoleonic Wars (Q78994) |
| [Q16948221](https://www.wikidata.org/wiki/Q16948221) | Darkey Flat massacre | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5919469](https://www.wikidata.org/wiki/Q5919469) | De la Serna’s invasion of Jujuy and Salta | — | no English article |
| [Q12809191](https://www.wikidata.org/wiki/Q12809191) | Dersim Uprisings | — | no English article |
| [Q141304183](https://www.wikidata.org/wiki/Q141304183) | Dervish Pasha's Revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q16573193](https://www.wikidata.org/wiki/Q16573193) | Dominican Civil War of 1911–12 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q23641794](https://www.wikidata.org/wiki/Q23641794) | Dominican Civil War of 1914 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q60851334](https://www.wikidata.org/wiki/Q60851334) | Donbàs Civil War | — | no English article |
| [Q135225723](https://www.wikidata.org/wiki/Q135225723) | Drenica Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q18712915](https://www.wikidata.org/wiki/Q18712915) | Dubno Garrison Revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5317509](https://www.wikidata.org/wiki/Q5317509) | Dutch–Ahanta War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5328000](https://www.wikidata.org/wiki/Q5328000) | East Cape War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2996706](https://www.wikidata.org/wiki/Q2996706) | East Karelian Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q125341308](https://www.wikidata.org/wiki/Q125341308) | East Patagonia, Tierra del Fuego and Strait of Magellan Dispute | — | <2 mapped states and P1120 missing or <1,000 |
| [Q28122058](https://www.wikidata.org/wiki/Q28122058) | East Timorese rebellion of 1911–12 | — | no English article |
| [Q2135001](https://www.wikidata.org/wiki/Q2135001) | East Timorese rebellions (1860–1912) | — | <2 mapped states and P1120 missing or <1,000 |
| [Q193689](https://www.wikidata.org/wiki/Q193689) | Easter Rising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q189266](https://www.wikidata.org/wiki/Q189266) | Eastern Front | — | part of World War II (Q362) |
| [Q39080987](https://www.wikidata.org/wiki/Q39080987) | Ecuadorian Civil War of 1912–1914 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q18208081](https://www.wikidata.org/wiki/Q18208081) | Ecuadorian Civil War of 1932 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5334383](https://www.wikidata.org/wiki/Q5334383) | Ecuadorian War of Independence | — | part of Spanish American wars of independence (Q1123201) |
| [Q141306616](https://www.wikidata.org/wiki/Q141306616) | Egba-Dahomey War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q109534457](https://www.wikidata.org/wiki/Q109534457) | Egyptian invasion of Hararghe | — | <2 mapped states and P1120 missing or <1,000 |
| [Q142692518](https://www.wikidata.org/wiki/Q142692518) | Egyptian invasion of southern Somalia | — | <2 mapped states and P1120 missing or <1,000 |
| [Q134589215](https://www.wikidata.org/wiki/Q134589215) | Emil von Zelewski's expedition against the Wahehe (1891) | — | no English article |
| [Q3044986](https://www.wikidata.org/wiki/Q3044986) | English Wars | — | part of Napoleonic Wars (Q78994) |
| [Q2367321](https://www.wikidata.org/wiki/Q2367321) | English-Manipur War | — | no English article |
| [Q133932354](https://www.wikidata.org/wiki/Q133932354) | entry of Altai into the Russian state | — | no English article |
| [Q129254747](https://www.wikidata.org/wiki/Q129254747) | Enver Pasha's Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1127302](https://www.wikidata.org/wiki/Q1127302) | Estonian War of Independence | — | part of Russian Civil War (Q79911) |
| [Q3118967](https://www.wikidata.org/wiki/Q3118967) | Ethiopian Civil War | — | no English article |
| [Q42423510](https://www.wikidata.org/wiki/Q42423510) | Ethiopian Northern Resistance of 1928–1930 | — | no English article |
| [Q3119151](https://www.wikidata.org/wiki/Q3119151) | Ethiopian-Mahdist War | — | no English article |
| [Q1373933](https://www.wikidata.org/wiki/Q1373933) | Eumerella Wars | — | series of wars |
| [Q85863720](https://www.wikidata.org/wiki/Q85863720) | Faction War | — | no English article |
| [Q99427812](https://www.wikidata.org/wiki/Q99427812) | Falke expedition | — | no English article |
| [Q5439864](https://www.wikidata.org/wiki/Q5439864) | February Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2996302](https://www.wikidata.org/wiki/Q2996302) | Fenian raids | — | Separate raids in 1866 and 1870–1871 |
| [Q3332396](https://www.wikidata.org/wiki/Q3332396) | Fenian Rising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q22661138](https://www.wikidata.org/wiki/Q22661138) | Fifteen Years War | — | no English article |
| [Q20618703](https://www.wikidata.org/wiki/Q20618703) | Fifth Xhosa War | — | no English article |
| [Q211855](https://www.wikidata.org/wiki/Q211855) | Finnish Civil War | — | part of Russian Civil War (Q79911) |
| [Q736268](https://www.wikidata.org/wiki/Q736268) | Finnish War | — | part of Napoleonic Wars (Q78994) |
| [Q131926873](https://www.wikidata.org/wiki/Q131926873) | First Anglo–Ashanti War | — | no English article |
| [Q15902637](https://www.wikidata.org/wiki/Q15902637) | First Chinese Civil War | — | no English article |
| [Q6086281](https://www.wikidata.org/wiki/Q6086281) | First Honduran Civil War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q31073359](https://www.wikidata.org/wiki/Q31073359) | First Kandyan War | — | no English article |
| [Q857982](https://www.wikidata.org/wiki/Q857982) | First Matabele War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q16009484](https://www.wikidata.org/wiki/Q16009484) | First Seminole War | — | no English article |
| [Q3850100](https://www.wikidata.org/wiki/Q3850100) | First Silesian Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q18586347](https://www.wikidata.org/wiki/Q18586347) | First Soviet-Finnish War | — | no English article |
| [Q5453870](https://www.wikidata.org/wiki/Q5453870) | First Taranaki War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6086414](https://www.wikidata.org/wiki/Q6086414) | first war between Unitarians and Federalists in the Argentine Civil Wars | — | no English article |
| [Q42868725](https://www.wikidata.org/wiki/Q42868725) | First Yemeni Rebellion of 1890–1892 | — | no English article |
| [Q623164](https://www.wikidata.org/wiki/Q623164) | Five Days of Milan | — | part of First Italian War of Independence (Q920894) |
| [Q134692709](https://www.wikidata.org/wiki/Q134692709) | Four Days of Monza | — | no English article |
| [Q5392819](https://www.wikidata.org/wiki/Q5392819) | Fourth Argentine Civil War | — | no English article |
| [Q13036292](https://www.wikidata.org/wiki/Q13036292) | Fourth Xhosa War | — | no English article |
| [Q19275796](https://www.wikidata.org/wiki/Q19275796) | Franco-British colonial conflict | — | no English article |
| [Q3362247](https://www.wikidata.org/wiki/Q3362247) | Franco-Swedish War | — | part of Napoleonic Wars (Q78994) |
| [Q28104354](https://www.wikidata.org/wiki/Q28104354) | Franco-Tahitian War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q780845](https://www.wikidata.org/wiki/Q780845) | Franco-Thai War | — | part of World War II (Q362) |
| [Q118957424](https://www.wikidata.org/wiki/Q118957424) | Franco-Turkish War | — | part of War of the Second Coalition (Q26749) |
| [Q2508152](https://www.wikidata.org/wiki/Q2508152) | Fredonian Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q950121](https://www.wikidata.org/wiki/Q950121) | Free State–Basotho War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2935421](https://www.wikidata.org/wiki/Q2935421) | French conquest of Morocco | — | <2 mapped states and P1120 missing or <1,000 |
| [Q10747195](https://www.wikidata.org/wiki/Q10747195) | French conquest of Vietnam | — | Campaigns separated by years of peace. Retain Cochinchina and the Sino-French War |
| [Q5502258](https://www.wikidata.org/wiki/Q5502258) | French invasion of Honolulu | — | <2 mapped states and P1120 missing or <1,000 |
| [Q179250](https://www.wikidata.org/wiki/Q179250) | French invasion of Russia | — | part of Napoleonic Wars (Q78994) |
| [Q5919493](https://www.wikidata.org/wiki/Q5919493) | French invasion of Seville | — | no English article |
| [Q3153847](https://www.wikidata.org/wiki/Q3153847) | French invasions of Portugal | — | part of Napoleonic Wars (Q78994) |
| [Q207318](https://www.wikidata.org/wiki/Q207318) | French Revolutionary Wars | — | Keep the Second Coalition and Quasi-War separately for the final years |
| [Q64019384](https://www.wikidata.org/wiki/Q64019384) | Fulbe War | — | no English article |
| [Q3458290](https://www.wikidata.org/wiki/Q3458290) | Gancia revolt | — | no English article |
| [Q1859103](https://www.wikidata.org/wiki/Q1859103) | Georgian–Armenian War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1208479](https://www.wikidata.org/wiki/Q1208479) | Georgian–Ossetian conflict (1918–1920) | — | part of Russian Civil War (Q79911) |
| [Q141107230](https://www.wikidata.org/wiki/Q141107230) | German expedition against Mkwawa's headquarters in Kalenga (1894) | — | no English article |
| [Q136100697](https://www.wikidata.org/wiki/Q136100697) | German Expedition against the Bakoko (Adiè) in 1892 | — | no English article |
| [Q119723768](https://www.wikidata.org/wiki/Q119723768) | German military expedition against Dagbon of 1896 | — | no English article |
| [Q123173180](https://www.wikidata.org/wiki/Q123173180) | German military expedition against Dagbon of 1900 | — | no English article |
| [Q134589137](https://www.wikidata.org/wiki/Q134589137) | German-Hehe wars | — | no English article |
| [Q11509685](https://www.wikidata.org/wiki/Q11509685) | German-Japanese War | — | no English article |
| [Q1202331](https://www.wikidata.org/wiki/Q1202331) | Germany Unification War | — | German unification spans three separate wars |
| [Q12084222](https://www.wikidata.org/wiki/Q12084222) | German–Ukrainian conflict | — | no English article |
| [Q5557072](https://www.wikidata.org/wiki/Q5557072) | Ghost Dance War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3534806](https://www.wikidata.org/wiki/Q3534806) | Great Rebellion of 1817–1818 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3846875](https://www.wikidata.org/wiki/Q3846875) | Greater East Asia War | — | no English article |
| [Q223604](https://www.wikidata.org/wiki/Q223604) | Greco-Italian War | — | part of World War II (Q362) |
| [Q87138](https://www.wikidata.org/wiki/Q87138) | Greco-Turkish War | — | part of Turkish War of Independence (Q234738) |
| [Q5601911](https://www.wikidata.org/wiki/Q5601911) | Greek civil wars of 1823–1825 | — | part of Greek War of Independence (Q182062) |
| [Q5602435](https://www.wikidata.org/wiki/Q5602435) | Green Corn Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q495202](https://www.wikidata.org/wiki/Q495202) | Guerra de la Union y la Fuerza | — | <2 mapped states and P1120 missing or <1,000 |
| [Q10292598](https://www.wikidata.org/wiki/Q10292598) | Guerra gaucha | — | no English article |
| [Q5615011](https://www.wikidata.org/wiki/Q5615011) | Guerrilla phase of the Irish Civil War | — | part of Irish Civil War (Q748042) |
| [Q5615272](https://www.wikidata.org/wiki/Q5615272) | Gugsa Wale's Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q426201](https://www.wikidata.org/wiki/Q426201) | Gunboat War | — | part of Napoleonic Wars (Q78994) |
| [Q11609546](https://www.wikidata.org/wiki/Q11609546) | Gunma Incident | — | no English article |
| [Q27963620](https://www.wikidata.org/wiki/Q27963620) | Gurkha-Sikh War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5621813](https://www.wikidata.org/wiki/Q5621813) | Gutiérrez–Magee Expedition | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5638135](https://www.wikidata.org/wiki/Q5638135) | Hadži-Prodan's rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q97358280](https://www.wikidata.org/wiki/Q97358280) | Hafidiya | — | <2 mapped states and P1120 missing or <1,000 |
| [Q17034900](https://www.wikidata.org/wiki/Q17034900) | Hailufeng Uprising | — | no English article |
| [Q138661742](https://www.wikidata.org/wiki/Q138661742) | Haitian invasion of Santo Domingo | — | no English article |
| [Q141858913](https://www.wikidata.org/wiki/Q141858913) | Haitian invasion of Santo Domingo | — | no English article |
| [Q16251999](https://www.wikidata.org/wiki/Q16251999) | Hama Rashid revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q15903369](https://www.wikidata.org/wiki/Q15903369) | Han–Liu War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q88078502](https://www.wikidata.org/wiki/Q88078502) | Harskamp riots | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5679869](https://www.wikidata.org/wiki/Q5679869) | Hassan Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5684567](https://www.wikidata.org/wiki/Q5684567) | Hawaiian Rebellions | — | <2 mapped states and P1120 missing or <1,000 |
| [Q110490059](https://www.wikidata.org/wiki/Q110490059) | Hazara Expedition of 1891 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1280652](https://www.wikidata.org/wiki/Q1280652) | Hecker Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3938023](https://www.wikidata.org/wiki/Q3938023) | Hehe revolt | — | no English article |
| [Q1418016](https://www.wikidata.org/wiki/Q1418016) | Heimosodat | — | part of Russian Civil War (Q79911) |
| [Q129492215](https://www.wikidata.org/wiki/Q129492215) | Hejaz Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q137921128](https://www.wikidata.org/wiki/Q137921128) | Herati Civil War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q18206421](https://www.wikidata.org/wiki/Q18206421) | Herzegovina Uprising (1852–1862) | — | <2 mapped states and P1120 missing or <1,000 |
| [Q117481582](https://www.wikidata.org/wiki/Q117481582) | Hill States–Sikh Wars | — | no English article |
| [Q124255408](https://www.wikidata.org/wiki/Q124255408) | Honduran-Guatemalan War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q114658942](https://www.wikidata.org/wiki/Q114658942) | Horacio Ducharne uprising | — | no English article |
| [Q5925205](https://www.wikidata.org/wiki/Q5925205) | Hualapai War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q199955](https://www.wikidata.org/wiki/Q199955) | Hundred Days | — | part of Napoleonic Wars (Q78994) |
| [Q1326671](https://www.wikidata.org/wiki/Q1326671) | Hungarian Independence War | — | no English article |
| [Q1414384](https://www.wikidata.org/wiki/Q1414384) | Hungarian invasion of Carpatho-Ukraine | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3655546](https://www.wikidata.org/wiki/Q3655546) | Hutt Valley campaign | — | <2 mapped states and P1120 missing or <1,000 |
| [Q122166552](https://www.wikidata.org/wiki/Q122166552) | Huéscar-Danish War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q673271](https://www.wikidata.org/wiki/Q673271) | Ice Cruise of the Baltic Fleet | — | part of World War I (Q361) |
| [Q121144534](https://www.wikidata.org/wiki/Q121144534) | Igbo-Igala Wars | — | series of wars |
| [Q3938020](https://www.wikidata.org/wiki/Q3938020) | Ikhwan Revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q111603230](https://www.wikidata.org/wiki/Q111603230) | Ili crisis | — | no English article |
| [Q16370541](https://www.wikidata.org/wiki/Q16370541) | Imereti Uprising of 1819-1820 | — | no English article |
| [Q12176483](https://www.wikidata.org/wiki/Q12176483) | Independence of Argentina | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5915146](https://www.wikidata.org/wiki/Q5915146) | Independence of Bolivia | — | no English article |
| [Q5915169](https://www.wikidata.org/wiki/Q5915169) | Independence of Paraguay | — | <2 mapped states and P1120 missing or <1,000 |
| [Q8953](https://www.wikidata.org/wiki/Q8953) | Independence of Venezuela | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3152956](https://www.wikidata.org/wiki/Q3152956) | insurgency of Villeurbanne | — | no English article |
| [Q9323426](https://www.wikidata.org/wiki/Q9323426) | Inter-Ukrainian nationalist conflict | — | no English article |
| [Q107335240](https://www.wikidata.org/wiki/Q107335240) | Invasion of Capri | — | part of Napoleonic Wars (Q78994) |
| [Q110536154](https://www.wikidata.org/wiki/Q110536154) | Invasion of Cheikh Said | — | part of World War I (Q361) |
| [Q7509956](https://www.wikidata.org/wiki/Q7509956) | Invasion of Curaçao | — | part of War of the Second Coalition (Q26749) |
| [Q2993579](https://www.wikidata.org/wiki/Q2993579) | Invasion of Elba | — | <2 mapped states and P1120 missing or <1,000 |
| [Q16848306](https://www.wikidata.org/wiki/Q16848306) | Invasion of Guadeloupe | — | part of Napoleonic Wars (Q78994) |
| [Q6059656](https://www.wikidata.org/wiki/Q6059656) | Invasion of Guadeloupe | — | part of Napoleonic Wars (Q78994) |
| [Q3403857](https://www.wikidata.org/wiki/Q3403857) | Invasion of Isle de France | — | part of Napoleonic Wars (Q78994) |
| [Q918132](https://www.wikidata.org/wiki/Q918132) | Invasion of Java | — | part of Napoleonic Wars (Q78994) |
| [Q113024](https://www.wikidata.org/wiki/Q113024) | Invasion of Martinique of 1809 | — | part of Napoleonic Wars (Q78994) |
| [Q16931955](https://www.wikidata.org/wiki/Q16931955) | Invasion of Naples | — | part of Napoleonic Wars (Q78994) |
| [Q16471](https://www.wikidata.org/wiki/Q16471) | Invasion of Normandy | — | part of World War II (Q362) |
| [Q3402214](https://www.wikidata.org/wiki/Q3402214) | Invasion of Portugal | — | part of Napoleonic Wars (Q78994) |
| [Q63992407](https://www.wikidata.org/wiki/Q63992407) | Invasion of Rio Grande do Sul | — | part of Paraguayan War (Q58947) |
| [Q663277](https://www.wikidata.org/wiki/Q663277) | Invasion of Sumatra | — | <2 mapped states and P1120 missing or <1,000 |
| [Q20949591](https://www.wikidata.org/wiki/Q20949591) | Invasion of the Danish West Indies | — | part of Napoleonic Wars (Q78994) |
| [Q76495389](https://www.wikidata.org/wiki/Q76495389) | Invasion of the Spice Islands | — | part of Napoleonic Wars (Q78994) |
| [Q2673191](https://www.wikidata.org/wiki/Q2673191) | Invasion of Tulagi | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2748786](https://www.wikidata.org/wiki/Q2748786) | Invasion of Val d'Aran | — | <2 mapped states and P1120 missing or <1,000 |
| [Q697842](https://www.wikidata.org/wiki/Q697842) | Invasion of Yugoslavia | — | part of World War II (Q362) |
| [Q22667717](https://www.wikidata.org/wiki/Q22667717) | Iquicha War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6068230](https://www.wikidata.org/wiki/Q6068230) | Iraqi–Kurdish conflict | — | <2 mapped states and P1120 missing or <1,000 |
| [Q136805515](https://www.wikidata.org/wiki/Q136805515) | Isaxan Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q917097](https://www.wikidata.org/wiki/Q917097) | Iserlohn rebellion 1849 | — | no English article |
| [Q3118964](https://www.wikidata.org/wiki/Q3118964) | Italian Civil War | — | part of World War II (Q362) |
| [Q698421](https://www.wikidata.org/wiki/Q698421) | Italian invasion of Egypt | — | part of World War II (Q362) |
| [Q18352449](https://www.wikidata.org/wiki/Q18352449) | Italian invasion of Libya | — | <2 mapped states and P1120 missing or <1,000 |
| [Q140629085](https://www.wikidata.org/wiki/Q140629085) | Italian invasion of Tripolitania | — | no English article |
| [Q3778681](https://www.wikidata.org/wiki/Q3778681) | Italian Liberation War | — | no English article |
| [Q126708875](https://www.wikidata.org/wiki/Q126708875) | Italian Somali Wars | — | series of wars |
| [Q116257666](https://www.wikidata.org/wiki/Q116257666) | January Action in the Warsaw Ghetto | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6156407](https://www.wikidata.org/wiki/Q6156407) | Jančić's Revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6158351](https://www.wikidata.org/wiki/Q6158351) | Japanese air attacks on the Mariana Islands | — | <2 mapped states and P1120 missing or <1,000 |
| [Q16935073](https://www.wikidata.org/wiki/Q16935073) | Japanese Invasion of Davao | — | <2 mapped states and P1120 missing or <1,000 |
| [Q140025](https://www.wikidata.org/wiki/Q140025) | Japanese invasion of French Indochina | — | part of Second Sino-Japanese War (Q170314) |
| [Q4538445](https://www.wikidata.org/wiki/Q4538445) | Japanese invasion of Sakhalin | — | part of Russo-Japanese War (Q159950) |
| [Q717373](https://www.wikidata.org/wiki/Q717373) | Japanese invasion of Taiwan | — | part of First Sino-Japanese War (Q178687) |
| [Q106619215](https://www.wikidata.org/wiki/Q106619215) | Japanese invasion of West Borneo | — | no English article |
| [Q28698722](https://www.wikidata.org/wiki/Q28698722) | Japanese–Montenegro War | — | no English article |
| [Q6177105](https://www.wikidata.org/wiki/Q6177105) | Jementah Civil War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4505476](https://www.wikidata.org/wiki/Q4505476) | Jiangsu–Zhejiang War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6192082](https://www.wikidata.org/wiki/Q6192082) | Jicarilla War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q28173623](https://www.wikidata.org/wiki/Q28173623) | Jowaki Expedition | — | <2 mapped states and P1120 missing or <1,000 |
| [Q11704116](https://www.wikidata.org/wiki/Q11704116) | July 1822 Spanish coup attempt | — | part of Royalist War (Q5887690) |
| [Q23649280](https://www.wikidata.org/wiki/Q23649280) | July 1936 coup d'état in Granada | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3813618](https://www.wikidata.org/wiki/Q3813618) | July 1936 military uprising in Barcelona | — | <2 mapped states and P1120 missing or <1,000 |
| [Q132490930](https://www.wikidata.org/wiki/Q132490930) | July 1936 military uprising in Galicia | — | no English article |
| [Q6310467](https://www.wikidata.org/wiki/Q6310467) | July 1936 military uprising in Melilla | — | <2 mapped states and P1120 missing or <1,000 |
| [Q8964618](https://www.wikidata.org/wiki/Q8964618) | July 1936 military uprising in Seville | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5882510](https://www.wikidata.org/wiki/Q5882510) | July 1936 military uprising in the Spanish Navy | — | no English article |
| [Q12760414](https://www.wikidata.org/wiki/Q12760414) | June 1941 uprising in eastern Herzegovina | — | <2 mapped states and P1120 missing or <1,000 |
| [Q671542](https://www.wikidata.org/wiki/Q671542) | June Days Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q764038](https://www.wikidata.org/wiki/Q764038) | Jungle Movement of Gilan | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2906354](https://www.wikidata.org/wiki/Q2906354) | Kakhet–Khevsureti rebellion | — | part of Russian Civil War (Q79911) |
| [Q16979864](https://www.wikidata.org/wiki/Q16979864) | Kalkadoon Wars | — | <2 mapped states and P1120 missing or <1,000 |
| [Q16821007](https://www.wikidata.org/wiki/Q16821007) | Kanalkampf | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2335525](https://www.wikidata.org/wiki/Q2335525) | Kaocen Revolt | — | part of World War I (Q361) |
| [Q12203913](https://www.wikidata.org/wiki/Q12203913) | Karak revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q98233405](https://www.wikidata.org/wiki/Q98233405) | Katamanso War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q11870456](https://www.wikidata.org/wiki/Q11870456) | Kauhajoki Uprising | — | no English article |
| [Q2527587](https://www.wikidata.org/wiki/Q2527587) | Kazym Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q86685969](https://www.wikidata.org/wiki/Q86685969) | Kelmend uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4126350](https://www.wikidata.org/wiki/Q4126350) | Kenesary Kasymov's Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q597026](https://www.wikidata.org/wiki/Q597026) | Kerensky–Krasnov uprising | — | part of Russian Civil War (Q79911) |
| [Q65079965](https://www.wikidata.org/wiki/Q65079965) | Khost rebellion of 1856–1857 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q65079683](https://www.wikidata.org/wiki/Q65079683) | Khost rebellion of 1912 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q96386035](https://www.wikidata.org/wiki/Q96386035) | Kiriji War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q23499009](https://www.wikidata.org/wiki/Q23499009) | Kiriji War | — | no English article |
| [Q3358934](https://www.wikidata.org/wiki/Q3358934) | Klaipėda Revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q20626622](https://www.wikidata.org/wiki/Q20626622) | Kokand rebellion | — | no English article |
| [Q32361888](https://www.wikidata.org/wiki/Q32361888) | Kolesnikovschina | — | no English article |
| [Q16640433](https://www.wikidata.org/wiki/Q16640433) | Kongo-Wara rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q137864455](https://www.wikidata.org/wiki/Q137864455) | Kosovo uprising | — | no English article |
| [Q685372](https://www.wikidata.org/wiki/Q685372) | Kraków Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q208300](https://www.wikidata.org/wiki/Q208300) | Kronstadt rebellion | — | part of Russian Civil War (Q79911) |
| [Q141284500](https://www.wikidata.org/wiki/Q141284500) | Kru Coast Revolt | — | Kru revolt. Foreign assistance and naval presence do not establish fighting by two states |
| [Q65040715](https://www.wikidata.org/wiki/Q65040715) | Kuhistan rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q63994953](https://www.wikidata.org/wiki/Q63994953) | Kuhistan rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q12907952](https://www.wikidata.org/wiki/Q12907952) | Kumanovo Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q142575077](https://www.wikidata.org/wiki/Q142575077) | Kumeyaay–Mexican War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4247016](https://www.wikidata.org/wiki/Q4247016) | Kumul Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q85775124](https://www.wikidata.org/wiki/Q85775124) | Kurdish rebellions during World War I | — | <2 mapped states and P1120 missing or <1,000 |
| [Q125496846](https://www.wikidata.org/wiki/Q125496846) | Kuwaiti-Saudi War (1793-1808) | — | no English article |
| [Q65066872](https://www.wikidata.org/wiki/Q65066872) | Kuwaiti–Rashidi War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6449024](https://www.wikidata.org/wiki/Q6449024) | Kuwait–Nejd Border War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6405684](https://www.wikidata.org/wiki/Q6405684) | Kyiv Bolshevik Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q113989356](https://www.wikidata.org/wiki/Q113989356) | Kórnica Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q113992329](https://www.wikidata.org/wiki/Q113992329) | La Gabaldonera | — | no English article |
| [Q48815101](https://www.wikidata.org/wiki/Q48815101) | Langeberg Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q154940](https://www.wikidata.org/wiki/Q154940) | Lapland War | — | part of World War II (Q362) |
| [Q3202164](https://www.wikidata.org/wiki/Q3202164) | Latin American wars of independence | — | Includes Brazil as well as the Spanish American campaigns |
| [Q543042](https://www.wikidata.org/wiki/Q543042) | Latvian War of Independence | — | part of Russian Civil War (Q79911) |
| [Q65589564](https://www.wikidata.org/wiki/Q65589564) | Laz Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1323522](https://www.wikidata.org/wiki/Q1323522) | League War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q191745](https://www.wikidata.org/wiki/Q191745) | Left SR Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6516769](https://www.wikidata.org/wiki/Q6516769) | Left-wing uprisings against the Bolsheviks | — | part of Russian Civil War (Q79911) |
| [Q5676916](https://www.wikidata.org/wiki/Q5676916) | Legalist Revolution | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5479162](https://www.wikidata.org/wiki/Q5479162) | Liberal Revolution of 1854 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1822896](https://www.wikidata.org/wiki/Q1822896) | Liberal Revolution of Ecuador | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6107159](https://www.wikidata.org/wiki/Q6107159) | Liberating Revolution | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1784900](https://www.wikidata.org/wiki/Q1784900) | Lincoln County War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q130272741](https://www.wikidata.org/wiki/Q130272741) | Lithuanian–Bermontian War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2466441](https://www.wikidata.org/wiki/Q2466441) | Lower Canada Rebellion | — | part of Rebellions of 1837 (Q1560445) |
| [Q773192](https://www.wikidata.org/wiki/Q773192) | Lowry War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q131191858](https://www.wikidata.org/wiki/Q131191858) | Lëkurës War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6734465](https://www.wikidata.org/wiki/Q6734465) | Mahmud Barzanji revolts | — | <2 mapped states and P1120 missing or <1,000 |
| [Q134890225](https://www.wikidata.org/wiki/Q134890225) | Maiana Civil War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q23499012](https://www.wikidata.org/wiki/Q23499012) | Makun War | — | no English article |
| [Q17071356](https://www.wikidata.org/wiki/Q17071356) | Malaboch War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q18245674](https://www.wikidata.org/wiki/Q18245674) | Mandalada | — | no English article |
| [Q1450547](https://www.wikidata.org/wiki/Q1450547) | Mandingo Wars | — | series of wars |
| [Q131590811](https://www.wikidata.org/wiki/Q131590811) | Mansour bin Rashid al-Saadun Uprising | — | no English article |
| [Q16674129](https://www.wikidata.org/wiki/Q16674129) | Manz War | — | no English article |
| [Q16824925](https://www.wikidata.org/wiki/Q16824925) | Mapuche uprising of 1881 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q106673455](https://www.wikidata.org/wiki/Q106673455) | Maratha Wars | — | no English article |
| [Q5484545](https://www.wikidata.org/wiki/Q5484545) | March Revolution | — | <2 mapped states and P1120 missing or <1,000 |
| [Q767368](https://www.wikidata.org/wiki/Q767368) | Maritz Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2342042](https://www.wikidata.org/wiki/Q2342042) | Maryland Campaign | — | part of American Civil War (Q8676) |
| [Q1908014](https://www.wikidata.org/wiki/Q1908014) | Mat Salleh Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q315395](https://www.wikidata.org/wiki/Q315395) | May Uprising in Dresden | — | <2 mapped states and P1120 missing or <1,000 |
| [Q120262092](https://www.wikidata.org/wiki/Q120262092) | Meerut mutiny | — | part of Indian Mutiny of 1857 (Q129864) |
| [Q12203924](https://www.wikidata.org/wiki/Q12203924) | Mejba Revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3305728](https://www.wikidata.org/wiki/Q3305728) | Menalamba Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2383159](https://www.wikidata.org/wiki/Q2383159) | Menelik II's conquests | — | series of wars |
| [Q2615472](https://www.wikidata.org/wiki/Q2615472) | Mexican Border War | — | part of Mexican Revolution (Q214426) |
| [Q3280731](https://www.wikidata.org/wiki/Q3280731) | Mexican Indian Wars | — | <2 mapped states and P1120 missing or <1,000 |
| [Q68750](https://www.wikidata.org/wiki/Q68750) | Mexican War of Independence | — | part of Spanish American wars of independence (Q1123201) |
| [Q6827724](https://www.wikidata.org/wiki/Q6827724) | Miao Rebellion of 1795–1806 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6079772](https://www.wikidata.org/wiki/Q6079772) | Milli Tribe Rebellion | — | no English article |
| [Q6861694](https://www.wikidata.org/wiki/Q6861694) | Milwaukee Bridge War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q133504036](https://www.wikidata.org/wiki/Q133504036) | Mir Muhammad's conquest of Mukryan | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6052195](https://www.wikidata.org/wiki/Q6052195) | Mir Muhammed Rebellion | — | No dated spells for Persian and Ottoman involvement against Soran |
| [Q1040831](https://www.wikidata.org/wiki/Q1040831) | Mito Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q20110867](https://www.wikidata.org/wiki/Q20110867) | Mohammad Khiabani's uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6893726](https://www.wikidata.org/wiki/Q6893726) | Mohave War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4412123](https://www.wikidata.org/wiki/Q4412123) | Monarchy of the North | — | <2 mapped states and P1120 missing or <1,000 |
| [Q90026836](https://www.wikidata.org/wiki/Q90026836) | Mormon War | — | no English article |
| [Q4156944](https://www.wikidata.org/wiki/Q4156944) | Moscow Uprising of 1905 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q16329711](https://www.wikidata.org/wiki/Q16329711) | Movement of 1831 | — | no English article |
| [Q16242747](https://www.wikidata.org/wiki/Q16242747) | Mowry Massacres | — | <2 mapped states and P1120 missing or <1,000 |
| [Q714535](https://www.wikidata.org/wiki/Q714535) | Musha incident | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1192398](https://www.wikidata.org/wiki/Q1192398) | Musket Wars | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6942994](https://www.wikidata.org/wiki/Q6942994) | Muslim conflict in Gansu | — | part of Chinese Civil War (Q179975) |
| [Q77772903](https://www.wikidata.org/wiki/Q77772903) | Najran conflict | — | <2 mapped states and P1120 missing or <1,000 |
| [Q22936451](https://www.wikidata.org/wiki/Q22936451) | Naning War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q138547291](https://www.wikidata.org/wiki/Q138547291) | Nano wars | — | no English article |
| [Q31172802](https://www.wikidata.org/wiki/Q31172802) | Napu–Ondae Wars | — | no English article |
| [Q127247663](https://www.wikidata.org/wiki/Q127247663) | National Liberation War and Socialist Revolution | — | no English article |
| [Q1345258](https://www.wikidata.org/wiki/Q1345258) | National Protection War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5887681](https://www.wikidata.org/wiki/Q5887681) | National War of Nicaragua | — | no English article |
| [Q519546](https://www.wikidata.org/wiki/Q519546) | Nauruan Civil War | — | Nauru has no separate active polygon. German disarmament ended the conflict without combat |
| [Q3778744](https://www.wikidata.org/wiki/Q3778744) | Navajo Wars | — | series of wars |
| [Q9294875](https://www.wikidata.org/wiki/Q9294875) | Ndwandwe–Zulu War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q298864](https://www.wikidata.org/wiki/Q298864) | Neapolitan War | — | part of Napoleonic Wars (Q78994) |
| [Q2001528](https://www.wikidata.org/wiki/Q2001528) | Nepalese-Tibetan War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q909396](https://www.wikidata.org/wiki/Q909396) | New Fourth Army incident | — | part of Chinese Civil War (Q179975) |
| [Q1545405](https://www.wikidata.org/wiki/Q1545405) | New Zealand Wars | — | Multiple New Zealand wars |
| [Q111937469](https://www.wikidata.org/wiki/Q111937469) | Ngiao Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q117323302](https://www.wikidata.org/wiki/Q117323302) | Ngolo Expedition of 1901 | — | no English article |
| [Q124021534](https://www.wikidata.org/wiki/Q124021534) | Ngolo-German war | — | no English article |
| [Q7022503](https://www.wikidata.org/wiki/Q7022503) | Ngolok rebellions | — | <2 mapped states and P1120 missing or <1,000 |
| [Q113678174](https://www.wikidata.org/wiki/Q113678174) | Ngāti Maru–Ngati Tūwharetoa War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1553256](https://www.wikidata.org/wiki/Q1553256) | Nicaraguan Civil War of 1926–1927 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q124255414](https://www.wikidata.org/wiki/Q124255414) | Nicaraguan-Salvadoran War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q10945939](https://www.wikidata.org/wiki/Q10945939) | Ning-Han War | — | no English article |
| [Q20615503](https://www.wikidata.org/wiki/Q20615503) | Ninth Xhosa War | — | no English article |
| [Q1506788](https://www.wikidata.org/wiki/Q1506788) | North-West Rebellion | — | No separate Canada polygon in 1885. Do not assign the Canadian militia to all British colonies. |
| [Q131583603](https://www.wikidata.org/wiki/Q131583603) | North–South War of the Lushai Hills | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2659769](https://www.wikidata.org/wiki/Q2659769) | November Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q119721969](https://www.wikidata.org/wiki/Q119721969) | Nso' Expedition of 1902 | — | no English article |
| [Q136416741](https://www.wikidata.org/wiki/Q136416741) | Nso' Expedition of 1906 | — | no English article |
| [Q96239046](https://www.wikidata.org/wiki/Q96239046) | Nuku rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2422135](https://www.wikidata.org/wiki/Q2422135) | occupation of Araucanía | — | <2 mapped states and P1120 missing or <1,000 |
| [Q275618](https://www.wikidata.org/wiki/Q275618) | occupation of Czechoslovakia | — | <2 mapped states and P1120 missing or <1,000 |
| [Q16163640](https://www.wikidata.org/wiki/Q16163640) | October 1900 Carlist uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4333233](https://www.wikidata.org/wiki/Q4333233) | October riots in Petrograd | — | no English article |
| [Q3458273](https://www.wikidata.org/wiki/Q3458273) | Olhão revolt | — | no English article |
| [Q104841141](https://www.wikidata.org/wiki/Q104841141) | Operation Alfa | — | part of World War II (Q362) |
| [Q83055](https://www.wikidata.org/wiki/Q83055) | Operation Barbarossa | — | part of World War II (Q362) |
| [Q7096924](https://www.wikidata.org/wiki/Q7096924) | Operation Cooney | — | <2 mapped states and P1120 missing or <1,000 |
| [Q221111](https://www.wikidata.org/wiki/Q221111) | Operation Dragoon | — | part of World War II (Q362) |
| [Q16926867](https://www.wikidata.org/wiki/Q16926867) | Operation Krohcol | — | <2 mapped states and P1120 missing or <1,000 |
| [Q12958914](https://www.wikidata.org/wiki/Q12958914) | Operation Napfkuchen | — | no English article |
| [Q140190793](https://www.wikidata.org/wiki/Q140190793) | Operation Vésuve | — | no English article |
| [Q220984](https://www.wikidata.org/wiki/Q220984) | Opium Wars | — | Separate Opium wars |
| [Q6045479](https://www.wikidata.org/wiki/Q6045479) | Oramar Revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q136501663](https://www.wikidata.org/wiki/Q136501663) | Osman Pasha Bedirkhan Revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q77458574](https://www.wikidata.org/wiki/Q77458574) | Ottoman Invasion of Northwestern Iran (1905–1912) | — | Duplicate Persian border incursion overlapping Ottoman-Qajar War |
| [Q16931603](https://www.wikidata.org/wiki/Q16931603) | Ottoman wars in Africa | — | series of wars |
| [Q126810948](https://www.wikidata.org/wiki/Q126810948) | Ottoman-Bosnian wars | — | series of wars |
| [Q131412563](https://www.wikidata.org/wiki/Q131412563) | Ottoman-Soran War | — | no English article |
| [Q135410476](https://www.wikidata.org/wiki/Q135410476) | Ottoman-Soran War | — | no English article |
| [Q3399565](https://www.wikidata.org/wiki/Q3399565) | Ottoman–Egyptian invasion of Mani | — | part of Greek War of Independence (Q182062) |
| [Q4203073](https://www.wikidata.org/wiki/Q4203073) | Ottoman–Persian Wars | — | series of wars |
| [Q124759135](https://www.wikidata.org/wiki/Q124759135) | OUN Uprising of 1939 | — | no English article |
| [Q739644](https://www.wikidata.org/wiki/Q739644) | Overland Campaign | — | part of American Civil War (Q8676) |
| [Q7114745](https://www.wikidata.org/wiki/Q7114745) | Owens Valley Indian War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q814242](https://www.wikidata.org/wiki/Q814242) | Pacification of Manchukuo | — | part of Second Sino-Japanese War (Q170314) |
| [Q138299968](https://www.wikidata.org/wiki/Q138299968) | Padas Damit War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q134464316](https://www.wikidata.org/wiki/Q134464316) | Paddocks of the Andes dispute | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2725993](https://www.wikidata.org/wiki/Q2725993) | Padri War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2084604](https://www.wikidata.org/wiki/Q2084604) | Palatine Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q7134668](https://www.wikidata.org/wiki/Q7134668) | Paraguay campaign | — | part of Spanish American wars of independence (Q1123201) |
| [Q4147509](https://www.wikidata.org/wiki/Q4147509) | Paraguayan Civil War of 1922–1923 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q768755](https://www.wikidata.org/wiki/Q768755) | Paris Uprising of 1832 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q7148030](https://www.wikidata.org/wiki/Q7148030) | Patriot War | — | part of Rebellions of 1837 (Q1560445) |
| [Q111973379](https://www.wikidata.org/wiki/Q111973379) | Patriot War | — | part of War of 1812 (Q26013) |
| [Q3029948](https://www.wikidata.org/wiki/Q3029948) | Patuleia | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5918523](https://www.wikidata.org/wiki/Q5918523) | Peasant insurrection of 1846 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q18210813](https://www.wikidata.org/wiki/Q18210813) | Pecija's First Revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q17021072](https://www.wikidata.org/wiki/Q17021072) | Pemmican War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q127327041](https://www.wikidata.org/wiki/Q127327041) | Pende revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q152499](https://www.wikidata.org/wiki/Q152499) | Peninsular War | — | part of Napoleonic Wars (Q78994) |
| [Q7166879](https://www.wikidata.org/wiki/Q7166879) | Perak War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q132187096](https://www.wikidata.org/wiki/Q132187096) | Perak–Siamese War | — | no English article |
| [Q692752](https://www.wikidata.org/wiki/Q692752) | Pernambucan Revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q138019696](https://www.wikidata.org/wiki/Q138019696) | Persian–Afghan Wars | — | series of wars |
| [Q16473092](https://www.wikidata.org/wiki/Q16473092) | Peruvian Civil War of 1834 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q16573170](https://www.wikidata.org/wiki/Q16573170) | Peruvian Civil War of 1843-1844 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5887718](https://www.wikidata.org/wiki/Q5887718) | Peruvian Civil War of 1856-1858 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q17633455](https://www.wikidata.org/wiki/Q17633455) | Peruvian Civil War of 1865 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q17633460](https://www.wikidata.org/wiki/Q17633460) | Peruvian Civil War of 1867 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2834353](https://www.wikidata.org/wiki/Q2834353) | Peruvian Civil War of 1884–1885 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5887721](https://www.wikidata.org/wiki/Q5887721) | Peruvian Civil War of 1894–1895 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q68478](https://www.wikidata.org/wiki/Q68478) | Peruvian War of Independence | — | part of Spanish American wars of independence (Q1123201) |
| [Q3813652](https://www.wikidata.org/wiki/Q3813652) | Petroleum Revolution | — | <2 mapped states and P1120 missing or <1,000 |
| [Q190882](https://www.wikidata.org/wiki/Q190882) | Phoney War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1064335](https://www.wikidata.org/wiki/Q1064335) | Pig War | — | Pig War resolved without combat |
| [Q7195930](https://www.wikidata.org/wiki/Q7195930) | Pink's War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q10356223](https://www.wikidata.org/wiki/Q10356223) | Platine Wars | — | series of wars |
| [Q186284](https://www.wikidata.org/wiki/Q186284) | Polish–Soviet War | — | part of Russian Civil War (Q79911) |
| [Q3850910](https://www.wikidata.org/wiki/Q3850910) | Pontelandolfo and Casalduni massacre | — | no English article |
| [Q15501395](https://www.wikidata.org/wiki/Q15501395) | Pontic uprising | — | no English article |
| [Q124022858](https://www.wikidata.org/wiki/Q124022858) | Portugal–Angoche conflict | — | Angoche is a series of campaigns with no continuous British participation |
| [Q64209446](https://www.wikidata.org/wiki/Q64209446) | Portuguese campaign against the Ovambo | — | no English article |
| [Q18469222](https://www.wikidata.org/wiki/Q18469222) | Portuguese campaigns of pacification and occupation | — | <2 mapped states and P1120 missing or <1,000 |
| [Q135269895](https://www.wikidata.org/wiki/Q135269895) | Portuguese conquest of Angoche | — | <2 mapped states and P1120 missing or <1,000 |
| [Q138775859](https://www.wikidata.org/wiki/Q138775859) | Portuguese conquest of Minas Gerais | — | <2 mapped states and P1120 missing or <1,000 |
| [Q138748478](https://www.wikidata.org/wiki/Q138748478) | Portuguese conquest of the Amazon | — | Centuries of territorial expansion |
| [Q4373399](https://www.wikidata.org/wiki/Q4373399) | Portuguese invasion of the Banda Oriental (1811–12) | — | <2 mapped states and P1120 missing or <1,000 |
| [Q29198805](https://www.wikidata.org/wiki/Q29198805) | Priest Jovica's Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q65150911](https://www.wikidata.org/wiki/Q65150911) | Proština Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2117576](https://www.wikidata.org/wiki/Q2117576) | Puget Sound War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4797934](https://www.wikidata.org/wiki/Q4797934) | Puna de Atacama dispute | — | <2 mapped states and P1120 missing or <1,000 |
| [Q12373234](https://www.wikidata.org/wiki/Q12373234) | Pühajärv War | — | no English article |
| [Q106104733](https://www.wikidata.org/wiki/Q106104733) | Q106104733 | — | no English article |
| [Q108182652](https://www.wikidata.org/wiki/Q108182652) | Q108182652 | — | no English article |
| [Q108332949](https://www.wikidata.org/wiki/Q108332949) | Q108332949 | — | no English article |
| [Q111685388](https://www.wikidata.org/wiki/Q111685388) | Q111685388 | — | no English article |
| [Q113452127](https://www.wikidata.org/wiki/Q113452127) | Q113452127 | — | no English article |
| [Q117406977](https://www.wikidata.org/wiki/Q117406977) | Q117406977 | — | no English article |
| [Q11869714](https://www.wikidata.org/wiki/Q11869714) | Q11869714 | — | no English article |
| [Q12145666](https://www.wikidata.org/wiki/Q12145666) | Q12145666 | — | no English article |
| [Q12360102](https://www.wikidata.org/wiki/Q12360102) | Q12360102 | — | no English article |
| [Q125913342](https://www.wikidata.org/wiki/Q125913342) | Q125913342 | — | no English article |
| [Q131179825](https://www.wikidata.org/wiki/Q131179825) | Q131179825 | — | no English article |
| [Q136555604](https://www.wikidata.org/wiki/Q136555604) | Q136555604 | — | no English article |
| [Q136815946](https://www.wikidata.org/wiki/Q136815946) | Q136815946 | — | no English article |
| [Q140529176](https://www.wikidata.org/wiki/Q140529176) | Q140529176 | — | no English article |
| [Q141861491](https://www.wikidata.org/wiki/Q141861491) | Q141861491 | — | no English article |
| [Q141861759](https://www.wikidata.org/wiki/Q141861759) | Q141861759 | — | no English article |
| [Q141862841](https://www.wikidata.org/wiki/Q141862841) | Q141862841 | — | no English article |
| [Q16679093](https://www.wikidata.org/wiki/Q16679093) | Q16679093 | — | no English article |
| [Q16710356](https://www.wikidata.org/wiki/Q16710356) | Q16710356 | — | no English article |
| [Q16713621](https://www.wikidata.org/wiki/Q16713621) | Q16713621 | — | no English article |
| [Q20583504](https://www.wikidata.org/wiki/Q20583504) | Q20583504 | — | no English article |
| [Q25437606](https://www.wikidata.org/wiki/Q25437606) | Q25437606 | — | no English article |
| [Q30935704](https://www.wikidata.org/wiki/Q30935704) | Q30935704 | — | no English article |
| [Q30958323](https://www.wikidata.org/wiki/Q30958323) | Q30958323 | — | no English article |
| [Q4137859](https://www.wikidata.org/wiki/Q4137859) | Q4137859 | — | no English article |
| [Q55701564](https://www.wikidata.org/wiki/Q55701564) | Q55701564 | — | no English article |
| [Q56366450](https://www.wikidata.org/wiki/Q56366450) | Q56366450 | — | no English article |
| [Q5742734](https://www.wikidata.org/wiki/Q5742734) | Q5742734 | — | no English article |
| [Q5832762](https://www.wikidata.org/wiki/Q5832762) | Q5832762 | — | no English article |
| [Q60848213](https://www.wikidata.org/wiki/Q60848213) | Q60848213 | — | no English article |
| [Q60972209](https://www.wikidata.org/wiki/Q60972209) | Q60972209 | — | no English article |
| [Q6107211](https://www.wikidata.org/wiki/Q6107211) | Q6107211 | — | no English article |
| [Q61129793](https://www.wikidata.org/wiki/Q61129793) | Q61129793 | — | no English article |
| [Q9067173](https://www.wikidata.org/wiki/Q9067173) | Q9067173 | — | no English article |
| [Q95179115](https://www.wikidata.org/wiki/Q95179115) | Q95179115 | — | no English article |
| [Q128395214](https://www.wikidata.org/wiki/Q128395214) | Qatari–Abu Dhabi War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q7267163](https://www.wikidata.org/wiki/Q7267163) | Qatari–Bahraini War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q130306550](https://www.wikidata.org/wiki/Q130306550) | Qing-Kyrgyz War | — | no English article |
| [Q28663219](https://www.wikidata.org/wiki/Q28663219) | Queipa Revolution | — | <2 mapped states and P1120 missing or <1,000 |
| [Q136483840](https://www.wikidata.org/wiki/Q136483840) | Rabih War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3070782](https://www.wikidata.org/wiki/Q3070782) | Rand Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q97268258](https://www.wikidata.org/wiki/Q97268258) | Rangia Raijmel | — | no English article |
| [Q122863857](https://www.wikidata.org/wiki/Q122863857) | Rebellion in Tskhinvali | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6102451](https://www.wikidata.org/wiki/Q6102451) | Rebellion of the Reserve Army and Protector of the Constitution and Laws | — | no English article |
| [Q135928069](https://www.wikidata.org/wiki/Q135928069) | Reconquest of Jubaland | — | <2 mapped states and P1120 missing or <1,000 |
| [Q13053166](https://www.wikidata.org/wiki/Q13053166) | Red Army invasion of Armenia | — | Red Army operation. Armenia has no contemporary GW polygon and Turkey was not a Red Army belligerent |
| [Q3119025](https://www.wikidata.org/wiki/Q3119025) | Red River War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q11061722](https://www.wikidata.org/wiki/Q11061722) | Red Turban Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q47007501](https://www.wikidata.org/wiki/Q47007501) | Repression of the Commune | — | no English article |
| [Q7315335](https://www.wikidata.org/wiki/Q7315335) | Reservoir war | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3727804](https://www.wikidata.org/wiki/Q3727804) | Restorative Liberal Revolution | — | <2 mapped states and P1120 missing or <1,000 |
| [Q12203914](https://www.wikidata.org/wiki/Q12203914) | Revolt of Cairo (1800) | — | <2 mapped states and P1120 missing or <1,000 |
| [Q118514](https://www.wikidata.org/wiki/Q118514) | Revolt of Czechoslovak Legion | — | part of Russian Civil War (Q79911) |
| [Q65313718](https://www.wikidata.org/wiki/Q65313718) | Revolt of Delvinë | — | no English article |
| [Q26835517](https://www.wikidata.org/wiki/Q26835517) | Revolt of Fier | — | no English article |
| [Q3460794](https://www.wikidata.org/wiki/Q3460794) | Revolt of Genoa | — | part of First Italian War of Independence (Q920894) |
| [Q11891827](https://www.wikidata.org/wiki/Q11891827) | Revolt of Saaremaa | — | no English article |
| [Q107316533](https://www.wikidata.org/wiki/Q107316533) | Revolt of Sidi Lazraq Belhaj | — | no English article |
| [Q3938025](https://www.wikidata.org/wiki/Q3938025) | Revolt of the Bersaglieri | — | no English article |
| [Q11864899](https://www.wikidata.org/wiki/Q11864899) | Revolt of the Ingrian Finns | — | <2 mapped states and P1120 missing or <1,000 |
| [Q538650](https://www.wikidata.org/wiki/Q538650) | Revolt of the Languedoc winegrowers | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1298798](https://www.wikidata.org/wiki/Q1298798) | Revolt of the Lash | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6102433](https://www.wikidata.org/wiki/Q6102433) | Revolt of the Polkos | — | part of Mexican-American War (Q6683) |
| [Q28478913](https://www.wikidata.org/wiki/Q28478913) | Revolt troops | — | no English article |
| [Q19911245](https://www.wikidata.org/wiki/Q19911245) | Revolution and Civil War in Daghestan | — | no English article |
| [Q7318719](https://www.wikidata.org/wiki/Q7318719) | Revolution of the Lances | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6107209](https://www.wikidata.org/wiki/Q6107209) | Revolution of the Reforms | — | <2 mapped states and P1120 missing or <1,000 |
| [Q696111](https://www.wikidata.org/wiki/Q696111) | Rice Riots of 1918 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q130803597](https://www.wikidata.org/wiki/Q130803597) | Rif revolt | — | no English article |
| [Q1382989](https://www.wikidata.org/wiki/Q1382989) | Rogue River Wars | — | <2 mapped states and P1120 missing or <1,000 |
| [Q12292667](https://www.wikidata.org/wiki/Q12292667) | Romanian involvement in the Balkan Wars | — | no English article |
| [Q3778687](https://www.wikidata.org/wiki/Q3778687) | Romanian War of Independence | — | part of Tenth Russo-Turkish War (Q174205) |
| [Q16692725](https://www.wikidata.org/wiki/Q16692725) | Rostov uprising | — | no English article |
| [Q266909](https://www.wikidata.org/wiki/Q266909) | Ruhr Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2065299](https://www.wikidata.org/wiki/Q2065299) | Rum Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q7382025](https://www.wikidata.org/wiki/Q7382025) | Russian conquest of Bukhara | — | <2 mapped states and P1120 missing or <1,000 |
| [Q23129421](https://www.wikidata.org/wiki/Q23129421) | Russian conquest of Chechnya and Dagestan | — | part of Caucasian War (Q382116) |
| [Q23039096](https://www.wikidata.org/wiki/Q23039096) | Russian conquest of the Caucasus | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2177009](https://www.wikidata.org/wiki/Q2177009) | Russian invasion of Manchuria | — | part of Boxer Rebellion (Q150229) |
| [Q21644269](https://www.wikidata.org/wiki/Q21644269) | Russian-Kokand War | — | no English article |
| [Q2737628](https://www.wikidata.org/wiki/Q2737628) | Russian–Circassian War | — | Intermittent campaigns. Use the dated Caucasian War from 1817 |
| [Q11079793](https://www.wikidata.org/wiki/Q11079793) | Russo-Iranian Wars | — | no English article |
| [Q60576787](https://www.wikidata.org/wiki/Q60576787) | Russo-Ottoman War | — | no English article |
| [Q8543350](https://www.wikidata.org/wiki/Q8543350) | Russo-Persian Wars | — | Separate Russo-Persian wars retained |
| [Q4400956](https://www.wikidata.org/wiki/Q4400956) | Russo-Tlingit War | — | no English article |
| [Q743046](https://www.wikidata.org/wiki/Q743046) | Russo-Turkish Wars | — | series of wars |
| [Q4403481](https://www.wikidata.org/wiki/Q4403481) | Sabinada | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5887865](https://www.wikidata.org/wiki/Q5887865) | Salaverry-Santa Cruz War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q123508153](https://www.wikidata.org/wiki/Q123508153) | Salvadoran Campaign of 1832 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3456422](https://www.wikidata.org/wiki/Q3456422) | San Blas Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q185263](https://www.wikidata.org/wiki/Q185263) | Santhal rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q135742223](https://www.wikidata.org/wiki/Q135742223) | Sarawak Uprising of 1836 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q133296999](https://www.wikidata.org/wiki/Q133296999) | Sasradilaga rebellion | — | part of Java War of 1825-1830 (Q2045508) |
| [Q49635016](https://www.wikidata.org/wiki/Q49635016) | Saudi–Mamluk of Iraq War | — | no English article |
| [Q7427175](https://www.wikidata.org/wiki/Q7427175) | Saudi–Rashidi War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q132156616](https://www.wikidata.org/wiki/Q132156616) | Second Anglo–Ashanti War | — | no English article |
| [Q16559098](https://www.wikidata.org/wiki/Q16559098) | Second Boer War from Basuto | — | no English article |
| [Q62024512](https://www.wikidata.org/wiki/Q62024512) | Second Chiang-Gui War | — | no English article |
| [Q6123727](https://www.wikidata.org/wiki/Q6123727) | Second Cristero War | — | no English article |
| [Q3025322](https://www.wikidata.org/wiki/Q3025322) | Second French invasion of Portugal | — | part of Napoleonic Wars (Q78994) |
| [Q135762097](https://www.wikidata.org/wiki/Q135762097) | Second French-Senussi War | — | no English article |
| [Q134691656](https://www.wikidata.org/wiki/Q134691656) | Second German expedition against the Nso' (1906) | — | no English article |
| [Q109285838](https://www.wikidata.org/wiki/Q109285838) | Second Herat War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6123725](https://www.wikidata.org/wiki/Q6123725) | Second Honduran Civil War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q233559](https://www.wikidata.org/wiki/Q233559) | Second Hundred Years' War | — | Centuries of Anglo-French rivalry |
| [Q233657](https://www.wikidata.org/wiki/Q233657) | Second Matabele War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2032554](https://www.wikidata.org/wiki/Q2032554) | Second Melillan campaign | — | <2 mapped states and P1120 missing or <1,000 |
| [Q12294927](https://www.wikidata.org/wiki/Q12294927) | Second Serbian–Ottoman War | — | part of Tenth Russo-Turkish War (Q174205) |
| [Q3849697](https://www.wikidata.org/wiki/Q3849697) | Second Silesian Uprising | — | no English article |
| [Q163270](https://www.wikidata.org/wiki/Q163270) | Second Thirty Years' War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q5561746](https://www.wikidata.org/wiki/Q5561746) | Second War between the Directory and Artigas in Entre Ríos | — | no English article |
| [Q900693](https://www.wikidata.org/wiki/Q900693) | Seminole Wars | — | Multiple Seminole wars |
| [Q4310388](https://www.wikidata.org/wiki/Q4310388) | Semyonov's Rebellion | — | part of Russian Civil War (Q79911) |
| [Q15847278](https://www.wikidata.org/wiki/Q15847278) | Seqiti War | — | no English article |
| [Q136669064](https://www.wikidata.org/wiki/Q136669064) | Serbian invasion of Kosovo | — | part of First Balkan War (Q177918) |
| [Q107435543](https://www.wikidata.org/wiki/Q107435543) | Serbian–Ottoman Wars | — | no English article |
| [Q4416705](https://www.wikidata.org/wiki/Q4416705) | Serbian–Ottoman Wars | — | <2 mapped states and P1120 missing or <1,000 |
| [Q48941491](https://www.wikidata.org/wiki/Q48941491) | Serezh Rebellion | — | no English article |
| [Q4518055](https://www.wikidata.org/wiki/Q4518055) | Sevastopol plague uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4411939](https://www.wikidata.org/wiki/Q4411939) | Sevastopol Uprising | — | no English article |
| [Q717127](https://www.wikidata.org/wiki/Q717127) | Seven Enemy Offensives | — | part of World War II (Q362) |
| [Q7460102](https://www.wikidata.org/wiki/Q7460102) | Shabin-Karahisar Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q140321634](https://www.wikidata.org/wiki/Q140321634) | Shammar-Obaidi war | — | <2 mapped states and P1120 missing or <1,000 |
| [Q107223474](https://www.wikidata.org/wiki/Q107223474) | Sheikh Bashir rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q17081443](https://www.wikidata.org/wiki/Q17081443) | Sheikh Khazal rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4379374](https://www.wikidata.org/wiki/Q4379374) | Sheksna Uprising | — | part of Russian Civil War (Q79911) |
| [Q64019715](https://www.wikidata.org/wiki/Q64019715) | Shoubak Revolt | — | no English article |
| [Q10788706](https://www.wikidata.org/wiki/Q10788706) | Siamese-Vietnamese Wars | — | series of wars |
| [Q2708273](https://www.wikidata.org/wiki/Q2708273) | Sicilian revolution of 1848 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3891492](https://www.wikidata.org/wiki/Q3891492) | Siege of the Loyola barracks | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3891598](https://www.wikidata.org/wiki/Q3891598) | Siege of the Montaña Barracks | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1018969](https://www.wikidata.org/wiki/Q1018969) | Siege of Van | — | <2 mapped states and P1120 missing or <1,000 |
| [Q138993158](https://www.wikidata.org/wiki/Q138993158) | Sigunting War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q703893](https://www.wikidata.org/wiki/Q703893) | Silesian Uprisings | — | <2 mapped states and P1120 missing or <1,000 |
| [Q31172818](https://www.wikidata.org/wiki/Q31172818) | Silungkang Rebellion | — | no English article |
| [Q12604645](https://www.wikidata.org/wiki/Q12604645) | Sincheok People's Rebellion | — | no English article |
| [Q106640290](https://www.wikidata.org/wiki/Q106640290) | Sino-Japanese Wars of 1893-1945 | — | no English article |
| [Q890975](https://www.wikidata.org/wiki/Q890975) | Sino-Soviet conflict | — | part of Chinese Civil War (Q179975) |
| [Q11871384](https://www.wikidata.org/wiki/Q11871384) | Sino–Mongolian War | — | no English article |
| [Q3778746](https://www.wikidata.org/wiki/Q3778746) | Sioux Wars | — | <2 mapped states and P1120 missing or <1,000 |
| [Q67940099](https://www.wikidata.org/wiki/Q67940099) | Sirte revolt | — | no English article |
| [Q24204921](https://www.wikidata.org/wiki/Q24204921) | Six Years' War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q16867411](https://www.wikidata.org/wiki/Q16867411) | Six-Day War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q20617481](https://www.wikidata.org/wiki/Q20617481) | Sixth Xhosa War | — | no English article |
| [Q1150620](https://www.wikidata.org/wiki/Q1150620) | Slovak invasion of Poland | — | <2 mapped states and P1120 missing or <1,000 |
| [Q163780](https://www.wikidata.org/wiki/Q163780) | Slovak National Uprising | — | part of World War II (Q362) |
| [Q751143](https://www.wikidata.org/wiki/Q751143) | Slovak Uprising 1848-1849 | — | part of Hungarian Revolution of 1848 (Q473716) |
| [Q177109](https://www.wikidata.org/wiki/Q177109) | Slovak–Hungarian War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q7547104](https://www.wikidata.org/wiki/Q7547104) | Snake War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q759986](https://www.wikidata.org/wiki/Q759986) | Sokehs Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3312247](https://www.wikidata.org/wiki/Q3312247) | Solís Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q55633506](https://www.wikidata.org/wiki/Q55633506) | Soninke-Marabout War | — | Intermittent European interventions in local conflicts |
| [Q130601874](https://www.wikidata.org/wiki/Q130601874) | Soninke-Marabout Wars | — | series of wars |
| [Q7565812](https://www.wikidata.org/wiki/Q7565812) | South African Wars | — | Multiple wars in Southern Africa |
| [Q16932264](https://www.wikidata.org/wiki/Q16932264) | South Sulawesi expedition | — | <2 mapped states and P1120 missing or <1,000 |
| [Q6165880](https://www.wikidata.org/wiki/Q6165880) | Soviet invasion of Manchuria | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2305266](https://www.wikidata.org/wiki/Q2305266) | Soviet invasion of Poland | — | part of World War II (Q362) |
| [Q22082249](https://www.wikidata.org/wiki/Q22082249) | Soviet invasion of South Sakhalin | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4202020](https://www.wikidata.org/wiki/Q4202020) | Soviet invasion of Xinjiang | — | <2 mapped states and P1120 missing or <1,000 |
| [Q573472](https://www.wikidata.org/wiki/Q573472) | Soviet-Bulgarian War | — | no English article |
| [Q3916827](https://www.wikidata.org/wiki/Q3916827) | Soviet-Finnish wars | — | Soviet-Finnish wars is a series |
| [Q60788453](https://www.wikidata.org/wiki/Q60788453) | Spanish coup of July 1936 in the Albacete province | — | <2 mapped states and P1120 missing or <1,000 |
| [Q8961](https://www.wikidata.org/wiki/Q8961) | Spanish reconquest of New Granada | — | part of Spanish American wars of independence (Q1123201) |
| [Q39194](https://www.wikidata.org/wiki/Q39194) | Spanish reconquest of Santo Domingo | — | part of Napoleonic Wars (Q78994) |
| [Q136108694](https://www.wikidata.org/wiki/Q136108694) | Spanish–Portuguese wars | — | series of wars |
| [Q5887880](https://www.wikidata.org/wiki/Q5887880) | Spanish–Russian War | — | Declaration without sustained combat |
| [Q16932897](https://www.wikidata.org/wiki/Q16932897) | Stalemate in Southern Palestine | — | <2 mapped states and P1120 missing or <1,000 |
| [Q134273980](https://www.wikidata.org/wiki/Q134273980) | Surchi Revolt | — | part of Iraqi revolt of 1920 (Q616851) |
| [Q16375691](https://www.wikidata.org/wiki/Q16375691) | Svaneti Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2446816](https://www.wikidata.org/wiki/Q2446816) | Sveaborg Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q125503739](https://www.wikidata.org/wiki/Q125503739) | Swedish–Tripolitanian war | — | part of First Barbary War (Q468293) |
| [Q12293731](https://www.wikidata.org/wiki/Q12293731) | Symbolic War | — | no English article |
| [Q16417840](https://www.wikidata.org/wiki/Q16417840) | Tabriz Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q811250](https://www.wikidata.org/wiki/Q811250) | Tambov Rebellion | — | part of Russian Civil War (Q79911) |
| [Q5794040](https://www.wikidata.org/wiki/Q5794040) | Tarija Question | — | <2 mapped states and P1120 missing or <1,000 |
| [Q9001194](https://www.wikidata.org/wiki/Q9001194) | Tarija War | — | part of War of the Confederation (Q601811) |
| [Q2372646](https://www.wikidata.org/wiki/Q2372646) | Tatarbunary Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q7690850](https://www.wikidata.org/wiki/Q7690850) | Te Kooti's War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q325314](https://www.wikidata.org/wiki/Q325314) | Tecumseh's War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1054657](https://www.wikidata.org/wiki/Q1054657) | Ten Days of Brescia | — | part of First Italian War of Independence (Q920894) |
| [Q474891](https://www.wikidata.org/wiki/Q474891) | Texas–Indian Wars | — | Multiple campaigns and governments |
| [Q26878183](https://www.wikidata.org/wiki/Q26878183) | Thassos Uprising | — | no English article |
| [Q137170837](https://www.wikidata.org/wiki/Q137170837) | the 1896 Yendi conflict | — | no English article |
| [Q3458285](https://www.wikidata.org/wiki/Q3458285) | Theriso revolt | — | <2 mapped states and P1120 missing or <1,000 |
| [Q134488493](https://www.wikidata.org/wiki/Q134488493) | Third Anglo–Asante War | — | no English article |
| [Q6123785](https://www.wikidata.org/wiki/Q6123785) | Third Argentine Civil War | — | no English article |
| [Q3540198](https://www.wikidata.org/wiki/Q3540198) | Third French invasion of Portugal | — | no English article |
| [Q1248722](https://www.wikidata.org/wiki/Q1248722) | Third Italian War of Independence | — | part of Austro-Prussian War (Q153650) |
| [Q137168312](https://www.wikidata.org/wiki/Q137168312) | Third Scutari-Ottoman War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q16009852](https://www.wikidata.org/wiki/Q16009852) | Third Seminole War | — | no English article |
| [Q9295929](https://www.wikidata.org/wiki/Q9295929) | Third Silesian Uprising | — | no English article |
| [Q13034576](https://www.wikidata.org/wiki/Q13034576) | Third Xhosa War | — | no English article |
| [Q7800572](https://www.wikidata.org/wiki/Q7800572) | Tican's Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1369423](https://www.wikidata.org/wiki/Q1369423) | Toledo War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1107316](https://www.wikidata.org/wiki/Q1107316) | Toplica Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q7826735](https://www.wikidata.org/wiki/Q7826735) | Torpedo Alley | — | part of World War II (Q362) |
| [Q19356854](https://www.wikidata.org/wiki/Q19356854) | Totoposte Wars | — | series of wars |
| [Q2632665](https://www.wikidata.org/wiki/Q2632665) | Tragic Week | — | <2 mapped states and P1120 missing or <1,000 |
| [Q10046375](https://www.wikidata.org/wiki/Q10046375) | Truku War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q16354042](https://www.wikidata.org/wiki/Q16354042) | Tukums Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q136528783](https://www.wikidata.org/wiki/Q136528783) | Tumbuka–Ngoni war | — | <2 mapped states and P1120 missing or <1,000 |
| [Q25067321](https://www.wikidata.org/wiki/Q25067321) | Tunisian-Sicilian War | — | no English article |
| [Q26962116](https://www.wikidata.org/wiki/Q26962116) | Tunisian–Algerian Wars | — | Multiple Tunisian and Algerian wars. Retain the dated 1807 war |
| [Q4466093](https://www.wikidata.org/wiki/Q4466093) | Turkestan sappers' uprising of 1912 | — | no English article |
| [Q140389960](https://www.wikidata.org/wiki/Q140389960) | Turkish invasion of Georgia | — | part of Turkish War of Independence (Q234738) |
| [Q16499676](https://www.wikidata.org/wiki/Q16499676) | Turkish Straits crisis | — | <2 mapped states and P1120 missing or <1,000 |
| [Q957586](https://www.wikidata.org/wiki/Q957586) | Turkish–Armenian War | — | part of Turkish War of Independence (Q234738) |
| [Q77458118](https://www.wikidata.org/wiki/Q77458118) | Turkoman Revolt of 1912–1913 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q116779660](https://www.wikidata.org/wiki/Q116779660) | Two-Liu War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q7810218](https://www.wikidata.org/wiki/Q7810218) | Tītokowaru's War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q85865139](https://www.wikidata.org/wiki/Q85865139) | Ukrainian nationalists–Soviet partisans conflict | — | no English article |
| [Q2479606](https://www.wikidata.org/wiki/Q2479606) | Ukrainian War of Independence | — | <2 mapped states and P1120 missing or <1,000 |
| [Q46967381](https://www.wikidata.org/wiki/Q46967381) | Ukrainian–Makhnovist War | — | no English article |
| [Q7884900](https://www.wikidata.org/wiki/Q7884900) | unification of Nepal | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1566835](https://www.wikidata.org/wiki/Q1566835) | Uprising in Montenegro | — | <2 mapped states and P1120 missing or <1,000 |
| [Q126934818](https://www.wikidata.org/wiki/Q126934818) | Uprising in the Upper Lake District | — | no English article |
| [Q119241110](https://www.wikidata.org/wiki/Q119241110) | Uprising in the Ural and Turgai regions | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1219590](https://www.wikidata.org/wiki/Q1219590) | Uprising in West-Hungary | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4709157](https://www.wikidata.org/wiki/Q4709157) | Uprising of Dervish Cara | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2143253](https://www.wikidata.org/wiki/Q2143253) | Urabi revolt | — | Retain the distinct Anglo-Egyptian intervention in 1882 |
| [Q4477441](https://www.wikidata.org/wiki/Q4477441) | Urfa Resistance | — | <2 mapped states and P1120 missing or <1,000 |
| [Q113245619](https://www.wikidata.org/wiki/Q113245619) | Urmia clashes | — | <2 mapped states and P1120 missing or <1,000 |
| [Q9367361](https://www.wikidata.org/wiki/Q9367361) | Ust-Usa uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1501025](https://www.wikidata.org/wiki/Q1501025) | Utah War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q7902616](https://www.wikidata.org/wiki/Q7902616) | Ute Wars | — | <2 mapped states and P1120 missing or <1,000 |
| [Q59768121](https://www.wikidata.org/wiki/Q59768121) | Valtellina Insurrection | — | no English article |
| [Q61750249](https://www.wikidata.org/wiki/Q61750249) | Veintemilla Revolution | — | no English article |
| [Q2882649](https://www.wikidata.org/wiki/Q2882649) | Venezuelan Civil War of 1848–1849 | — | <2 mapped states and P1120 missing or <1,000 |
| [Q8934](https://www.wikidata.org/wiki/Q8934) | Venezuelan War of Independence | — | part of Spanish American wars of independence (Q1123201) |
| [Q4110648](https://www.wikidata.org/wiki/Q4110648) | Vidlitskaya operation | — | no English article |
| [Q130342467](https://www.wikidata.org/wiki/Q130342467) | Vilnius conflict | — | Vilnius territorial dispute includes the Polish–Lithuanian War and years without fighting |
| [Q6107257](https://www.wikidata.org/wiki/Q6107257) | Vindicator revolution | — | <2 mapped states and P1120 missing or <1,000 |
| [Q18737255](https://www.wikidata.org/wiki/Q18737255) | Vinnytsia Bolshevik Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2720692](https://www.wikidata.org/wiki/Q2720692) | Vlora War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q7940702](https://www.wikidata.org/wiki/Q7940702) | Volta-Bani War | — | part of World War I (Q361) |
| [Q47486611](https://www.wikidata.org/wiki/Q47486611) | Vorarlberg insurrection | — | no English article |
| [Q136202807](https://www.wikidata.org/wiki/Q136202807) | Vute-Adamawa Expedition | — | no English article |
| [Q134690522](https://www.wikidata.org/wiki/Q134690522) | Wahehe War | — | no English article |
| [Q5887859](https://www.wikidata.org/wiki/Q5887859) | War between Artigas and Ramírez | — | no English article |
| [Q5671681](https://www.wikidata.org/wiki/Q5671681) | War between Artigas and the Directory | — | no English article |
| [Q7968590](https://www.wikidata.org/wiki/Q7968590) | War between the Argentine Confederation and the state of Buenos Aires | — | <2 mapped states and P1120 missing or <1,000 |
| [Q22667718](https://www.wikidata.org/wiki/Q22667718) | War for the Independence of Maynas | — | <2 mapped states and P1120 missing or <1,000 |
| [Q27653685](https://www.wikidata.org/wiki/Q27653685) | War in the Black Sea | — | no English article |
| [Q118247889](https://www.wikidata.org/wiki/Q118247889) | War of Laleia | — | no English article |
| [Q3398213](https://www.wikidata.org/wiki/Q3398213) | War of the Aggrieved | — | <2 mapped states and P1120 missing or <1,000 |
| [Q21082911](https://www.wikidata.org/wiki/Q21082911) | War of the Banu Yas | — | no English article |
| [Q684324](https://www.wikidata.org/wiki/Q684324) | War of the Fifth Coalition | — | part of Napoleonic Wars (Q78994) |
| [Q605977](https://www.wikidata.org/wiki/Q605977) | War of the Fourth Coalition | — | part of Napoleonic Wars (Q78994) |
| [Q77457310](https://www.wikidata.org/wiki/Q77457310) | War of the Generals | — | <2 mapped states and P1120 missing or <1,000 |
| [Q3119069](https://www.wikidata.org/wiki/Q3119069) | War of the Insane | — | <2 mapped states and P1120 missing or <1,000 |
| [Q1190696](https://www.wikidata.org/wiki/Q1190696) | War of the Oranges | — | part of War of the Second Coalition (Q26749) |
| [Q2724511](https://www.wikidata.org/wiki/Q2724511) | War of the Seventh Coalition | — | no English article |
| [Q138107](https://www.wikidata.org/wiki/Q138107) | War of the Sixth Coalition | — | part of Napoleonic Wars (Q78994) |
| [Q4122570](https://www.wikidata.org/wiki/Q4122570) | War of the South | — | part of Quasi-War (Q655480) |
| [Q249232](https://www.wikidata.org/wiki/Q249232) | War of the Third Coalition | — | part of Napoleonic Wars (Q78994) |
| [Q130417211](https://www.wikidata.org/wiki/Q130417211) | War over Mountainous Armenia | — | no English article |
| [Q666414](https://www.wikidata.org/wiki/Q666414) | Western Allied invasion of Germany | — | part of World War II (Q362) |
| [Q104640811](https://www.wikidata.org/wiki/Q104640811) | Whisky War | — | Whisky War was a nonviolent territorial dispute |
| [Q686474](https://www.wikidata.org/wiki/Q686474) | Whitsuntide events in Prague | — | <2 mapped states and P1120 missing or <1,000 |
| [Q4256410](https://www.wikidata.org/wiki/Q4256410) | Winnebago War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q134949](https://www.wikidata.org/wiki/Q134949) | Winter War | — | part of World War II (Q362) |
| [Q1362238](https://www.wikidata.org/wiki/Q1362238) | World War I outside Europe | — | no English article |
| [Q74109](https://www.wikidata.org/wiki/Q74109) | World War II in Albania | — | part of World War II (Q362) |
| [Q172068](https://www.wikidata.org/wiki/Q172068) | World War II in Yugoslav Macedonia | — | part of World War II (Q362) |
| [Q8037478](https://www.wikidata.org/wiki/Q8037478) | Woyane rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q339291](https://www.wikidata.org/wiki/Q339291) | Wuchang Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q70381515](https://www.wikidata.org/wiki/Q70381515) | WWII Greek Resistance infighting | — | no English article |
| [Q582594](https://www.wikidata.org/wiki/Q582594) | Xhosa Wars | — | series of wars |
| [Q3119015](https://www.wikidata.org/wiki/Q3119015) | Yakima War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q2341116](https://www.wikidata.org/wiki/Q2341116) | Yakut Revolt | — | part of Russian Civil War (Q79911) |
| [Q140320798](https://www.wikidata.org/wiki/Q140320798) | Yanina–Ottoman War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q8049168](https://www.wikidata.org/wiki/Q8049168) | Yaqui Wars | — | Intermittent Yaqui campaigns across governments |
| [Q5671376](https://www.wikidata.org/wiki/Q5671376) | Yaroslavl revolt | — | part of Russian Civil War (Q79911) |
| [Q8050376](https://www.wikidata.org/wiki/Q8050376) | Yavapai War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q8050377](https://www.wikidata.org/wiki/Q8050377) | Yavapai Wars | — | series of wars |
| [Q16191515](https://www.wikidata.org/wiki/Q16191515) | Yekaterinoslav Bolshevik Uprising | — | <2 mapped states and P1120 missing or <1,000 |
| [Q60771401](https://www.wikidata.org/wiki/Q60771401) | Yemeni–Ottoman conflicts | — | series of wars |
| [Q96415836](https://www.wikidata.org/wiki/Q96415836) | Yoruba Revolutionary Wars | — | series of wars |
| [Q12960723](https://www.wikidata.org/wiki/Q12960723) | Yugoslav Partisan-Chetnik conflict | — | part of World War II (Q362) |
| [Q8061347](https://www.wikidata.org/wiki/Q8061347) | Yunnan–Guangxi War | — | <2 mapped states and P1120 missing or <1,000 |
| [Q136108678](https://www.wikidata.org/wiki/Q136108678) | Zambezi wars | — | no English article |
| [Q8068635](https://www.wikidata.org/wiki/Q8068635) | Zeitun Rebellion | — | <2 mapped states and P1120 missing or <1,000 |
| [Q15927362](https://www.wikidata.org/wiki/Q15927362) | Zhili–Fengtian War | — | no English article |
| [Q10279818](https://www.wikidata.org/wiki/Q10279818) | Železnorudsk Uprising | — | no English article |
| [Q60232842](https://www.wikidata.org/wiki/Q60232842) | Ținutul Sării revolt | — | <2 mapped states and P1120 missing or <1,000 |

## Participant drops

All 2,742 dropped Wikidata actor-years from selected or merged conflicts, grouped by war, actor and reason. This includes out-of-period years trimmed by review, alliance items whose named members were evaluated individually and duplicate aliases. A discarded actor does not imply its state is absent when a different QID maps to it. Excluded whole wars appear above.

| War | Years dropped | Actor | Reason |
|---|---|---|---|
| Afghan Civil War (1928–1929) | 1928–1929 | [Basmachi movement](https://www.wikidata.org/wiki/Q255352) | no reviewed state mapping |
| Afghan Civil War (1928–1929) | 1928–1929 | [Saqqawists](https://www.wikidata.org/wiki/Q63255391) | no reviewed state mapping |
| Albanian revolt of 1910 | 1910 | [Albanians](https://www.wikidata.org/wiki/Q179248) | no reviewed state mapping |
| Albanian revolt of 1912 | 1912 | [Albanians](https://www.wikidata.org/wiki/Q179248) | no reviewed state mapping |
| Anglo-Egyptian War | 1882 | [Ahmed ‘Urabi](https://www.wikidata.org/wiki/Q365919) | no reviewed state mapping |
| Anglo-Egyptian War | 1882 | [Egypt](https://www.wikidata.org/wiki/Q79) | outside state dates |
| Anglo-Egyptian War | 1882 | [Tevfik Paşa](https://www.wikidata.org/wiki/Q374306) | no reviewed state mapping |
| Anglo-Nepalese War | 1814–1816 | [Garhwal Kingdom](https://www.wikidata.org/wiki/Q1381495) | no reviewed state mapping |
| Anglo-Nepalese War | 1814–1816 | [Kingdom of Sikkim](https://www.wikidata.org/wiki/Q3960459) | no reviewed state mapping |
| Anglo-Nepalese War | 1814–1816 | [Patiala State](https://www.wikidata.org/wiki/Q917553) | no reviewed state mapping |
| Anglo-Persian War | 1856–1857 | [Emirate of Afghanistan](https://www.wikidata.org/wiki/Q1335260) | Treaty partner without an Afghan expedition in Persia |
| Ararat rebellion | 1927–1931 | [Republic of Ararat](https://www.wikidata.org/wiki/Q150061) | no reviewed state mapping |
| Austro-Prussian War | 1866 | [Kingdom of Hanover](https://www.wikidata.org/wiki/Q164079) | no active polygon for hb:hanover |
| Austro-Prussian War | 1866 | [Kingdom of Saxony](https://www.wikidata.org/wiki/Q153015) | no active polygon for hb:saxony |
| Banjarmasin War | 1860–1863 | [Sultanate of Banjar](https://www.wikidata.org/wiki/Q1660566) | outside state dates |
| Benin Expedition of 1897 | 1897 | [Cape of Good Hope Station](https://www.wikidata.org/wiki/Q5035195) | no reviewed state mapping |
| Benin Expedition of 1897 | 1897 | [Harry Rawson](https://www.wikidata.org/wiki/Q723992) | no reviewed state mapping |
| Black Hawk War | 1832 | [British Band](https://www.wikidata.org/wiki/Q4969552) | no reviewed state mapping |
| Black Hawk War | 1832 | [Ho-Chunk](https://www.wikidata.org/wiki/Q1537653) | no reviewed state mapping |
| Black Hawk War | 1832 | [Menominee](https://www.wikidata.org/wiki/Q2447438) | no reviewed state mapping |
| Black Hawk War | 1832 | [Potawatomi](https://www.wikidata.org/wiki/Q1065583) | no reviewed state mapping |
| Black Hawk War | 1832 | [Sioux](https://www.wikidata.org/wiki/Q107434) | no reviewed state mapping |
| Boshin War | 1868–1869 | [Republic of Ezo](https://www.wikidata.org/wiki/Q714006) | no reviewed state mapping |
| Boxer Rebellion | 1899–1901 | [Adna Chaffee](https://www.wikidata.org/wiki/Q2541061) | no reviewed state mapping |
| Boxer Rebellion | 1899–1901 | [Alexei Kuropatkin](https://www.wikidata.org/wiki/Q527156) | no reviewed state mapping |
| Boxer Rebellion | 1899–1901 | [Alfred Gaselee](https://www.wikidata.org/wiki/Q4722709) | no reviewed state mapping |
| Boxer Rebellion | 1899–1901 | [Alfred von Waldersee](https://www.wikidata.org/wiki/Q60680) | no reviewed state mapping |
| Boxer Rebellion | 1899 | [Austria–Hungary](https://www.wikidata.org/wiki/Q28513) | Eight-Nation forces intervened from 1900 |
| Boxer Rebellion | 1899 | [British Empire](https://www.wikidata.org/wiki/Q8680) | Eight-Nation forces intervened from 1900 |
| Boxer Rebellion | 1899–1901 | [Claude Maxwell MacDonald](https://www.wikidata.org/wiki/Q1096957) | no reviewed state mapping |
| Boxer Rebellion | 1899–1901 | [Dong Fuxiang](https://www.wikidata.org/wiki/Q5295726) | no reviewed state mapping |
| Boxer Rebellion | 1899–1901 | [Edward Hobart Seymour](https://www.wikidata.org/wiki/Q694458) | no reviewed state mapping |
| Boxer Rebellion | 1899–1901 | [Eight-Nation Alliance](https://www.wikidata.org/wiki/Q320404) | no reviewed state mapping |
| Boxer Rebellion | 1899 | [Empire of Japan](https://www.wikidata.org/wiki/Q188712) | Eight-Nation forces intervened from 1900 |
| Boxer Rebellion | 1899–1901 | [Empress Dowager Cixi](https://www.wikidata.org/wiki/Q47842) | no reviewed state mapping |
| Boxer Rebellion | 1899 | [French Third Republic](https://www.wikidata.org/wiki/Q70802) | Eight-Nation forces intervened from 1900 |
| Boxer Rebellion | 1899–1901 | [Fukushima Yasumasa](https://www.wikidata.org/wiki/Q481405) | no reviewed state mapping |
| Boxer Rebellion | 1899 | [German Empire](https://www.wikidata.org/wiki/Q43287) | Eight-Nation forces intervened from 1900 |
| Boxer Rebellion | 1899–1901 | [Jiang Guiti](https://www.wikidata.org/wiki/Q10943557) | no reviewed state mapping |
| Boxer Rebellion | 1899 | [Kingdom of Italy](https://www.wikidata.org/wiki/Q172579) | Eight-Nation forces intervened from 1900 |
| Boxer Rebellion | 1899–1901 | [Ma Biao](https://www.wikidata.org/wiki/Q6720694) | no reviewed state mapping |
| Boxer Rebellion | 1899–1901 | [Ma Fulu](https://www.wikidata.org/wiki/Q6720729) | no reviewed state mapping |
| Boxer Rebellion | 1899–1901 | [Ma Fuxiang](https://www.wikidata.org/wiki/Q715098) | no reviewed state mapping |
| Boxer Rebellion | 1899–1901 | [Ma Haiyan](https://www.wikidata.org/wiki/Q13645645) | no reviewed state mapping |
| Boxer Rebellion | 1899–1901 | [Nie Shicheng](https://www.wikidata.org/wiki/Q2578502) | no reviewed state mapping |
| Boxer Rebellion | 1899–1901 | [Nikolai Linevich](https://www.wikidata.org/wiki/Q888207) | no reviewed state mapping |
| Boxer Rebellion | 1899 | [Russian Empire](https://www.wikidata.org/wiki/Q34266) | Eight-Nation forces intervened from 1900 |
| Boxer Rebellion | 1899–1901 | [Song Qing](https://www.wikidata.org/wiki/Q7561037) | no reviewed state mapping |
| Boxer Rebellion | 1899 | [United States](https://www.wikidata.org/wiki/Q30) | Eight-Nation forces intervened from 1900 |
| Boxer Rebellion | 1899–1901 | [Yuxian](https://www.wikidata.org/wiki/Q842272) | no reviewed state mapping |
| Boxer Rebellion | 1899–1901 | [Yìhéquán](https://www.wikidata.org/wiki/Q1335146) | no reviewed state mapping |
| Boxer Rebellion | 1899–1901 | [Zaiyi](https://www.wikidata.org/wiki/Q3112861) | no reviewed state mapping |
| Brazilian War of Independence | 1823–1824 | [United Kingdom of Portugal, Brazil and the Algarves](https://www.wikidata.org/wiki/Q903779) | Portuguese union until Brazilian independence |
| Burmese–Siamese War of 1809–12 | 1809–1812 | [Kedah](https://www.wikidata.org/wiki/Q188947) | no reviewed state mapping |
| Caste War of Yucatán | 1847–1901 | [British Honduras](https://www.wikidata.org/wiki/Q1643555) | no reviewed state mapping |
| Caste War of Yucatán | 1847–1901 | [Chan Santa Cruz](https://www.wikidata.org/wiki/Q1061582) | no reviewed state mapping |
| Caste War of Yucatán | 1847–1901 | [Republic of Yucatán](https://www.wikidata.org/wiki/Q671658) | no reviewed state mapping |
| Caste War of Yucatán | 1847–1901 | [United Kingdom of Great Britain and Ireland](https://www.wikidata.org/wiki/Q174193) | British role in the earlier phase only |
| Caucasian War | 1800–1827, 1860–1864 | [Caucasian Imamate](https://www.wikidata.org/wiki/Q2088141) | Imamate to Shamil's surrender |
| Caucasian War | 1859 | [Caucasian Imamate](https://www.wikidata.org/wiki/Q2088141) | no active polygon for hb:caucasian-imamate |
| Caucasian War | 1800–1864 | [Circassia](https://www.wikidata.org/wiki/Q1408764) | no reviewed state mapping |
| Caucasian War | 1800–1864 | [Principality of Guria](https://www.wikidata.org/wiki/Q2195101) | no reviewed state mapping |
| Caucasian War | 1800–1864 | [Principality of Mingrelia](https://www.wikidata.org/wiki/Q2907860) | no reviewed state mapping |
| Caucasian War | 1800–1864 | [Principality of Svaneti](https://www.wikidata.org/wiki/Q2919545) | no reviewed state mapping |
| Caucasian War | 1800–1816 | [Russian Empire](https://www.wikidata.org/wiki/Q34266) | Yermolov offensive through the final Circassian campaign |
| Chilean Civil War of 1829-1830 | 1829–1830 | [pelucones/conservadores](https://www.wikidata.org/wiki/Q7161789) | no reviewed state mapping |
| Chilean Civil War of 1829-1830 | 1829–1830 | [Pipiolos](https://www.wikidata.org/wiki/Q9060031) | no reviewed state mapping |
| Chincha Islands War | 1864–1865 | [Bolivia](https://www.wikidata.org/wiki/Q750) | Bolivian and Ecuadorian entry |
| Chincha Islands War | 1864 | [Chile](https://www.wikidata.org/wiki/Q298) | Chilean entry after Spanish ultimatum |
| Chincha Islands War | 1864–1865 | [Ecuador](https://www.wikidata.org/wiki/Q736) | Bolivian and Ecuadorian entry |
| Chinese Civil War | 1927–1945 | [Chinese Communist Party](https://www.wikidata.org/wiki/Q17427) | no reviewed state mapping |
| Chinese Civil War | 1927–1945 | [Kuomintang](https://www.wikidata.org/wiki/Q31113) | no reviewed state mapping |
| Cisplatine War | 1825–1828 | [Thirty-Three Orientals](https://www.wikidata.org/wiki/Q942460) | no reviewed state mapping |
| Cochinchina campaign | 1858–1862 | [United States](https://www.wikidata.org/wiki/Q30) | Isolated naval action outside the Franco-Spanish expedition |
| Conquest of Kafiristan | 1895–1896 | [Kafiristan](https://www.wikidata.org/wiki/Q1721082) | no reviewed state mapping |
| Cretan revolt of 1866–1869 | 1866–1869 | [Greeks](https://www.wikidata.org/wiki/Q539051) | no reviewed state mapping |
| Cretan revolt of 1866–1869 | 1866 | [Khedivate of Egypt](https://www.wikidata.org/wiki/Q127861) | outside state dates |
| Crimean War | 1853 | [British Empire](https://www.wikidata.org/wiki/Q8680) | British and French entry in March 1854 |
| Crimean War | 1855–1856 | [Caucasian Imamate](https://www.wikidata.org/wiki/Q2088141) | Shamil's Georgian campaigns |
| Crimean War | 1853–1856 | [Circassia](https://www.wikidata.org/wiki/Q1408764) | no reviewed state mapping |
| Crimean War | 1853–1856 | [Kingdom of Greece](https://www.wikidata.org/wiki/Q209065) | Greek volunteers do not imply war by Greece |
| Crimean War | 1853–1854 | [Kingdom of Sardinia](https://www.wikidata.org/wiki/Q165154) | Piedmontese expeditionary corps |
| Crimean War | 1853–1856 | [Principality of Mingrelia](https://www.wikidata.org/wiki/Q2907860) | no reviewed state mapping |
| Crimean War | 1853 | [Second French Empire](https://www.wikidata.org/wiki/Q71092) | British and French entry in March 1854 |
| Dakota War of 1862 | 1862 | [Dakota people](https://www.wikidata.org/wiki/Q16148367) | no reviewed state mapping |
| Dominican Restoration War | 1863–1864 | [Dominican Republic](https://www.wikidata.org/wiki/Q786) | no active polygon for hb:dominican-republic |
| Donghak Peasant Revolution | 1894–1895 | [Jeon Bong-jun](https://www.wikidata.org/wiki/Q489758) | no reviewed state mapping |
| Donghak Peasant Revolution | 1894–1895 | [Kim Gae-nam](https://www.wikidata.org/wiki/Q12586875) | no reviewed state mapping |
| Donghak Peasant Revolution | 1894–1895 | [Q12601432](https://www.wikidata.org/wiki/Q12601432) | no reviewed state mapping |
| Donghak Peasant Revolution | 1894–1895 | [Son Byong-hi](https://www.wikidata.org/wiki/Q488752) | no reviewed state mapping |
| Ecuadorian–Peruvian War | 1942 | [Ecuador](https://www.wikidata.org/wiki/Q736) | Ceasefire in 1941 before 1942 Rio Protocol |
| Ecuadorian–Peruvian War | 1942 | [Peru](https://www.wikidata.org/wiki/Q419) | Ceasefire in 1941 before 1942 Rio Protocol |
| Expedition of the Thousand | 1861 | [Kingdom of Sardinia](https://www.wikidata.org/wiki/Q165154) | no active polygon for hb:kingdom-of-sardinia |
| Expedition of the Thousand | 1861 | [Kingdom of the Two Sicilies](https://www.wikidata.org/wiki/Q180393) | no active polygon for hb:kingdom-of-the-two-sicilies |
| Expedition of the Thousand | 1860–1861 | [Redshirts](https://www.wikidata.org/wiki/Q2627502) | no reviewed state mapping |
| Farroupilha Revolution | 1835 | [Riograndense Republic](https://www.wikidata.org/wiki/Q162192) | outside state dates |
| First Anglo-Afghan War | 1840–1842 | [Emirate of Afghanistan](https://www.wikidata.org/wiki/Q1335260) | no active polygon for hb:afghanistan |
| First Balkan War | 1912–1913 | [Balkan League](https://www.wikidata.org/wiki/Q239225) | no reviewed state mapping |
| First Balkan War | 1912 | [Independent Albania](https://www.wikidata.org/wiki/Q582781) | no reviewed state mapping |
| First Barbary War | 1801–1805 | [Kingdom of Sicily](https://www.wikidata.org/wiki/Q188586) | no reviewed state mapping |
| First Barbary War | 1803–1805 | [Sweden](https://www.wikidata.org/wiki/Q34) | Swedish blockade until peace with Tripoli |
| First Boer War | 1880–1881 | [George Pomeroy Colley](https://www.wikidata.org/wiki/Q679286) | no reviewed state mapping |
| First Boer War | 1880–1881 | [Piet Cronjé](https://www.wikidata.org/wiki/Q591879) | no reviewed state mapping |
| First Boer War | 1880–1881 | [Piet Joubert](https://www.wikidata.org/wiki/Q469797) | no reviewed state mapping |
| First Boer War | 1880–1881 | [South African Republic](https://www.wikidata.org/wiki/Q550374) | no active polygon for hb:south-african-republic |
| First Carlist War | 1833–1840 | [Carlism](https://www.wikidata.org/wiki/Q679189) | no reviewed state mapping |
| First Carlist War | 1833–1840 | [Carlist army](https://www.wikidata.org/wiki/Q12254019) | First Carlist War) (no reviewed state mapping |
| First Carlist War | 1833–1840 | [Liberal Army](https://www.wikidata.org/wiki/Q12254018) | First Carlist War) (no reviewed state mapping |
| First Carlist War | 1833–1840 | [liberalism in Spain](https://www.wikidata.org/wiki/Q3816138) | no reviewed state mapping |
| First Italian War of Independence | 1849 | [Genoese](https://www.wikidata.org/wiki/Q121777085) | no reviewed state mapping |
| First Italian War of Independence | 1849 | [Grand Duchy of Tuscany](https://www.wikidata.org/wiki/Q154849) | Initial allied contingents before withdrawals |
| First Italian War of Independence | 1849 | [Kingdom of the Two Sicilies](https://www.wikidata.org/wiki/Q180393) | Initial allied contingents before withdrawals |
| First Italian War of Independence | 1849 | [Papal States](https://www.wikidata.org/wiki/Q170174) | Initial allied contingents before withdrawals |
| First Italo-Ethiopian War | 1894 | [Ethiopian Empire](https://www.wikidata.org/wiki/Q207521) | Coatit campaign to Addis Ababa treaty |
| First Italo-Ethiopian War | 1894 | [Kingdom of Italy](https://www.wikidata.org/wiki/Q172579) | Coatit campaign to Addis Ababa treaty |
| First Mandigo War | 1882–1886 | [Samorian state](https://www.wikidata.org/wiki/Q568712) | no reviewed state mapping |
| First Serbian Uprising | 1804–1813 | [Hacı Mustafa Paşa](https://www.wikidata.org/wiki/Q2900407) | no reviewed state mapping |
| First Serbian Uprising | 1804–1813 | [Karađorđe](https://www.wikidata.org/wiki/Q315172) | no reviewed state mapping |
| First Serbian Uprising | 1804–1813 | [Miloš Obrenović I](https://www.wikidata.org/wiki/Q297557) | no reviewed state mapping |
| First Serbian Uprising | 1804 | [Revolutionary Serbia](https://www.wikidata.org/wiki/Q16086793) | no active polygon for hb:serbia |
| First Serbian Uprising | 1804–1813 | [Veljko Petrović](https://www.wikidata.org/wiki/Q701281) | no reviewed state mapping |
| First Serbian–Ottoman War | 1877–1878 | [Ottoman Empire](https://www.wikidata.org/wiki/Q12560) | First campaign until the armistice |
| First Serbian–Ottoman War | 1877–1878 | [Principality of Serbia](https://www.wikidata.org/wiki/Q684030) | First campaign until the armistice |
| First Serbian–Ottoman War | 1876–1878 | [Russian Empire](https://www.wikidata.org/wiki/Q34266) | Volunteers only in the first Serbian campaign |
| First Sino-Japanese War | 1895 | [Republic of Formosa](https://www.wikidata.org/wiki/Q319881) | no reviewed state mapping |
| Flagstaff War | 1845–1846 | [Māori](https://www.wikidata.org/wiki/Q6122670) | no reviewed state mapping |
| Franco-Prussian War | 1870 | [German Empire](https://www.wikidata.org/wiki/Q43287) | outside state dates |
| Franco-Prussian War | 1871 | [Grand Duchy of Baden](https://www.wikidata.org/wiki/Q186320) | outside state dates |
| Franco-Prussian War | 1871 | [Kingdom of Bavaria](https://www.wikidata.org/wiki/Q154195) | outside state dates |
| Franco-Prussian War | 1871 | [Kingdom of Württemberg](https://www.wikidata.org/wiki/Q159631) | outside state dates |
| Franco-Prussian War | 1871 | [North German Confederation](https://www.wikidata.org/wiki/Q150981) | outside state dates |
| Franco-Prussian War | 1871 | [Second French Empire](https://www.wikidata.org/wiki/Q71092) | outside state dates |
| Franco-Turkish War | 1918 | [Government of the Grand National Assembly](https://www.wikidata.org/wiki/Q2949827) | outside state dates |
| French conquest of Algeria | 1830–1904 | [Emirate of Abdelkader](https://www.wikidata.org/wiki/Q3591817) | no reviewed state mapping |
| French conquest of Algeria | 1848–1904 | [July Monarchy](https://www.wikidata.org/wiki/Q58202) | Invasion through the surrender of Abdelkader |
| French conquest of Algeria | 1830–1904 | [Kel Ahaggar](https://www.wikidata.org/wiki/Q1738137) | no reviewed state mapping |
| French conquest of Algeria | 1830–1904 | [Kingdom of At Abbas](https://www.wikidata.org/wiki/Q3446243) | no reviewed state mapping |
| French conquest of Algeria | 1830–1904 | [Ottoman Empire](https://www.wikidata.org/wiki/Q12560) | Ottoman suzerainty alone |
| French conquest of Algeria | 1830–1904 | [Sultanate of Tuggurt](https://www.wikidata.org/wiki/Q18415401) | no reviewed state mapping |
| Great Sioux War of 1876 | 1876–1877 | [Arapaho people](https://www.wikidata.org/wiki/Q626136) | no reviewed state mapping |
| Great Sioux War of 1876 | 1876–1877 | [Cheyennes](https://www.wikidata.org/wiki/Q322951) | no reviewed state mapping |
| Great Sioux War of 1876 | 1876–1877 | [Crow Nation](https://www.wikidata.org/wiki/Q331789) | no reviewed state mapping |
| Great Sioux War of 1876 | 1876–1877 | [Dakota people](https://www.wikidata.org/wiki/Q16148367) | no reviewed state mapping |
| Great Sioux War of 1876 | 1876–1877 | [Lakota people](https://www.wikidata.org/wiki/Q333049) | no reviewed state mapping |
| Great Sioux War of 1876 | 1876–1877 | [Pawnee Nation](https://www.wikidata.org/wiki/Q750947) | no reviewed state mapping |
| Great Sioux War of 1876 | 1876–1877 | [Shoshone](https://www.wikidata.org/wiki/Q26774) | no reviewed state mapping |
| Greco-Turkish War of 1897 | 1897 | [Greeks](https://www.wikidata.org/wiki/Q539051) | no reviewed state mapping |
| Greco-Turkish War of 1897 | 1897 | [International Squadron](https://www.wikidata.org/wiki/Q16848199) | no reviewed state mapping |
| Greek War of Independence | 1821–1829 | [Greeks](https://www.wikidata.org/wiki/Q539051) | no reviewed state mapping |
| Haitian Revolution | 1803 | [Saint-Domingue](https://www.wikidata.org/wiki/Q861551) | no active polygon for hb:saint-domingue |
| Hauran Druze Rebellion | 1909–1910 | [Druze](https://www.wikidata.org/wiki/Q163943) | no reviewed state mapping |
| Hungarian Revolution of 1848 | 1848–1849 | [Kingdom of Hungary](https://www.wikidata.org/wiki/Q171150) | outside state dates |
| Hungarian Revolution of 1848 | 1848–1849 | [Kingdom of Hungary](https://www.wikidata.org/wiki/Q253094) | no reviewed state mapping |
| Hungarian Revolution of 1848 | 1848 | [Russian Empire](https://www.wikidata.org/wiki/Q34266) | Russian intervention and independent Hungarian government |
| Hungarian Revolution of 1848 | 1848–1849 | [Slovak National Council](https://www.wikidata.org/wiki/Q2778673) | no reviewed state mapping |
| Hungarian-Czechoslovak-România War | 1918 | [First Czechoslovak Republic](https://www.wikidata.org/wiki/Q140359) | Czechoslovak fighting in Slovakia |
| Hungarian-Czechoslovak-România War | 1918 | [First Hungarian Republic](https://www.wikidata.org/wiki/Q516160) | Hungarian forces before Soviet republic |
| Hungarian-Czechoslovak-România War | 1918 | [Hungarian Soviet Republic](https://www.wikidata.org/wiki/Q243652) | outside state dates |
| Hungarian–Romanian War | 1918 | [First Hungarian Republic](https://www.wikidata.org/wiki/Q516160) | no active polygon for gw:310 |
| Hungarian–Romanian War | 1920 | [First Hungarian Republic](https://www.wikidata.org/wiki/Q516160) | outside state dates |
| Hungarian–Romanian War | 1918, 1920 | [Hungarian Soviet Republic](https://www.wikidata.org/wiki/Q243652) | outside state dates |
| Hungarian–Romanian War | 1920 | [Kingdom of Romania](https://www.wikidata.org/wiki/Q203493) | Occupation continued into 1920 after August 1919 collapse of Hungarian forces |
| Hungarian–Romanian War | 1918–1920 | [Odesa Soviet Republic](https://www.wikidata.org/wiki/Q2078820) | no reviewed state mapping |
| Ilinden–Preobrazhenie Uprising | 1903 | [Internal Macedonian Revolutionary Organization](https://www.wikidata.org/wiki/Q488297) | no reviewed state mapping |
| Ilinden–Preobrazhenie Uprising | 1903 | [Supreme Macedonian-Adrianople Committee](https://www.wikidata.org/wiki/Q3396942) | no reviewed state mapping |
| Indian Mutiny of 1857 | 1857–1858 | [Birjis Qadir](https://www.wikidata.org/wiki/Q4916371) | no reviewed state mapping |
| Indian Mutiny of 1857 | 1857–1858 | [Dhir Shumsher Rana](https://www.wikidata.org/wiki/Q20096130) | no reviewed state mapping |
| Indian Mutiny of 1857 | 1857–1858 | [Gwalior State](https://www.wikidata.org/wiki/Q1557792) | no reviewed state mapping |
| Indian Mutiny of 1857 | 1857–1858 | [Jhansi](https://www.wikidata.org/wiki/Q242995) | no reviewed state mapping |
| Indian Mutiny of 1857 | 1857–1858 | [Jung Bahadur Rana](https://www.wikidata.org/wiki/Q2355896) | no reviewed state mapping |
| Indian Mutiny of 1857 | 1857–1858 | [Kunwar Singh](https://www.wikidata.org/wiki/Q3595882) | no reviewed state mapping |
| Indian Mutiny of 1857 | 1857–1858 | [Nana Sahib](https://www.wikidata.org/wiki/Q951444) | no reviewed state mapping |
| Indian Mutiny of 1857 | 1857–1858 | [Oudh State](https://www.wikidata.org/wiki/Q18129046) | no reviewed state mapping |
| Indian Mutiny of 1857 | 1857–1858 | [Rani Lakshmibai](https://www.wikidata.org/wiki/Q181878) | no reviewed state mapping |
| Indian Mutiny of 1857 | 1857–1858 | [Sepoy](https://www.wikidata.org/wiki/Q697185) | no reviewed state mapping |
| Indian Mutiny of 1857 | 1857–1858 | [Tulsipur State](https://www.wikidata.org/wiki/Q5915498) | no reviewed state mapping |
| Indonesian National Revolution | 1945 | [Indonesia](https://www.wikidata.org/wiki/Q252) | July 1 polygon is still the colonial Dutch East Indies before the proclamation |
| Iraqi revolt of 1920 | 1920 | [Assyrians](https://www.wikidata.org/wiki/Q377085) | no reviewed state mapping |
| Iraqi revolt of 1920 | 1920 | [Kurds](https://www.wikidata.org/wiki/Q12223) | no reviewed state mapping |
| Irish War of Independence | 1919–1921 | [Irish Republic](https://www.wikidata.org/wiki/Q1140152) | no active polygon for gw:205 |
| Italo-Turkish War | 1911–1912 | [Emirate of Asir](https://www.wikidata.org/wiki/Q1656908) | no reviewed state mapping |
| Italo-Turkish War | 1911–1912 | [Senussi](https://www.wikidata.org/wiki/Q171296) | no reviewed state mapping |
| Japanese invasion of Manchuria | 1931–1932 | [Imperial Japanese Army](https://www.wikidata.org/wiki/Q276535) | no reviewed state mapping |
| Japanese invasion of Manchuria | 1931–1932 | [National Revolutionary Army](https://www.wikidata.org/wiki/Q714843) | no reviewed state mapping |
| Java War of 1825-1830 | 1825–1830 | [Javanese](https://www.wikidata.org/wiki/Q49209) | no reviewed state mapping |
| Khalifa Ben Asker's revolt | 1915–1918 | [Tunisians](https://www.wikidata.org/wiki/Q2459831) | no reviewed state mapping |
| Laotian Rebellion | 1826–1828 | [Anouvong](https://www.wikidata.org/wiki/Q560843) | no reviewed state mapping |
| Laotian Rebellion | 1826–1828 | [Chao Raxavong Ngao](https://www.wikidata.org/wiki/Q1984149) | no reviewed state mapping |
| Laotian Rebellion | 1826–1828 | [Chaophraya Bodindecha](https://www.wikidata.org/wiki/Q506655) | Sing Singhaseni) (no reviewed state mapping |
| Laotian Rebellion | 1828 | [Kingdom of Vientiane](https://www.wikidata.org/wiki/Q1141632) | no active polygon for hb:kingdom-of-vientiane |
| Laotian Rebellion | 1826–1828 | [Maha Sakdi Balaseb](https://www.wikidata.org/wiki/Q1884736) | no reviewed state mapping |
| Laotian Rebellion | 1826–1828 | [Nguyen dynasty](https://www.wikidata.org/wiki/Q6500483) | Vietnamese asylum and mediation insufficient for combat |
| Laotian Rebellion | 1826–1828 | [Nyô](https://www.wikidata.org/wiki/Q2188213) | no reviewed state mapping |
| Laotian Rebellion | 1826–1828 | [Tissa of Vientiane](https://www.wikidata.org/wiki/Q65643758) | no reviewed state mapping |
| Liberal Wars | 1828–1834 | [liberals](https://www.wikidata.org/wiki/Q1816490) | no reviewed state mapping |
| Liberal Wars | 1828–1834 | [Miguelista](https://www.wikidata.org/wiki/Q2756861) | no reviewed state mapping |
| Liberian–Grebo War | 1875–1876 | [Grebo people](https://www.wikidata.org/wiki/Q1164772) | no reviewed state mapping |
| Lithuanian–Soviet War | 1918–1919 | [Lithuanian–Byelorussian Soviet Socialist Republic](https://www.wikidata.org/wiki/Q76236) | no reviewed state mapping |
| Lithuanian–Soviet War | 1918 | [Weimar Republic](https://www.wikidata.org/wiki/Q41304) | German troops against Red Army from 1919 |
| Little War | 1879–1880 | [Ejército Libertador Cubano](https://www.wikidata.org/wiki/Q3049553) | no reviewed state mapping |
| Mahdist War | 1881–1883, 1886–1887, 1889–1895 | [British Empire](https://www.wikidata.org/wiki/Q8680) | Suakin and Nile campaigns then Suakin and reconquest |
| Mahdist War | 1881–1896, 1898–1899 | [Congo Free State](https://www.wikidata.org/wiki/Q76048) | Congo Free State expedition at Rejaf |
| Mahdist War | 1881–1884, 1890–1899 | [Ethiopian Empire](https://www.wikidata.org/wiki/Q207521) | Ethiopian frontier fighting through Gallabat |
| Mahdist War | 1896–1899 | [French Sudan](https://www.wikidata.org/wiki/Q508014) | no reviewed state mapping |
| Mahdist War | 1885 | [Khedivate of Egypt](https://www.wikidata.org/wiki/Q127861) | no active polygon for hb:egypt |
| Mahdist War | 1881–1889, 1891–1892, 1895, 1897–1899 | [Kingdom of Italy](https://www.wikidata.org/wiki/Q172579) | Agordat and Kassala campaigns |
| Mahdist War | 1881–1899 | [Mahdist Sudan](https://www.wikidata.org/wiki/Q3125368) | no reviewed state mapping |
| Majimaji War | 1905–1907 | [Bena people](https://www.wikidata.org/wiki/Q1115893) | no reviewed state mapping |
| Majimaji War | 1905–1907 | [Kinjikitile Ngwale](https://www.wikidata.org/wiki/Q876815) | no reviewed state mapping |
| Majimaji War | 1905–1907 | [Makonde people](https://www.wikidata.org/wiki/Q48885) | no reviewed state mapping |
| Majimaji War | 1905–1907 | [Matumbi people](https://www.wikidata.org/wiki/Q472597) | no reviewed state mapping |
| Majimaji War | 1905–1907 | [Mwera people](https://www.wikidata.org/wiki/Q3624332) | no reviewed state mapping |
| Majimaji War | 1905–1907 | [Ngindo people](https://www.wikidata.org/wiki/Q1570205) | no reviewed state mapping |
| Majimaji War | 1905–1907 | [Ngoni people](https://www.wikidata.org/wiki/Q17109664) | no reviewed state mapping |
| Majimaji War | 1905–1907 | [Pogoro people](https://www.wikidata.org/wiki/Q3393218) | no reviewed state mapping |
| Majimaji War | 1905–1907 | [Zaramo people](https://www.wikidata.org/wiki/Q147725) | no reviewed state mapping |
| Malissori uprising | 1911 | [Albanians](https://www.wikidata.org/wiki/Q179248) | no reviewed state mapping |
| Mexican Revolution | 1910–1920 | [Emiliano Zapata](https://www.wikidata.org/wiki/Q41718) | no reviewed state mapping |
| Mexican Revolution | 1910–1920 | [Francisco I. Madero](https://www.wikidata.org/wiki/Q216766) | no reviewed state mapping |
| Mexican Revolution | 1910–1920 | [Q192278](https://www.wikidata.org/wiki/Q192278) | no reviewed state mapping |
| Mexican-American War | 1847–1848 | [California Republic](https://www.wikidata.org/wiki/Q17557) | Bear Flag revolt only |
| Mexican-American War | 1847 | [Centralist Republic of Mexico](https://www.wikidata.org/wiki/Q5062192) | outside state dates |
| Modoc War | 1872–1873 | [Modoc Nation](https://www.wikidata.org/wiki/Q6889563) | no reviewed state mapping |
| Mokrani Revolt | 1871–1872 | [Kingdom of At Abbas](https://www.wikidata.org/wiki/Q3446243) | no reviewed state mapping |
| Montenegrin–Ottoman War of 1852–53 | 1852 | [Principality of Montenegro](https://www.wikidata.org/wiki/Q779011) | no active polygon for hb:montenegro |
| Napoleonic Wars | 1808–1809 | [Captaincy General of Santo Domingo](https://www.wikidata.org/wiki/Q2919465) | no reviewed state mapping |
| Napoleonic Wars | 1814 | [Denmark–Norway](https://www.wikidata.org/wiki/Q62651) | no active polygon for hb:denmark-norway |
| Napoleonic Wars | 1807–1808 | [Duchy of Warsaw](https://www.wikidata.org/wiki/Q152115) | no active polygon for hb:duchy-of-warsaw |
| Napoleonic Wars | 1806–1807 | [Frederick William III of Prussia](https://www.wikidata.org/wiki/Q37134) | no reviewed state mapping |
| Napoleonic Wars | 1805–1806 | [Holy Roman Empire](https://www.wikidata.org/wiki/Q12548) | no reviewed state mapping |
| Napoleonic Wars | 1806–1807 | [Jérôme Bonaparte](https://www.wikidata.org/wiki/Q151087) | no reviewed state mapping |
| Napoleonic Wars | 1805 | [Kingdom of Bavaria](https://www.wikidata.org/wiki/Q154195) | outside state dates |
| Napoleonic Wars | 1815 | [Kingdom of Hanover](https://www.wikidata.org/wiki/Q164079) | no active polygon for hb:hanover |
| Napoleonic Wars | 1814 | [Kingdom of Italy](https://www.wikidata.org/wiki/Q223936) | Napoleonic) (no active polygon for hb:napoleonic-italy |
| Napoleonic Wars | 1806 | [Kingdom of Naples](https://www.wikidata.org/wiki/Q173065) | no active polygon for hb:kingdom-of-naples |
| Napoleonic Wars | 1808 | [Kingdom of Naples](https://www.wikidata.org/wiki/Q173065) | outside state dates |
| Napoleonic Wars | 1815 | [Kingdom of Naples](https://www.wikidata.org/wiki/Q48779892) | Napoleonic) (no active polygon for hb:napoleonic-kingdom-of-naples |
| Napoleonic Wars | 1812–1813 | [Kingdom of Prussia](https://www.wikidata.org/wiki/Q27306) | no active polygon for hb:prussia |
| Napoleonic Wars | 1805–1806 | [Kingdom of Sicily](https://www.wikidata.org/wiki/Q188586) | no reviewed state mapping |
| Napoleonic Wars | 1808 | [Kingdom of Westphalia](https://www.wikidata.org/wiki/Q153943) | no active polygon for hb:kingdom-of-westphalia |
| Napoleonic Wars | 1806–1807 | [Louis Bonaparte](https://www.wikidata.org/wiki/Q7729) | no reviewed state mapping |
| Napoleonic Wars | 1815 | [Restoration in Switzerland](https://www.wikidata.org/wiki/Q568452) | no reviewed state mapping |
| Napoleonic Wars | 1810–1811, 1815 | [Russian Empire](https://www.wikidata.org/wiki/Q34266) | Third and Fourth coalitions then Finnish and Galician campaigns and invasion of Russia through Paris |
| Napoleonic Wars | 1808–1814 | [Spain under Joseph Bonaparte](https://www.wikidata.org/wiki/Q1709185) | no reviewed state mapping |
| Napoleonic Wars | 1810 | [Sweden](https://www.wikidata.org/wiki/Q34) | Swedish Pomerania and Finnish war then Leipzig and Denmark |
| Nez Perce War | 1877 | [Nez Perce](https://www.wikidata.org/wiki/Q1123923) | no reviewed state mapping |
| Nez Perce War | 1877 | [Palus people](https://www.wikidata.org/wiki/Q2526730) | no reviewed state mapping |
| North-West Rebellion | 1885 | [Canada](https://www.wikidata.org/wiki/Q16) | no Cliopatria continuation for GW 20 |
| November Uprising | 1830–1831 | [Congress Poland](https://www.wikidata.org/wiki/Q221457) | no reviewed state mapping |
| Ottoman–Wahhabi war | 1811–1818 | [Saudi Arabia](https://www.wikidata.org/wiki/Q851) | outside state dates |
| Paraguayan War | 1864 | [Argentina](https://www.wikidata.org/wiki/Q414) | Triple Alliance formed after invasion of Corrientes |
| Paraguayan War | 1870 | [Paraguay](https://www.wikidata.org/wiki/Q733) | no active polygon for hb:paraguay |
| Paraguayan War | 1864–1870 | [Triple Alliance](https://www.wikidata.org/wiki/Q15051546) | no reviewed state mapping |
| Paraguayan War | 1864 | [Uruguay](https://www.wikidata.org/wiki/Q77) | Triple Alliance formed after invasion of Corrientes |
| Pastry War | 1838–1839 | [Republic of Texas](https://www.wikidata.org/wiki/Q170588) | Naval presence or mediation without entry into war |
| Pastry War | 1838–1839 | [United Kingdom of Great Britain and Ireland](https://www.wikidata.org/wiki/Q174193) | Naval presence or mediation without entry into war |
| Pastry War | 1838–1839 | [United States](https://www.wikidata.org/wiki/Q30) | Naval presence or mediation without entry into war |
| Peruvian Pacification War | 1836 | [Bolivia](https://www.wikidata.org/wiki/Q750) | no active polygon for hb:bolivia |
| Peruvian Pacification War | 1836 | [Peru](https://www.wikidata.org/wiki/Q419) | no active polygon for hb:peru |
| Philippine–American War | 1899–1902 | [First Philippine Republic](https://www.wikidata.org/wiki/Q1361989) | no reviewed state mapping |
| Platine War | 1851–1852 | [Corrientes Province](https://www.wikidata.org/wiki/Q44758) | no reviewed state mapping |
| Platine War | 1851–1852 | [Entre Ríos Province](https://www.wikidata.org/wiki/Q44762) | no reviewed state mapping |
| Platine War | 1851–1852 | [Federalist Party](https://www.wikidata.org/wiki/Q2481616) | no reviewed state mapping |
| Platine War | 1851–1852 | [National Party](https://www.wikidata.org/wiki/Q1549793) | no reviewed state mapping |
| Platine War | 1851–1852 | [Unitarian Party](https://www.wikidata.org/wiki/Q2697988) | no reviewed state mapping |
| Polish–Ukrainian War | 1918 | [Second Polish Republic](https://www.wikidata.org/wiki/Q207272) | no active polygon for gw:290 |
| Polish–Ukrainian War | 1918–1919 | [West Ukrainian People's Republic](https://www.wikidata.org/wiki/Q457167) | no reviewed state mapping |
| Portuguese Conquest of the Banda Oriental | 1820 | [Federal League](https://www.wikidata.org/wiki/Q2625228) | no active polygon for hb:federal-league |
| Portuguese Conquest of the Banda Oriental | 1816–1820 | [United Provinces of the Río de la Plata](https://www.wikidata.org/wiki/Q738144) | Buenos Aires did not send forces to fight the invasion |
| Portuguese conquest of the Gaza Empire | 1895 | [Gaza Empire](https://www.wikidata.org/wiki/Q3780537) | no reviewed state mapping |
| Quasi-War | 1800 | [Haitians](https://www.wikidata.org/wiki/Q4131845) | no reviewed state mapping |
| Quasi-War | 1800 | [Kingdom of Great Britain](https://www.wikidata.org/wiki/Q161885) | Naval cooperation without entry into the Franco-American conflict |
| Rebellions of 1837 | 1837–1838 | [Patriote movement](https://www.wikidata.org/wiki/Q4345968) | no reviewed state mapping |
| Red Cloud's War | 1866–1868 | [Arapaho people](https://www.wikidata.org/wiki/Q626136) | no reviewed state mapping |
| Red Cloud's War | 1866–1868 | [Cheyennes](https://www.wikidata.org/wiki/Q322951) | no reviewed state mapping |
| Red Cloud's War | 1866–1868 | [Crazy Horse](https://www.wikidata.org/wiki/Q44555) | no reviewed state mapping |
| Red Cloud's War | 1866–1868 | [Lakota people](https://www.wikidata.org/wiki/Q333049) | no reviewed state mapping |
| Red Cloud's War | 1866–1868 | [Red Cloud](https://www.wikidata.org/wiki/Q312721) | no reviewed state mapping |
| Red Cloud's War | 1866–1868 | [Sioux](https://www.wikidata.org/wiki/Q107434) | no reviewed state mapping |
| Rif War | 1911–1924 | [French Third Republic](https://www.wikidata.org/wiki/Q70802) | Rif forces attacked French positions in 1925 |
| Rif War | 1911–1927 | [Republic of the Rif](https://www.wikidata.org/wiki/Q37102) | no reviewed state mapping |
| Rif War | 1911–1927 | [Riffian people](https://www.wikidata.org/wiki/Q1541828) | no reviewed state mapping |
| Rif War | 1911–1920 | [Spain under the Restoration](https://www.wikidata.org/wiki/Q1044536) | Annual offensive. Exclude earlier intermittent campaigns |
| Royalist War | 1822 | [Bourbon Restoration in France](https://www.wikidata.org/wiki/Q207162) | French expedition and Trocadero Q104541845 |
| Royalist War | 1822–1823 | [Liberal Triennium](https://www.wikidata.org/wiki/Q238809) | no reviewed state mapping |
| Royalist War | 1822–1823 | [Partidas realistas](https://www.wikidata.org/wiki/Q115800139) | no reviewed state mapping |
| Russian Civil War | 1918 | [Adolf Taimi](https://www.wikidata.org/wiki/Q2655547) | no reviewed state mapping |
| Russian Civil War | 1918 | [Ali Aaltonen](https://www.wikidata.org/wiki/Q937151) | no reviewed state mapping |
| Russian Civil War | 1918 | [August Wesley](https://www.wikidata.org/wiki/Q11853387) | no reviewed state mapping |
| Russian Civil War | 1917–1922 | [Australia](https://www.wikidata.org/wiki/Q408) | Australian volunteers in British units rather than Australian combat units |
| Russian Civil War | 1918–1920 | [Baltische Landeswehr](https://www.wikidata.org/wiki/Q708111) | no reviewed state mapping |
| Russian Civil War | 1919–1921 | [Byelorussian Soviet Socialist Republic](https://www.wikidata.org/wiki/Q2895) | no reviewed state mapping |
| Russian Civil War | 1918 | [Carl Gustaf Emil Mannerheim](https://www.wikidata.org/wiki/Q152306) | no reviewed state mapping |
| Russian Civil War | 1918 | [Czechoslovakia](https://www.wikidata.org/wiki/Q33946) | no active polygon for gw:315 |
| Russian Civil War | 1918–1920 | [Democratic Republic of Georgia](https://www.wikidata.org/wiki/Q245160) | no reviewed state mapping |
| Russian Civil War | 1918 | [Eero Haapalainen](https://www.wikidata.org/wiki/Q2595428) | no reviewed state mapping |
| Russian Civil War | 1918 | [Eino Rahja](https://www.wikidata.org/wiki/Q972912) | no reviewed state mapping |
| Russian Civil War | 1918 | [Ernst Linder](https://www.wikidata.org/wiki/Q533189) | no reviewed state mapping |
| Russian Civil War | 1918 | [Ernst Löfström](https://www.wikidata.org/wiki/Q4256778) | no reviewed state mapping |
| Russian Civil War | 1918 | [Estonia](https://www.wikidata.org/wiki/Q191) | no active polygon for gw:366 |
| Russian Civil War | 1918 | [Evert Eloranta](https://www.wikidata.org/wiki/Q1364664) | no reviewed state mapping |
| Russian Civil War | 1918 | [Finnish Socialist Workers' Republic](https://www.wikidata.org/wiki/Q1811029) | no reviewed state mapping |
| Russian Civil War | 1918 | [Georgy Bulatsel](https://www.wikidata.org/wiki/Q3073726) | no reviewed state mapping |
| Russian Civil War | 1918 | [Hannes Ignatius](https://www.wikidata.org/wiki/Q4348333) | no reviewed state mapping |
| Russian Civil War | 1918 | [Hans Kalm](https://www.wikidata.org/wiki/Q433626) | no reviewed state mapping |
| Russian Civil War | 1918 | [Hjalmar Frisell](https://www.wikidata.org/wiki/Q4346176) | no reviewed state mapping |
| Russian Civil War | 1918 | [Hugo Meurer](https://www.wikidata.org/wiki/Q88083) | no reviewed state mapping |
| Russian Civil War | 1918 | [Hugo Salmela](https://www.wikidata.org/wiki/Q2470755) | no reviewed state mapping |
| Russian Civil War | 1917–1922 | [Joseph Stalin](https://www.wikidata.org/wiki/Q855) | no reviewed state mapping |
| Russian Civil War | 1918 | [Karl Fredrik Wilkama](https://www.wikidata.org/wiki/Q4345721) | no reviewed state mapping |
| Russian Civil War | 1918 | [Kullervo Manner](https://www.wikidata.org/wiki/Q935974) | no reviewed state mapping |
| Russian Civil War | 1918 | [Latvia](https://www.wikidata.org/wiki/Q211) | no active polygon for gw:367 |
| Russian Civil War | 1917–1922 | [Leon Trotsky](https://www.wikidata.org/wiki/Q33391) | no reviewed state mapping |
| Russian Civil War | 1919–1921 | [Lithuanian–Byelorussian Soviet Socialist Republic](https://www.wikidata.org/wiki/Q76236) | no reviewed state mapping |
| Russian Civil War | 1918 | [Martin Wetzer](https://www.wikidata.org/wiki/Q3737806) | no reviewed state mapping |
| Russian Civil War | 1918 | [Mihail Svetšnikov](https://www.wikidata.org/wiki/Q4355573) | no reviewed state mapping |
| Russian Civil War | 1918 | [Otto von Brandenstein](https://www.wikidata.org/wiki/Q11886042) | no reviewed state mapping |
| Russian Civil War | 1919–1921 | [Polish Socialistic Soviet Republic](https://www.wikidata.org/wiki/Q24948646) | no reviewed state mapping |
| Russian Civil War | 1917–1922 | [Red Army](https://www.wikidata.org/wiki/Q251395) | no reviewed state mapping |
| Russian Civil War | 1918 | [Red Guards](https://www.wikidata.org/wiki/Q2006649) | no reviewed state mapping |
| Russian Civil War | 1918 | [Rüdiger von der Goltz](https://www.wikidata.org/wiki/Q61959) | no reviewed state mapping |
| Russian Civil War | 1921 | [Second Polish Republic](https://www.wikidata.org/wiki/Q207272) | Polish–Soviet fighting ended with October 1920 armistice Q186284 |
| Russian Civil War | 1918–1920 | [Transcaucasian Democratic Federative Republic](https://www.wikidata.org/wiki/Q330756) | no reviewed state mapping |
| Russian Civil War | 1919–1921 | [Ukrainian Soviet Socialist Republic](https://www.wikidata.org/wiki/Q133356) | no reviewed state mapping |
| Russian Civil War | 1918 | [Verner Lehtimäki](https://www.wikidata.org/wiki/Q4260443) | no reviewed state mapping |
| Russian Civil War | 1917–1922 | [Vladimir Lenin](https://www.wikidata.org/wiki/Q1394) | no reviewed state mapping |
| Russian Civil War | 1921–1922 | [White Army](https://www.wikidata.org/wiki/Q3851355) | no reviewed state mapping |
| Russian Civil War | 1918 | [White Guard](https://www.wikidata.org/wiki/Q2014199) | no reviewed state mapping |
| Russian Civil War | 1917–1922 | [White movement](https://www.wikidata.org/wiki/Q104309) | no reviewed state mapping |
| Russian Civil War | 1918 | [Whites](https://www.wikidata.org/wiki/Q4115002) | no reviewed state mapping |
| Sadiavahy Rebellion | 1915–1917 | [Antandroy](https://www.wikidata.org/wiki/Q1772245) | no reviewed state mapping |
| Sadiavahy Rebellion | 1915–1917 | [Bara people](https://www.wikidata.org/wiki/Q721750) | no reviewed state mapping |
| Sadiavahy Rebellion | 1915–1917 | [Mahafaly people](https://www.wikidata.org/wiki/Q218808) | no reviewed state mapping |
| Samoan Civil War | 1886–1887, 1889–1894 | [German Empire](https://www.wikidata.org/wiki/Q43287) | German landing at Vailele |
| Samoan Civil War | 1886–1894 | [Malietoa Laupepa](https://www.wikidata.org/wiki/Q2893054) | no reviewed state mapping |
| Samoan Civil War | 1886–1894 | [Mata'afa Iosefo](https://www.wikidata.org/wiki/Q1340618) | no reviewed state mapping |
| Second Anglo-Sikh war | 1849 | [Sikh Empire](https://www.wikidata.org/wiki/Q83572) | no active polygon for hb:sikh-empire |
| Second Boer War | 1899–1902 | [Alfred Milner, 1st Viscount Milner](https://www.wikidata.org/wiki/Q356361) | no reviewed state mapping |
| Second Boer War | 1899–1900 | [Australia](https://www.wikidata.org/wiki/Q408) | outside state dates |
| Second Boer War | 1899–1902 | [British Ceylon](https://www.wikidata.org/wiki/Q918153) | no reviewed state mapping |
| Second Boer War | 1899–1902 | [British Raj](https://www.wikidata.org/wiki/Q129286) | Indian transport and medical support without Indian Army combat |
| Second Boer War | 1899–1902 | [Christiaan de Wet](https://www.wikidata.org/wiki/Q547828) | no reviewed state mapping |
| Second Boer War | 1899–1902 | [Colony of New Zealand](https://www.wikidata.org/wiki/Q5148518) | no reviewed state mapping |
| Second Boer War | 1899–1902 | [Frederick Roberts, 1st Earl Roberts](https://www.wikidata.org/wiki/Q335008) | no reviewed state mapping |
| Second Boer War | 1899–1902 | [Joseph Chamberlain](https://www.wikidata.org/wiki/Q315999) | no reviewed state mapping |
| Second Boer War | 1899–1902 | [Koos de la Rey](https://www.wikidata.org/wiki/Q380938) | no reviewed state mapping |
| Second Boer War | 1899–1902 | [Louis Botha](https://www.wikidata.org/wiki/Q159397) | no reviewed state mapping |
| Second Boer War | 1899–1902 | [Martinus Theunis Steyn](https://www.wikidata.org/wiki/Q2355196) | no reviewed state mapping |
| Second Boer War | 1902 | [Orange Free State](https://www.wikidata.org/wiki/Q218023) | outside state dates |
| Second Boer War | 1899–1902 | [Paul Kruger](https://www.wikidata.org/wiki/Q244407) | no reviewed state mapping |
| Second Boer War | 1899–1902 | [Piet Cronjé](https://www.wikidata.org/wiki/Q591879) | no reviewed state mapping |
| Second Boer War | 1899–1902 | [Piet Joubert](https://www.wikidata.org/wiki/Q469797) | no reviewed state mapping |
| Second Boer War | 1899–1902 | [Redvers Buller](https://www.wikidata.org/wiki/Q726293) | no reviewed state mapping |
| Second Boer War | 1899–1902 | [Robert Gascoyne-Cecil, 3rd Marquess of Salisbury](https://www.wikidata.org/wiki/Q243705) | no reviewed state mapping |
| Second Boer War | 1899–1902 | [Schalk Willem Burger](https://www.wikidata.org/wiki/Q282482) | no reviewed state mapping |
| Second Boer War | 1902 | [South African Republic](https://www.wikidata.org/wiki/Q550374) | outside state dates |
| Second Egyptian-Ottoman War | 1839, 1841 | [Austrian Empire](https://www.wikidata.org/wiki/Q131964) | British and Austrian naval intervention on the Syrian coast |
| Second Egyptian-Ottoman War | 1839–1841 | [July Monarchy](https://www.wikidata.org/wiki/Q58202) | Diplomacy or alignment without combat in the Syrian campaign |
| Second Egyptian-Ottoman War | 1839–1841 | [Kingdom of Prussia](https://www.wikidata.org/wiki/Q27306) | Diplomacy or alignment without combat in the Syrian campaign |
| Second Egyptian-Ottoman War | 1839–1841 | [Kingdom of Spain](https://www.wikidata.org/wiki/Q3399982) | Diplomacy or alignment without combat in the Syrian campaign |
| Second Egyptian-Ottoman War | 1839–1841 | [Russian Empire](https://www.wikidata.org/wiki/Q34266) | Diplomacy or alignment without combat in the Syrian campaign |
| Second Egyptian-Ottoman War | 1839, 1841 | [United Kingdom of Great Britain and Ireland](https://www.wikidata.org/wiki/Q174193) | British and Austrian naval intervention on the Syrian coast |
| Second Franco-Dahomean War | 1892–1894 | [Dahomey](https://www.wikidata.org/wiki/Q468814) | no reviewed state mapping |
| Second Italo-Ethiopian War | 1937 | [Ethiopian Empire](https://www.wikidata.org/wiki/Q207521) | Conventional Ethiopian campaign to May 1936 |
| Second Italo-Ethiopian War | 1937 | [Kingdom of Italy](https://www.wikidata.org/wiki/Q172579) | Capture of Addis Ababa in May 1936 |
| Second Mandingo War | 1891–1895 | [Samorian state](https://www.wikidata.org/wiki/Q568712) | no reviewed state mapping |
| Second Opium War | 1856 | [Second French Empire](https://www.wikidata.org/wiki/Q71092) | French expedition from Canton |
| Second Opium War | 1857–1860 | [United States](https://www.wikidata.org/wiki/Q30) | US naval fighting at the Barrier Forts only |
| Second Portuguese–Ovimbundu War | 1890–1901 | [Kingdom of Portugal](https://www.wikidata.org/wiki/Q45670) | Bailundo revolt and Portuguese conquest |
| Second Portuguese–Ovimbundu War | 1890–1904 | [Ovimbundu people](https://www.wikidata.org/wiki/Q1257799) | no reviewed state mapping |
| Second Samoan Civil War | 1898–1899 | [German Empire](https://www.wikidata.org/wiki/Q43287) | German backing without a German expedition against the Anglo-American forces |
| Second Samoan Civil War | 1898 | [United Kingdom of Great Britain and Ireland](https://www.wikidata.org/wiki/Q174193) | Naval bombardment of Apia and fighting around Vailele |
| Second Samoan Civil War | 1898 | [United States](https://www.wikidata.org/wiki/Q30) | Naval bombardment of Apia and fighting around Vailele |
| Second Schleswig War | 1864 | [German Confederation](https://www.wikidata.org/wiki/Q151624) | no reviewed state mapping |
| Second Seminole War | 1835–1842 | [Seminole](https://www.wikidata.org/wiki/Q474202) | no reviewed state mapping |
| Second Sino-Japanese War | 1937–1938 | [Taiwan](https://www.wikidata.org/wiki/Q865) | no reviewed state mapping |
| Sheikh Said rebellion | 1925 | [Azadi](https://www.wikidata.org/wiki/Q793465) | no reviewed state mapping |
| Simko Shikak revolt | 1918–1922 | [Assyrian volunteers](https://www.wikidata.org/wiki/Q108179348) | no reviewed state mapping |
| Simko Shikak revolt | 1918–1922 | [Iraq Levies](https://www.wikidata.org/wiki/Q6067754) | no reviewed state mapping |
| Simko Shikak revolt | 1918–1922 | [Kurds](https://www.wikidata.org/wiki/Q12223) | no reviewed state mapping |
| Soviet–Japanese border conflicts | 1932–1937 | [Empire of Japan](https://www.wikidata.org/wiki/Q188712) | Lake Khasan (1938) and Khalkhin Gol (1939); 1932–1937 incidents were skirmishes |
| Soviet–Japanese border conflicts | 1932–1939 | [Manchukuo](https://www.wikidata.org/wiki/Q30623) | no reviewed state mapping |
| Soviet–Japanese border conflicts | 1932–1938 | [Mongolian People's Republic](https://www.wikidata.org/wiki/Q212056) | Khalkhin Gol; earlier border incidents were skirmishes, not war |
| Soviet–Japanese border conflicts | 1932–1937 | [Soviet Union](https://www.wikidata.org/wiki/Q15180) | Lake Khasan (1938) and Khalkhin Gol (1939); 1932–1937 incidents were skirmishes |
| Spanish American wars of independence | 1808–1824, 1826–1833 | [Bolivia](https://www.wikidata.org/wiki/Q750) | Upper Peru at the end of the independence war |
| Spanish American wars of independence | 1808–1811, 1815–1816, 1827–1833 | [Chile](https://www.wikidata.org/wiki/Q298) | Chilean independence and Chiloé expedition |
| Spanish American wars of independence | 1817–1819 | [Chile](https://www.wikidata.org/wiki/Q298) | no active polygon for hb:chile |
| Spanish American wars of independence | 1808–1820, 1824–1833 | [First Mexican Empire](https://www.wikidata.org/wiki/Q285658) | Independence and fighting at Veracruz |
| Spanish American wars of independence | 1821 | [First Mexican Empire](https://www.wikidata.org/wiki/Q285658) | no active polygon for hb:mexico |
| Spanish American wars of independence | 1812 | [First Republic of Venezuela](https://www.wikidata.org/wiki/Q8935) | no active polygon for hb:venezuela |
| Spanish American wars of independence | 1808–1818, 1827–1833 | [Gran Colombia](https://www.wikidata.org/wiki/Q199821) | Boyacá through the Peruvian campaigns |
| Spanish American wars of independence | 1819–1821 | [Gran Colombia](https://www.wikidata.org/wiki/Q199821) | no active polygon for hb:gran-colombia |
| Spanish American wars of independence | 1810–1811 | [Manuel Belgrano](https://www.wikidata.org/wiki/Q315507) | no reviewed state mapping |
| Spanish American wars of independence | 1808–1820, 1827–1833 | [Peru](https://www.wikidata.org/wiki/Q419) | Peruvian independence through the siege of Callao |
| Spanish American wars of independence | 1821 | [Peru](https://www.wikidata.org/wiki/Q419) | no active polygon for hb:peru |
| Spanish American wars of independence | 1813 | [Second Republic of Venezuela](https://www.wikidata.org/wiki/Q8950) | no active polygon for hb:venezuela |
| Spanish American wars of independence | 1808, 1827–1828, 1830–1833 | [Spanish Empire](https://www.wikidata.org/wiki/Q80702) | Royalist campaigns through Callao and last Mexican expedition |
| Spanish American wars of independence | 1808–1809, 1825–1833 | [United Provinces of the Río de la Plata](https://www.wikidata.org/wiki/Q738144) | Argentine independence and Army of the Andes |
| Spanish American wars of independence | 1810 | [United Provinces of the Río de la Plata](https://www.wikidata.org/wiki/Q738144) | no active polygon for hb:rio-de-la-plata |
| Spanish Civil War | 1936–1939 | [French Third Republic](https://www.wikidata.org/wiki/Q70802) | Aid and volunteers without state combat units |
| Spanish Civil War | 1936–1939 | [Mexico](https://www.wikidata.org/wiki/Q96) | Arms and diplomatic support without state combat units |
| Spanish Civil War | 1936–1939 | [Nationalist faction](https://www.wikidata.org/wiki/Q2742116) | no reviewed state mapping |
| Spanish Civil War | 1936–1939 | [Republican faction](https://www.wikidata.org/wiki/Q3456351) | no reviewed state mapping |
| Spanish Civil War | 1939 | [Soviet Union](https://www.wikidata.org/wiki/Q15180) | Soviet pilots and tank crews withdrawn in 1938 |
| Spanish–American War | 1898 | [Republic of Cuba](https://www.wikidata.org/wiki/Q14905932) | outside state dates |
| Spanish–American War | 1898 | [Revolutionary Government of the Philippines](https://www.wikidata.org/wiki/Q53553879) | no reviewed state mapping |
| Taiping Rebellion | 1851–1852 | [Taiping Heavenly Kingdom](https://www.wikidata.org/wiki/Q3486676) | no active polygon for hb:taiping-heavenly-kingdom |
| Ten Years' War | 1868–1878 | [Ejército Libertador Cubano](https://www.wikidata.org/wiki/Q3049553) | no reviewed state mapping |
| Ten Years' War | 1868–1873 | [Spain under the Restoration](https://www.wikidata.org/wiki/Q1044536) | outside state dates |
| Tenth Russo-Turkish War | 1877–1878 | [Principality of Bulgaria](https://www.wikidata.org/wiki/Q815731) | no reviewed state mapping |
| Texas Revolution | 1835–1836 | [Mexican Texas](https://www.wikidata.org/wiki/Q1315810) | no reviewed state mapping |
| Texas Revolution | 1835 | [Republic of Texas](https://www.wikidata.org/wiki/Q170588) | outside state dates |
| Third Anglo-Burmese War | 1885 | [Konbaung dynasty](https://www.wikidata.org/wiki/Q1062422) | no active polygon for hb:burma |
| Third Carlist War | 1872–1876 | [Carlism](https://www.wikidata.org/wiki/Q679189) | no reviewed state mapping |
| Third Carlist War | 1872–1876 | [Carlist army](https://www.wikidata.org/wiki/Q117814596) | no reviewed state mapping |
| Third Carlist War | 1872–1876 | [First Spanish Republic](https://www.wikidata.org/wiki/Q497777) | no reviewed state mapping |
| Third Carlist War | 1872–1876 | [liberalism in Spain](https://www.wikidata.org/wiki/Q3816138) | no reviewed state mapping |
| Third Mandingo War | 1897–1898 | [Samorian state](https://www.wikidata.org/wiki/Q568712) | no reviewed state mapping |
| Tirah Campaign | 1897–1898 | [Afridi](https://www.wikidata.org/wiki/Q384643) | no reviewed state mapping |
| Tirah Campaign | 1897–1898 | [Chamkani](https://www.wikidata.org/wiki/Q5069815) | no reviewed state mapping |
| Tirah Campaign | 1897–1898 | [Orakzai](https://www.wikidata.org/wiki/Q7099348) | no reviewed state mapping |
| Tunisian-Algerian War of 1807 | 1807 | [Beylik of Constantine](https://www.wikidata.org/wiki/Q12195985) | no reviewed state mapping |
| Turco-Egyptian conquest of Sudan | 1822–1824 | [Sennar Sultanate](https://www.wikidata.org/wiki/Q1475713) | outside state dates |
| Turco-Egyptian conquest of Sudan | 1820–1824 | [Shaigiya people](https://www.wikidata.org/wiki/Q7462404) | no reviewed state mapping |
| Turco-Egyptian conquest of Sudan | 1820–1824 | [Sultanate of Darfur](https://www.wikidata.org/wiki/Q1474791) | Darfur conquered separately in the 1870s |
| Turkish War of Independence | 1919–1923 | [Democratic Republic of Georgia](https://www.wikidata.org/wiki/Q245160) | no reviewed state mapping |
| Turkish War of Independence | 1919–1923 | [First Republic of Armenia](https://www.wikidata.org/wiki/Q139670) | no reviewed state mapping |
| Turkish War of Independence | 1922–1923 | [French Third Republic](https://www.wikidata.org/wiki/Q70802) | Franco-Turkish fighting ended by Ankara agreement |
| Turkish War of Independence | 1919, 1923 | [Government of the Grand National Assembly](https://www.wikidata.org/wiki/Q2949827) | Mudanya armistice before 1923 peace treaty |
| Turkish War of Independence | 1923 | [Kingdom of Greece](https://www.wikidata.org/wiki/Q209065) | Greco-Turkish War Q87138 ended with Mudanya armistice |
| Turkish War of Independence | 1919–1923 | [Kingdom of Italy](https://www.wikidata.org/wiki/Q172579) | Occupation of Antalya without fighting Ankara |
| Turkish War of Independence | 1919 | [Kurds](https://www.wikidata.org/wiki/Q12223) | no reviewed state mapping |
| Turkish War of Independence | 1919–1923 | [Kuva-yi Inzibatiye](https://www.wikidata.org/wiki/Q2760925) | no reviewed state mapping |
| Turkish War of Independence | 1919–1923 | [Kuva-yi Milliye](https://www.wikidata.org/wiki/Q1794757) | no reviewed state mapping |
| Turkish War of Independence | 1923 | [Ottoman Empire](https://www.wikidata.org/wiki/Q12560) | Ottoman forces before abolition of sultanate |
| Turkish War of Independence | 1919–1923 | [Turkish National Movement](https://www.wikidata.org/wiki/Q6302107) | no reviewed state mapping |
| Turkish War of Independence | 1919–1923 | [United Kingdom of Great Britain and Ireland](https://www.wikidata.org/wiki/Q174193) | Occupation and Chanak standoff without open war with Ankara |
| Turkish War of Independence | 1919–1923 | [United States](https://www.wikidata.org/wiki/Q30) | US naval observers and relief rather than belligerents |
| Ukrainian–Soviet War | 1917–1921 | [Armed Forces of South Russia](https://www.wikidata.org/wiki/Q2992254) | no reviewed state mapping |
| Ukrainian–Soviet War | 1917, 1919–1921 | [German Empire](https://www.wikidata.org/wiki/Q43287) | Intervention after Brest-Litovsk |
| Ukrainian–Soviet War | 1917–1921 | [Makhnovshchina](https://www.wikidata.org/wiki/Q1436243) | no reviewed state mapping |
| Ukrainian–Soviet War | 1917–1919, 1921 | [Second Polish Republic](https://www.wikidata.org/wiki/Q207272) | Kyiv offensive and Polish alliance with Ukrainian government |
| Ukrainian–Soviet War | 1917–1921 | [Ukrainian People's Republic](https://www.wikidata.org/wiki/Q243610) | no reviewed state mapping |
| Ukrainian–Soviet War | 1917–1921 | [Ukrainian Soviet Socialist Republic](https://www.wikidata.org/wiki/Q133356) | no reviewed state mapping |
| Uruguayan War | 1864–1865 | [Argentina](https://www.wikidata.org/wiki/Q414) | Argentine support for Flores without formal military intervention |
| Uruguayan War | 1864–1865 | [Colorado Party](https://www.wikidata.org/wiki/Q1430823) | no reviewed state mapping |
| Uruguayan War | 1864–1865 | [Federalist Party](https://www.wikidata.org/wiki/Q2481616) | no reviewed state mapping |
| Uruguayan War | 1864–1865 | [National Party](https://www.wikidata.org/wiki/Q1549793) | no reviewed state mapping |
| Uruguayan War | 1864–1865 | [Unitarian Party](https://www.wikidata.org/wiki/Q2697988) | no reviewed state mapping |
| Victorio's War | 1879–1880 | [Apache](https://www.wikidata.org/wiki/Q102090) | no reviewed state mapping |
| War in southern Vietnam | 1945 | [Vietnamese Independence League](https://www.wikidata.org/wiki/Q190949) | no reviewed state mapping |
| War of 1812 | 1813–1814 | [Andrew Jackson](https://www.wikidata.org/wiki/Q11817) | no reviewed state mapping |
| War of 1812 | 1812–1814 | [Black Seminoles](https://www.wikidata.org/wiki/Q1315711) | no reviewed state mapping |
| War of 1812 | 1812–1815 | [Cherokee](https://www.wikidata.org/wiki/Q105405) | no reviewed state mapping |
| War of 1812 | 1812–1815 | [Choctaw](https://www.wikidata.org/wiki/Q324516) | no reviewed state mapping |
| War of 1812 | 1812–1814 | [filibuster](https://www.wikidata.org/wiki/Q3073738) | no reviewed state mapping |
| War of 1812 | 1813–1814 | [John Coffee](https://www.wikidata.org/wiki/Q440946) | no reviewed state mapping |
| War of 1812 | 1813–1814 | [Menawa](https://www.wikidata.org/wiki/Q326288) | no reviewed state mapping |
| War of 1812 | 1812–1814 | [militia](https://www.wikidata.org/wiki/Q153936) | no reviewed state mapping |
| War of 1812 | 1812–1815 | [Muscogee](https://www.wikidata.org/wiki/Q51705) | no reviewed state mapping |
| War of 1812 | 1812–1815 | [Ojibwe](https://www.wikidata.org/wiki/Q255872) | no reviewed state mapping |
| War of 1812 | 1813–1814 | [Peter McQueen](https://www.wikidata.org/wiki/Q7175826) | no reviewed state mapping |
| War of 1812 | 1813–1814 | [Red Sticks](https://www.wikidata.org/wiki/Q672085) | no reviewed state mapping |
| War of 1812 | 1812–1814 | [Seminole](https://www.wikidata.org/wiki/Q474202) | no reviewed state mapping |
| War of 1812 | 1812–1815 | [Shawnee](https://www.wikidata.org/wiki/Q253436) | no reviewed state mapping |
| War of 1812 | 1812–1814 | [Spanish Army](https://www.wikidata.org/wiki/Q1322103) | no reviewed state mapping |
| War of 1812 | 1812–1815 | [Tecumseh's Confederacy](https://www.wikidata.org/wiki/Q717738) | no reviewed state mapping |
| War of 1812 | 1812–1815 | [The Canadas](https://www.wikidata.org/wiki/Q7721124) | no reviewed state mapping |
| War of 1812 | 1812–1814 | [United States Army](https://www.wikidata.org/wiki/Q9212) | no reviewed state mapping |
| War of 1812 | 1812–1814 | [United States Navy](https://www.wikidata.org/wiki/Q11220) | no reviewed state mapping |
| War of 1812 | 1813–1814 | [William McIntosh](https://www.wikidata.org/wiki/Q437314) | no reviewed state mapping |
| War of 1812 | 1813–1814 | [William Weatherford](https://www.wikidata.org/wiki/Q3569023) | no reviewed state mapping |
| War of Canudos | 1893–1897 | [Antônio Conselheiro](https://www.wikidata.org/wiki/Q611890) | no reviewed state mapping |
| War of Canudos | 1893–1897 | [Brazilian Army](https://www.wikidata.org/wiki/Q2292358) | no reviewed state mapping |
| War of Canudos | 1893–1897 | [Empire of Brazil](https://www.wikidata.org/wiki/Q217230) | outside state dates |
| War of Canudos | 1893–1897 | [Military Police of Brazil](https://www.wikidata.org/wiki/Q2540029) | no reviewed state mapping |
| War of Dominican Independence | 1844–1845 | [Dominican Republic](https://www.wikidata.org/wiki/Q786) | no active polygon for hb:dominican-republic |
| War of Dominican Independence | 1846–1848, 1850–1854 | [Dominican Republic](https://www.wikidata.org/wiki/Q786) | Principal Haitian invasions and Dominican resistance |
| War of Dominican Independence | 1846–1848, 1850–1854 | [Haiti](https://www.wikidata.org/wiki/Q790) | Principal Haitian invasions and Dominican resistance |
| War of the Confederation | 1836 | [Argentine Confederation](https://www.wikidata.org/wiki/Q832554) | Argentine declaration and northern campaign |
| War of the Confederation | 1836–1839 | [North Peru](https://www.wikidata.org/wiki/Q654766) | no reviewed state mapping |
| War of the Golden Stool | 1900 | [Ashanti Empire](https://www.wikidata.org/wiki/Q722071) | no reviewed state mapping |
| War of the Pacific | 1881–1884 | [Bolivia](https://www.wikidata.org/wiki/Q750) | Bolivian field army withdrew after Tacna |
| War of the Pacific | 1884 | [Peru](https://www.wikidata.org/wiki/Q419) | Treaty of Ancón |
| War of the Second Coalition | 1800–1802 | [Cisalpine Republic](https://www.wikidata.org/wiki/Q213353) | no reviewed state mapping |
| War of the Second Coalition | 1800–1802 | [First French Empire](https://www.wikidata.org/wiki/Q71084) | outside state dates |
| War of the Second Coalition | 1802 | [Grand Duchy of Tuscany](https://www.wikidata.org/wiki/Q154849) | Egyptian and continental campaigns before the Amiens settlement |
| War of the Second Coalition | 1802 | [Helvetic Republic](https://www.wikidata.org/wiki/Q206696) | Egyptian and continental campaigns before the Amiens settlement |
| War of the Second Coalition | 1800–1802 | [Holy Roman Empire](https://www.wikidata.org/wiki/Q12548) | no reviewed state mapping |
| War of the Second Coalition | 1800–1802 | [Hospitaller Malta](https://www.wikidata.org/wiki/Q3355522) | no reviewed state mapping |
| War of the Second Coalition | 1801–1802 | [Kingdom of Great Britain](https://www.wikidata.org/wiki/Q161885) | outside state dates |
| War of the Second Coalition | 1802 | [Kingdom of Naples](https://www.wikidata.org/wiki/Q173065) | Egyptian and continental campaigns before the Amiens settlement |
| War of the Second Coalition | 1802 | [Kingdom of Portugal](https://www.wikidata.org/wiki/Q45670) | Egyptian and continental campaigns before the Amiens settlement |
| War of the Second Coalition | 1800–1802 | [Kingdom of Sardinia](https://www.wikidata.org/wiki/Q2577303) | Piedmont already occupied and Sardinian government in exile |
| War of the Second Coalition | 1800–1802 | [Ligurian Republic](https://www.wikidata.org/wiki/Q659312) | no reviewed state mapping |
| War of the Second Coalition | 1802 | [Ottoman Empire](https://www.wikidata.org/wiki/Q12560) | Egyptian and continental campaigns before the Amiens settlement |
| War of the Second Coalition | 1800–1802 | [Russian Empire](https://www.wikidata.org/wiki/Q34266) | Russian withdrawal before 1800 |
| War of the Second Coalition | 1800 | [United Kingdom of Great Britain and Ireland](https://www.wikidata.org/wiki/Q174193) | outside state dates |
| War of the Second Coalition | 1800 | [United States](https://www.wikidata.org/wiki/Q30) | Separate Quasi-War |
| World War I | 1914–1918 | [Allies of the First World War](https://www.wikidata.org/wiki/Q215669) | no reviewed state mapping |
| World War I | 1914–1918 | [Central Powers](https://www.wikidata.org/wiki/Q152283) | no reviewed state mapping |
| World War I | 1914–1915 | [First Portuguese Republic](https://www.wikidata.org/wiki/Q167360) | Formal belligerency from March 1916 |
| World War I | 1914 | [Kingdom of Bulgaria](https://www.wikidata.org/wiki/Q147909) | Bulgaria joined the Serbian campaign in 1915 |
| World War I | 1914–1916 | [Kingdom of Greece](https://www.wikidata.org/wiki/Q209065) | Unified Greek government entered in June 1917 |
| World War I | 1914 | [Kingdom of Italy](https://www.wikidata.org/wiki/Q172579) | Italy entered in May 1915 |
| World War I | 1917–1918 | [Kingdom of Montenegro](https://www.wikidata.org/wiki/Q386496) | Montenegro capitulated in January 1916 |
| World War I | 1914–1915 | [Kingdom of Romania](https://www.wikidata.org/wiki/Q203493) | Romania entered in August 1916 and reentered in 1918 |
| World War I | 1914–1918 | [Republic of China](https://www.wikidata.org/wiki/Q13426199) | Chinese Labour Corps and declaration without combat forces |
| World War I | 1918 | [Russian Empire](https://www.wikidata.org/wiki/Q34266) | Imperial and provisional Russian forces before armistice |
| World War I | 1914–1918 | [Triple Entente](https://www.wikidata.org/wiki/Q177859) | no reviewed state mapping |
| World War I | 1914–1916 | [United States](https://www.wikidata.org/wiki/Q30) | US declaration in April 1917 (also Q215669 qualifier) |
| World War II | 1944–1945 | [Aaro Pajari](https://www.wikidata.org/wiki/Q3268950) | no reviewed state mapping |
| World War II | 1941 | [Abd al-Ilah](https://www.wikidata.org/wiki/Q307540) | no reviewed state mapping |
| World War II | 1939–1944 | [Albanian Kingdom](https://www.wikidata.org/wiki/Q777147) | Monarchy fell in April before world war. See Q714644 |
| World War II | 1940–1941 | [Alexandros Papagos](https://www.wikidata.org/wiki/Q312046) | no reviewed state mapping |
| World War II | 1941 | [Ali Mansur](https://www.wikidata.org/wiki/Q1470765) | no reviewed state mapping |
| World War II | 1939–1945 | [Allies of World War II](https://www.wikidata.org/wiki/Q329888) | no reviewed state mapping |
| World War II | 1944–1945 | [August Krakau](https://www.wikidata.org/wiki/Q781103) | no reviewed state mapping |
| World War II | 1941 | [Australian Army](https://www.wikidata.org/wiki/Q781360) | no reviewed state mapping |
| World War II | 1939–1945 | [Axis Powers](https://www.wikidata.org/wiki/Q43056) | no reviewed state mapping |
| World War II | 1939–1944 | [Balli Kombëtar](https://www.wikidata.org/wiki/Q689339) | no reviewed state mapping |
| World War II | 1939 | [Belgium](https://www.wikidata.org/wiki/Q31) | Invasion and Belgian forces in exile |
| World War II | 1941–1944 | [Chetniks](https://www.wikidata.org/wiki/Q872672) | no reviewed state mapping |
| World War II | 1939–1945 | [Commonwealth of the Philippines](https://www.wikidata.org/wiki/Q146328) | no reviewed state mapping |
| World War II | 1939 | [Czechoslovak government-in-exile](https://www.wikidata.org/wiki/Q430161) | Czechoslovak government established in exile |
| World War II | 1941 | [Dmitry Timofeyevich Kozlov](https://www.wikidata.org/wiki/Q2468198) | no reviewed state mapping |
| World War II | 1941 | [Edward Quinan](https://www.wikidata.org/wiki/Q1942498) | no reviewed state mapping |
| World War II | 1939–1945 | [Egypt](https://www.wikidata.org/wiki/Q79) | Egypt was a theatre and declared war only nominally in 1945 |
| World War II | 1939–1941 | [Estado Novo](https://www.wikidata.org/wiki/Q2394474) | Brazilian anti-submarine operations after entry |
| World War II | 1939, 1942–1945 | [Ethiopian Empire](https://www.wikidata.org/wiki/Q207521) | East African campaign against Italy |
| World War II | 1944–1945 | [Fascist Italy](https://www.wikidata.org/wiki/Q48742118) | outside state dates |
| World War II | 1941–1945 | [Francoist Spain](https://www.wikidata.org/wiki/Q13474305) | no reviewed state mapping |
| World War II | 1941 | [Gholamali Bayandor](https://www.wikidata.org/wiki/Q373344) | no reviewed state mapping |
| World War II | 1941 | [Hellenic Armed Forces](https://www.wikidata.org/wiki/Q828422) | no reviewed state mapping |
| World War II | 1944–1945 | [Hjalmar Siilasvuo](https://www.wikidata.org/wiki/Q442464) | no reviewed state mapping |
| World War II | 1939–1945 | [Independent State of Croatia](https://www.wikidata.org/wiki/Q153128) | no reviewed state mapping |
| World War II | 1939–1944 | [Kingdom of Albania in personal union with Italy](https://www.wikidata.org/wiki/Q1448131) | no reviewed state mapping |
| World War II | 1939–1940 | [Kingdom of Bulgaria](https://www.wikidata.org/wiki/Q147909) | Bulgarian occupation forces and subsequent fighting against Germany |
| World War II | 1939 | [Kingdom of Greece](https://www.wikidata.org/wiki/Q209065) | Italian invasion of Greece |
| World War II | 1939–1940 | [Kingdom of Hungary](https://www.wikidata.org/wiki/Q171150) | Hungary invaded Yugoslavia in April 1941 |
| World War II | 1939 | [Kingdom of Italy](https://www.wikidata.org/wiki/Q172579) | Italy entered in June 1940 and switched sides in 1943 |
| World War II | 1939–1940 | [Kingdom of Romania](https://www.wikidata.org/wiki/Q203493) | Romanian participation in Barbarossa and later switch of sides |
| World War II | 1939–1940 | [Kingdom of Yugoslavia](https://www.wikidata.org/wiki/Q191077) | Axis invasion and fighting by Yugoslav forces |
| World War II | 1939–1944 | [Legality Movement](https://www.wikidata.org/wiki/Q822509) | no reviewed state mapping |
| World War II | 1944–1945 | [Lothar Rendulic](https://www.wikidata.org/wiki/Q57585) | no reviewed state mapping |
| World War II | 1939–1943 | [Luxembourg](https://www.wikidata.org/wiki/Q32) | Luxembourg Battery in Brigade Piron |
| World War II | 1939–1941 | [Mexico](https://www.wikidata.org/wiki/Q96) | Mexican coastal defence from 1942 and Pacific combat in 1945 |
| World War II | 1941 | [Mohammad Ali Foroughi](https://www.wikidata.org/wiki/Q181451) | no reviewed state mapping |
| World War II | 1939–1944 | [National Liberation Movement](https://www.wikidata.org/wiki/Q3299868) | no reviewed state mapping |
| World War II | 1945 | [Nazi Germany](https://www.wikidata.org/wiki/Q7318) | no active polygon for gw:255 |
| World War II | 1939 | [Netherlands](https://www.wikidata.org/wiki/Q55) | German invasion of Netherlands |
| World War II | 1939 | [Norway](https://www.wikidata.org/wiki/Q20) | Invasion and Norwegian forces in exile |
| World War II | 1941–1945 | [People's Liberation Movement of Yugoslavia](https://www.wikidata.org/wiki/Q1565371) | no reviewed state mapping |
| World War II | 1941 | [Reza Shah](https://www.wikidata.org/wiki/Q182921) | no reviewed state mapping |
| World War II | 1944–1945 | [Ruben Lagus](https://www.wikidata.org/wiki/Q2575479) | no reviewed state mapping |
| World War II | 1940–1941 | [Sebastiano Visconti Prasca](https://www.wikidata.org/wiki/Q2338364) | no reviewed state mapping |
| World War II | 1941 | [Sergey Trofimenko](https://www.wikidata.org/wiki/Q4463900) | no reviewed state mapping |
| World War II | 1944 | [Slovak National Council](https://www.wikidata.org/wiki/Q394078) | no reviewed state mapping |
| World War II | 1939–1945 | [Slovak Republic](https://www.wikidata.org/wiki/Q154401) | no reviewed state mapping |
| World War II | 1941–1945 | [Spanish Republican government in exile](https://www.wikidata.org/wiki/Q3235719) | no reviewed state mapping |
| World War II | 1939–1945 | [Taiwan](https://www.wikidata.org/wiki/Q865) | no reviewed state mapping |
| World War II | 1940–1941 | [Ugo Cavallero](https://www.wikidata.org/wiki/Q472089) | no reviewed state mapping |
| World War II | 1939–1940 | [United States](https://www.wikidata.org/wiki/Q30) | Pearl Harbor and December declarations |
| World War II | 1941–1944 | [Wehrmacht](https://www.wikidata.org/wiki/Q128781) | no reviewed state mapping |
| World War II | 1940–1941 | [Wilhelm List](https://www.wikidata.org/wiki/Q57198) | no reviewed state mapping |
| World War II | 1941 | [William Slim, 1st Viscount Slim](https://www.wikidata.org/wiki/Q335033) | no reviewed state mapping |
| World War II | 1941–1945 | [Yugoslav Army in the Homeland](https://www.wikidata.org/wiki/Q216598) | no reviewed state mapping |
| World War II | 1941–1945 | [Yugoslav Partisans](https://www.wikidata.org/wiki/Q155198) | no reviewed state mapping |
| Zaian War | 1914–1921 | [Zayanes](https://www.wikidata.org/wiki/Q3574946) | no reviewed state mapping |

### Unchanged UCDP drops

- 1947 GW 751 · UCDP 11884 Hyderabad: CPI (no active border)
- 1948 GW 751 · UCDP 11884 Hyderabad: CPI (no active border)
- 1948 GW 751 · UCDP 226 Hyderabad – India (no active border)
- 1949 GW 713 · UCDP 232 China – Taiwan (no active border)
- 1975 GW 817 · UCDP 293 South Vietnam – North Vietnam (no active border)
- 1983 GW 55 · UCDP 350 Grenada – United States (no active border)
- 1991 GW 371 · UCDP 388 Azerbaijan: Artsakh (Nagorno-Karabakh) (no active border)
- 1991 GW 373 · UCDP 388 Azerbaijan: Artsakh (Nagorno-Karabakh) (no active border)
- 1991 GW 372 · UCDP 380 Georgia: National Guard and Mkhedrioni (no active border)
- 2011 GW 626 · UCDP 314 Uganda: ADF (no active border)
- 2011 GW 626 · UCDP 309 Sudan: JEM (no active border)
- 2011 GW 626 · UCDP 11345 South Sudan: SSDM/A (no active border)
