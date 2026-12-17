# Data sources

Every dataset the app uses, or is planned to use. Add a row in the same change that adds a dataset.

| Dataset | Used for | URL | License | Status |
|---|---|---|---|---|
| OpenFreeMap / OpenMapTiles | Basemap tiles, place labels, fonts | https://openfreemap.org | Data © OpenStreetMap contributors (ODbL); attribution required | M1 |
| Natural Earth admin 0 (1:50m) | Modern borders, crosswalk base | https://www.naturalearthdata.com | Public domain | M1 |
| Our World in Data: life expectancy | Metric | https://ourworldindata.org/grapher/life-expectancy | CC BY 4.0 (cite underlying: Riley 2005; Zijdeman et al. 2015; HMD; UN WPP 2024) | M1 |
| CShapes 2.0 | July 1 borders for 1900–2019, simplified from the 1886–2019 series | https://icr.ethz.ch/data/cshapes/ | CC BY-NC-SA 4.0 (non-commercial). Cite Schvitz et al. (2022), "Mapping the International System, 1886-2019: The CShapes 2.0 Dataset", Journal of Conflict Resolution | M2 (in use) |
| Gleditsch–Ward independent states and microstates (through 2017) | Classify each CShapes version by GW code and July 1 independence dates. Intervals ending December 31, 2017 extend through 2019. | [States](http://ksgleditsch.com/data/iisystem.dat) and [microstates](http://ksgleditsch.com/data/microstatessystem.dat) | Free with citation, no explicit license. Gleditsch & Ward (1999), "[A Revised List of Independent States since the Congress of Vienna](https://doi.org/10.1080/03050629908434958)", International Interactions 25(4), 393–413 | M2 (in use) |
| Our World in Data: population | Weight modern countries in historical polygons using population nearest the midpoint of each border version | https://ourworldindata.org/grapher/population | CC BY 4.0 for OWID processing, original provider terms apply. HYDE (2023), Gapminder (2022), UN WPP (2024), processed by Our World in Data | M2 (in use) |
| Our World in Data: share in extreme poverty ($3/day, 2021 PPP) | Metric `extreme-poverty-3`, 1963+ | https://ourworldindata.org/grapher/share-of-population-in-extreme-poverty | CC BY 4.0; original source terms apply. World Bank Poverty and Inequality Platform (2026) | M3 (in use) |
| aourednik/historical-basemaps | Borders before 1886 | https://github.com/aourednik/historical-basemaps | GPL-3.0 | M4 |
| UCDP/PRIO Armed Conflict, UCDP GED | War / conflict | https://ucdp.uu.se/downloads/ | CC BY 4.0 (verify) | M3 |
| Correlates of War | Wars before 1946 | https://correlatesofwar.org | Free with citation (verify) | M3 |
| Gapminder (2015) and UN IGME (2025) | Child mortality, deaths before age five per 100 live births | https://ourworldindata.org/grapher/child-mortality | CC BY 4.0 for OWID processing, original source terms apply | M3 (in use) |
| Michalis Moatsos (2021) | Extreme poverty, share unable to afford basic needs. Country estimates cover 25 countries at decade intervals through 2010 and again in 2018. | https://ourworldindata.org/grapher/share-of-population-living-in-extreme-poverty-lines-cbn | CC BY 4.0 for OWID processing, original source terms apply | M3 (in use) |
| Food and Agriculture Organization of the United Nations (2026) | Undernourishment, share of population. OWID records estimates below 2.5% as 2.5%. | https://ourworldindata.org/grapher/prevalence-of-undernourishment | CC BY 4.0 for OWID processing, original source terms apply | M3 (in use) |
| Bolt and van Zanden, Maddison Project Database 2023 | GDP per capita in 2011 international dollars | https://ourworldindata.org/grapher/gdp-per-capita-maddison-project-database | CC BY 4.0 for OWID processing, original source terms apply | M3 (in use) |
| UNESCO (1953, 1957), Buringh and van Zanden (2009), van Zanden et al. and UNESCO Institute for Statistics (2026) | Long-run adult literacy rate. Historical definitions and age thresholds vary. | https://ourworldindata.org/grapher/cross-country-literacy-rates | CC BY 4.0 for OWID processing, original source terms apply | M3 (in use) |
| V-Dem (2026) | Electoral democracy index, central estimate on a 0–1 scale | https://ourworldindata.org/grapher/electoral-democracy-index | CC BY 4.0 for OWID processing, original source terms apply | M3 (in use) |
| Wellbeing Research Centre (2026), World Happiness Report, Gallup World Poll | Life satisfaction on the 0–10 Cantril ladder, three-year survey averages by final year from 2011 | https://ourworldindata.org/grapher/happiness-cantril-ladder | CC BY 4.0 for OWID processing, original source terms apply | M3 (in use) |
