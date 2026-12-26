"""Soline's listings, one entry each. build_listings.py renders from this file:

  - each regional listing's page: solinesellsswfl.com/<slug> (swfl/listing-<slug>.html) and its French twin,
    swflimmobilier.com/<slug> (fr/listing-<slug>.html)
  - the listing cards on all three home pages: "Homes I'm representing" (swfl/home.html), "Les biens que je
    représente" (fr/home.src.html and fr/home.html), and on southcapeflorida.com (site/home.html) a card for each
    listing outside Cape Coral

Cape Coral listings keep their own hand-built pages on southcapeflorida.com (site/listing-*.html); here they carry only
what their cards show. Cards follow the order below. A listing goes on the sites only once it is in the MLS (Clear
Cooperation). Change a price or a status here, run build_listings.py, then paste the pages it lists into GHL.

Facts come from the MLS (areas and lot from the Property Appraiser's Office, as the MLS states). Never put the MLS's
confidential remarks, the owner or the listing dates here: this repo is public.
"""

ASSETS = "https://ejellerson.github.io/southcapefl-canal-tool/"

LISTINGS = [
    {
        "key": "willet464",
        "slug": "464-willet-ave",
        "home": "swfl",
        "address": "464 Willet Ave",
        "city": "Naples",
        "zip": "34108",
        "price": 3800000,
        "mls": "2026052124",
        "status": {"en": "New listing", "fr": "Nouvelle annonce"},
        "route": "willet464",                       # listings/routes/willet464.json, from route_map.py
        "card": {
            "img": "swfl/assets/listings/willet464-card.webp", "w": 800, "h": 533,
            "en": {"title": "A southern-exposure estate at Vanderbilt Beach",
                   "line": "4 en-suite bedrooms, 4,900 sq ft, Gulf access, dock and lift.",
                   "alt": "Front of 464 Willet Ave, a three-level home behind palms and a circular drive"},
            "fr": {"title": "Une villa plein sud à Vanderbilt Beach",
                   "line": "4 suites, 455&nbsp;m², accès au golfe, ponton et élévateur.",
                   "alt": "La façade du 464 Willet Ave, une villa de trois niveaux derrière ses palmiers et son allée circulaire"},
            # southcapeflorida.com's card (its own design: a short line and chips under the price)
            "cape": {"line": "4 en-suite bedrooms, 5.5 baths, 4,900 sq ft",
                     "chips": [("clock", "{minutes} min to the Gulf"), ("anchor", "Dock and boat lift")]},
        },
        # The photographer's set, 84 photos in walk-through order: these are the ones on the page,
        # by their number in that set. Source files stay off this repo; photos.py makes the web copies.
        "photos": [
            (1, "Front of 464 Willet Ave: a three-level home behind palms and a circular paver drive",
                "La façade du 464 Willet Ave : une villa de trois niveaux derrière ses palmiers et son allée circulaire pavée"),
            (2, "The circular paver drive up to the front steps",
                "L’allée circulaire pavée qui mène à l’escalier d’entrée"),
            (4, "Foyer with the sweeping staircase and the arched wood-and-iron entry doors",
                "L’entrée, son grand escalier et ses portes cintrées en bois et fer forgé"),
            (5, "The two-story great room seen from the foyer",
                "Le grand séjour sur deux niveaux, vu depuis l’entrée"),
            (7, "Great room with the fireplace and sliding doors to the water",
                "Le séjour, sa cheminée et ses baies coulissantes ouvertes sur l’eau"),
            (9, "Dining area open to the kitchen",
                "Le coin repas, ouvert sur la cuisine"),
            (10, "Dining area with the curved picture window",
                "Le coin repas et sa grande fenêtre arrondie"),
            (11, "Kitchen with quartz counters, an oversized island and a wine fridge",
                "La cuisine : plans en quartz, grand îlot et cave à vin"),
            (14, "Kitchen with the gas cooktop and double wall ovens",
                "La cuisine, sa plaque au gaz et ses doubles fours encastrés"),
            (17, "Family room off the kitchen",
                "Le salon familial, à côté de la cuisine"),
            (21, "Office with built-in library shelving and a rolling ladder",
                "Le bureau, sa bibliothèque intégrée et son échelle sur rail"),
            (23, "Primary bedroom",
                "La chambre parentale"),
            (25, "Sitting area in the primary suite",
                "Le coin salon de la suite parentale"),
            (27, "Primary bath with a freestanding tub, a frameless glass shower and a makeup station",
                "La salle de bains parentale : baignoire îlot, douche vitrée et coiffeuse"),
            (31, "Covered porch looking over the pool to the canal",
                "Le porche couvert, avec vue sur la piscine et le canal"),
            (33, "Covered patio with the full outdoor kitchen",
                "Le patio couvert et sa cuisine d’été complète"),
            (37, "Billiard lounge with a wet bar, overlooking the great room",
                "Le salon billard et son bar, ouvert sur le séjour"),
            (40, "Guest suite opening to a balcony",
                "Une suite d’amis ouverte sur un balcon"),
            (43, "Second guest suite",
                "La deuxième suite d’amis"),
            (48, "Third guest suite, with two beds",
                "La troisième suite d’amis, avec deux lits"),
            (42, "One of the guest suites’ baths",
                "L’une des salles de bains des suites d’amis"),
            (59, "Second laundry room, upstairs",
                "La seconde buanderie, à l’étage"),
            (57, "The expansive covered balcony over the canal",
                "Le grand balcon couvert au-dessus du canal"),
            (55, "Seating on a covered balcony with a view of the canal",
                "Un coin salon sur un balcon couvert, face au canal"),
            (62, "Ground-level foyer with the private elevator",
                "L’entrée du rez-de-chaussée et l’ascenseur privé"),
            (65, "The oversized four-car garage",
                "Le garage surdimensionné pour quatre voitures"),
            (69, "Covered porch beside the pool",
                "Le porche couvert au bord de la piscine"),
            (73, "Heated pool and spa",
                "La piscine et le spa chauffés"),
            (75, "The spa",
                "Le spa"),
            (79, "Pool deck leading to the dock",
                "La plage de la piscine, vers le ponton"),
            (83, "The composite dock behind the home",
                "Le ponton en composite, derrière la maison"),
            (80, "Dock on the canal",
                "Le ponton sur le canal"),
            (84, "Boat lift at the dock",
                "L’élévateur à bateau du ponton"),
            (81, "The canal seen from the dock",
                "Le canal, vu depuis le ponton"),
        ],
        "floorplan": True,                          # the photographer's floor plan of all three levels, with dimensions
        "en": {
            "h1": "Southern-exposure waterfront estate in Conners at Vanderbilt Beach",
            "seo_title": "464 Willet Ave, Naples | Gulf-Access Estate | Soline Jellerson",
            "seo_desc": ("Southern-exposure Gulf-access estate in Conners at Vanderbilt Beach: 4 en-suite bedrooms, "
                         "elevator, heated pool and spa, dock and lift. $3,800,000."),
            "chips": [("clock", "{minutes} min to the Gulf"), ("sun", "Southern exposure"),
                      ("anchor", "Dock and boat lift"), ("pool", "Heated pool and spa")],
            "intro": ("Southern exposure, Gulf access and fully furnished: this grand three-level estate offers 4,900 sq ft "
                      "under air, four en-suite bedrooms, an office and 5.5 baths in the prestigious Conners at Vanderbilt "
                      "Beach community, just a short walk or bike ride to the beach. A sweeping double staircase, arched "
                      "wood-and-iron entry doors and a circular paver drive make a striking first impression, and a private "
                      "elevator serves all three levels."),
            "sections": [
                ("The main level",
                 "The main level keeps daily life on one floor: the primary suite, kitchen, living areas, office and "
                 "laundry, with tile flooring throughout. A dramatic two-story great room with a fireplace sets the tone. "
                 "The kitchen features quartz countertops, an oversized island, a gas cooktop, double wall ovens, a "
                 "built-in refrigerator and a wine fridge, and flows into the family room and a dining area with a curved "
                 "picture window. The former formal dining room is now an elegant office with built-in library shelving "
                 "and a rolling ladder. A half bath and a covered patio with a full outdoor kitchen and its own full bath "
                 "complete the floor."),
                ("The primary suite",
                 "Water views from its private sitting area, two walk-in closets and a spa-like bath with a freestanding "
                 "tub, a frameless glass shower, dual vanities and a makeup station."),
                ("Upstairs",
                 "A hardwood billiard lounge with a wet bar overlooks the great room and opens to an expansive covered "
                 "balcony, alongside three en-suite guest bedrooms and a second laundry room."),
                ("The ground level and the water",
                 "An elevator foyer, an oversized four-car garage with a storage room, and French doors opening to the "
                 "covered porch and the heated pool with spa. Steps away, the expansive composite dock has a boat lift, "
                 "with the Gulf about {minutes} minutes by boat."),
                ("Systems and updates",
                 "Storm-protective windows, A/C (2021 and 2026), water heater (2021), pool pump and gas heater (2022), an "
                 "underground gas tank, exterior paint (2020), interior paint (2021), and a garage with concrete walls and "
                 "fiberglass doors."),
                ("Offered furnished",
                 "Offered fully furnished per inventory, moments from the Ritz-Carlton, LaPlaya, Delnor-Wiggins Pass State "
                 "Park and Mercato."),
            ],
            "facts": [
                ("Price", "{price}"), ("Bedrooms", "4, all en suite"), ("Bathrooms", "5 full, 1 half"),
                ("Office", "Yes"), ("Living area", "4,900 sq ft"), ("Total area", "8,800 sq ft"),
                ("Lot", "0.21 acre, 75 × 120 ft"), ("Year built", "2009"), ("Levels", "3, private elevator"),
                ("Garage", "4 cars, storage room"), ("Pool and spa", "Heated, gas"),
                ("Water access", "Gulf, through {pass}"), ("Canal width", "81 to 120 ft"),
                ("Dock", "Composite, lift, water and power"), ("Exposure", "South, on the water"),
                ("Furnished", "Yes, per inventory"), ("Construction", "Concrete block, tile roof"),
                ("Windows", "Impact-resistant"), ("HOA", "None"), ("Taxes (2025)", "$30,645"), ("MLS#", "{mls}"),
            ],
            "fine": ("Listed by Soline Jellerson, REALTOR®, Premiere Plus Realty Co. Living area, total area and lot size "
                     "from the Property Appraiser’s Office. Information deemed reliable but not guaranteed."),
        },
        "fr": {
            "h1": "Une propriété plein sud au bord de l’eau à Conners, Vanderbilt Beach",
            "seo_title": "464 Willet Ave, Naples : villa avec accès au golfe | Soline Jellerson",
            "seo_desc": ("Villa plein sud avec accès au golfe à Conners, Vanderbilt Beach : 4 suites, ascenseur, piscine "
                         "et spa chauffés, ponton et élévateur. 3 800 000 $."),
            "chips": [("clock", "{minutes} min jusqu’au golfe"), ("sun", "Exposition plein sud"),
                      ("anchor", "Ponton et élévateur à bateau"), ("pool", "Piscine et spa chauffés")],
            "intro": ("Exposition plein sud, accès au golfe du Mexique et vendue meublée&nbsp;: cette grande villa de trois "
                      "niveaux offre 455&nbsp;m² habitables (4&nbsp;900&nbsp;pi²), quatre chambres avec chacune sa salle de "
                      "bains, un bureau, cinq salles de bains et un WC invités, dans le quartier prisé de Conners, à "
                      "Vanderbilt Beach, à quelques minutes de la plage à pied ou à vélo. Un double escalier majestueux, des "
                      "portes d’entrée cintrées en bois et fer forgé et une allée circulaire pavée font forte impression dès "
                      "l’arrivée, et un ascenseur privé dessert les trois niveaux."),
            "sections": [
                ("Le niveau principal",
                 "Le quotidien tient sur un seul niveau&nbsp;: la suite parentale, la cuisine, les "
                 "pièces de vie, le bureau et la buanderie, avec du carrelage partout. Un spectaculaire séjour cathédrale, "
                 "avec cheminée, donne le ton. La cuisine, avec ses plans en quartz, son grand îlot, sa plaque de cuisson "
                 "au gaz, ses doubles fours encastrés, son réfrigérateur intégré et sa cave à vin, s’ouvre sur le salon "
                 "familial et sur un coin repas éclairé par une grande fenêtre arrondie. L’ancienne salle à manger est "
                 "devenue un élégant bureau, avec bibliothèque intégrée et échelle sur rail. Un WC invités et un patio "
                 "couvert avec cuisine d’été complète et sa propre salle de bains complètent ce niveau."),
                ("La suite parentale",
                 "Vue sur l’eau depuis son coin salon privé, deux dressings et une salle de bains digne d’un spa&nbsp;: "
                 "baignoire îlot, douche vitrée sans cadre, double vasque et coiffeuse."),
                ("À l’étage",
                 "Un salon billard parqueté, avec bar, domine le séjour et s’ouvre sur un vaste balcon couvert. Trois "
                 "suites d’amis, chacune avec sa salle de bains, et une seconde buanderie complètent l’étage."),
                ("Le rez-de-chaussée et l’eau",
                 "Une entrée avec ascenseur, un garage surdimensionné pour quatre voitures avec cellier, et des "
                 "portes-fenêtres qui ouvrent sur le porche couvert, la piscine chauffée et son spa. À quelques pas, le "
                 "grand ponton en composite et son élévateur à bateau&nbsp;; le golfe est à environ "
                 "{minutes}&nbsp;minutes en bateau."),
                ("Équipements et travaux",
                 "Fenêtres anti-ouragan, climatisation (2021 et 2026), chauffe-eau (2021), pompe et chauffage au gaz de "
                 "la piscine (2022), citerne de gaz enterrée, peinture extérieure (2020) et intérieure (2021), et un "
                 "garage aux murs en béton avec portes en fibre de verre."),
                ("Vendue meublée",
                 "Vendue entièrement meublée, selon inventaire, à deux pas du Ritz-Carlton, du LaPlaya, du parc d’État "
                 "Delnor-Wiggins Pass et du Mercato."),
            ],
            "facts": [
                ("Prix", "{price}"), ("Chambres", "4, chacune avec salle de bains"),
                ("Salles de bains", "5, plus un WC invités"), ("Bureau", "Oui"),
                ("Surface habitable", "455&nbsp;m² (4&nbsp;900&nbsp;pi²)"), ("Surface totale", "818&nbsp;m² (8&nbsp;800&nbsp;pi²)"),
                ("Terrain", "850&nbsp;m², 23&nbsp;×&nbsp;37&nbsp;m"), ("Année de construction", "2009"),
                ("Niveaux", "3, ascenseur privé"), ("Garage", "4 voitures, cellier"), ("Piscine et spa", "Chauffés au gaz"),
                ("Accès à l’eau", "Golfe, par {pass}"), ("Largeur du canal", "25 à 37&nbsp;m"),
                ("Ponton", "Composite, élévateur, eau et électricité"), ("Exposition", "Sud, côté eau"),
                ("Meublée", "Oui, selon inventaire"), ("Construction", "Blocs de béton, toit en tuiles"),
                ("Fenêtres", "Anti-ouragan"), ("Copropriété (HOA)", "Aucune"),
                ("Taxe foncière (2025)", "30&nbsp;645&nbsp;$"), ("MLS n°", "{mls}"),
            ],
            "fine": ("Bien présenté par Soline Jellerson, REALTOR®, Premiere Plus Realty Co. Surfaces et terrain selon le "
                     "bureau de l’évaluateur foncier du comté (Property Appraiser). Informations jugées fiables, mais non "
                     "garanties."),
        },
    },
    # Cape Coral listings: their English pages are hand-built on southcapeflorida.com (site/listing-<slug>.html).
    # Their French pages on swflimmobilier.com are made from those pages by build_listings.py: "fr_page" holds the
    # French SEO settings and "tr", the French of each English string on the page that the shared table (CAPE_FR in
    # build_listings.py) doesn't cover. The build stops on any English string it can't put into French.
    {
        "key": "nw14",
        "slug": "3303-nw-14th-st",
        "home": "cape",
        "address": "3303 NW 14th St",
        "city": "Cape Coral",
        "zip": "33993",
        "price": 1199000,
        "mls": "2026053137",
        "status": {"en": "Active", "fr": "En vente"},
        "card": {
            "img": "site/assets/listings/nw14-30.webp", "w": 1182, "h": 665,
            "en": {"title": "Modern living on a wide Gulf-access canal", "line": "3 bed + den, 3 bath, 2,439 sq ft, Gulf access, pool.",
                   "alt": "Aerial view of 3303 NW 14th St, its pool, dock and covered lift on a wide canal"},
            "fr": {"title": "Une maison contemporaine sur un large canal avec accès au golfe",
                   "line": "3 chambres + bureau, 3 salles de bains, 227&nbsp;m², accès au golfe, piscine.",
                   "alt": "Vue aérienne du 3303 NW 14th St, avec sa piscine, son ponton et son élévateur couvert sur un large canal"},
        },
        "fr_page": {
            "seo_title": "3303 NW 14th St, Cape Coral : maison avec piscine, accès au golfe | Soline Jellerson",
            "seo_desc": ("Maison contemporaine de 2020 avec piscine chauffée, sur un large canal avec accès au golfe au "
                         "nord-ouest de Cape Coral : ponton, tiki, élévateur couvert. 1 199 000 $."),
            "tr": {
                "Modern living on a wide Gulf-access canal":
                    "Une maison contemporaine sur un large canal avec accès au golfe",
                "A contemporary 3-bedroom, 3-bath pool home with a den, built in 2020 on a wide Gulf-access canal in NW Cape Coral. Cornerless sliders, with no post at the corner, open the great room and its 14-foot coffered ceilings to a screened lanai with an outdoor kitchen and a heated pool with built-in bar seating. Out back are a composite dock, a tiki hut and a covered 10,000 lb boat lift. The roof dates from 2023, the windows and doors are impact-rated, the exterior was repainted in 2024, and the 3-car garage has an EV charger. No HOA.":
                    ("Une maison contemporaine de 3 chambres et 3 salles de bains, avec un bureau et une "
                     "piscine, construite en 2020 au bord d’un large canal avec accès au golfe, au nord-ouest "
                     "de Cape Coral. Des baies coulissantes d’angle, sans montant, ouvrent le séjour et ses "
                     "plafonds à caissons de 4,3&nbsp;m sur un lanai moustiquaire avec cuisine d’été et "
                     "piscine chauffée, bordée de sièges de bar intégrés. Côté canal&nbsp;: un ponton "
                     "composite, un tiki (paillote) et un élévateur à bateau couvert de 4,5&nbsp;tonnes "
                     "(10&nbsp;000&nbsp;lb). La toiture date de 2023, les portes et fenêtres sont "
                     "anti-ouragan, la façade a été repeinte en 2024 et le garage trois voitures dispose d’une "
                     "borne de recharge. Pas d’association de propriétaires (HOA)."),
                "32 min to Matlacha Pass": "32&nbsp;min jusqu’à Matlacha Pass",
                "1 bridge, 8′9″": "1 pont, 2,67&nbsp;m",
                "Dock and covered lift": "Ponton et élévateur couvert",
                "3, plus a den": "3, plus un bureau",
                "2,439 sq ft": "227&nbsp;m² (2&nbsp;439&nbsp;pi²)",
                "3,113 sq ft": "289&nbsp;m² (3&nbsp;113&nbsp;pi²)",
                "10,802 sq ft": "1&nbsp;004&nbsp;m² (10&nbsp;802&nbsp;pi²)",
                "Gulf, 1 bridge": "Golfe, 1 pont",
                "Composite, with a tiki hut": "Composite, avec un tiki (paillote)",
                "Boat lift": "Élévateur à bateau",
                "Covered, 10,000 lb": "Couvert, 4,5&nbsp;tonnes (10&nbsp;000&nbsp;lb)",
                "Pool": "Piscine",
                "Heated, screened": "Chauffée, sous moustiquaire",
                "Garage": "Garage",
                "3 cars, EV charger": "3 voitures, borne de recharge",
                "Windows and doors": "Portes et fenêtres",
                "Impact": "Anti-ouragan",
                "2 systems": "2 systèmes",
                "AE": "À haut risque (AE)",
                "Sewer": "Assainissement",
                "Septic": "Fosse septique",
                "HOA": "Association de propriétaires (HOA)",
                "None": "Aucune",
                "Boat route from 3303 NW 14th St under one bridge to Matlacha Pass":
                    "L’itinéraire en bateau du 3303 NW 14th St jusqu’à Matlacha Pass, sous un pont",
                "Bridge 8′9″": "Pont 2,67&nbsp;m",
                "About 32 minutes from this dock to Matlacha Pass, under one bridge.":
                    "Environ 32&nbsp;minutes de ce ponton jusqu’à Matlacha Pass, en passant sous un pont.",
                "32 min": "32&nbsp;min",
                "4.2 miles": "6,8&nbsp;km (4,2&nbsp;milles)",
                "Old Burnt Store Rd N over Horseshoe Canal, 8′9″":
                    "Old Burnt Store Rd N, sur le canal Horseshoe, 2,67&nbsp;m (8′9″)",
                "8′9″": "2,67&nbsp;m (8′9″)",
                "Front of 3303 NW 14th St, a modern white home":
                    "La façade du 3303 NW 14th St, une maison blanche contemporaine",
                "Aerial view of the front, with the paver drive and palms":
                    "Vue aérienne de la façade, avec l’allée pavée et les palmiers",
                "Double entry doors under a flat canopy": "La double porte d’entrée, sous un auvent plat",
                "Great room under 14-foot coffered ceilings": "Le séjour, sous ses plafonds à caissons de 4,3 m",
                "Kitchen island and great room, with sliders to the lanai":
                    "L’îlot de la cuisine et le séjour, avec les baies coulissantes vers le lanai",
                "Kitchen with a waterfall quartz island and bar stools":
                    "La cuisine, son îlot en quartz à retombées et ses tabourets de bar",
                "Kitchen with two-tone cabinets and a view to the water":
                    "La cuisine aux façades bicolores, avec vue sur l’eau",
                "Dining area by the sliders to the lanai": "Le coin repas, près des baies coulissantes du lanai",
                "Great room with sliders to the lanai and pool":
                    "Le séjour, avec ses baies coulissantes vers le lanai et la piscine",
                "Great room, looking toward the kitchen": "Le séjour, côté cuisine",
                "Den with double doors, set up as an office": "Le bureau, fermé par une double porte",
                "Primary bedroom with doors to the lanai": "La chambre principale, avec ses portes sur le lanai",
                "Primary bath with a freestanding soaking tub": "La salle de bains principale et sa baignoire îlot",
                "Primary bath with dual vanities": "La salle de bains principale et sa double vasque",
                "Guest bedroom": "Une chambre d’amis",
                "Guest bath with a walk-in shower": "Une salle de bains d’amis, avec douche à l’italienne",
                "Second guest bedroom": "La deuxième chambre d’amis",
                "Bath that also serves the pool": "La salle de bains qui sert aussi à la piscine",
                "Screened lanai with seating, facing the canal": "Le lanai moustiquaire et son salon, face au canal",
                "Lanai with the sliders open to the great room": "Le lanai, baies grandes ouvertes sur le séjour",
                "Outdoor kitchen on the lanai": "La cuisine d’été du lanai",
                "Covered lanai with lounge seating by the pool":
                    "Le lanai couvert et son salon, au bord de la piscine",
                "Heated pool off the covered lanai": "La piscine chauffée, au pied du lanai couvert",
                "Pool cage looking out to the canal and the boat lift":
                    "La piscine sous moustiquaire, face au canal et à l’élévateur à bateau",
                "Heated lap pool along the canal": "La piscine chauffée tout en longueur, le long du canal",
                "Tiki hut with a bar table on the dock": "Le tiki et sa table haute, sur le ponton",
                "Covered 10,000 lb boat lift at the composite dock":
                    "L’élévateur à bateau couvert de 4,5 tonnes, au ponton composite",
                "Composite dock, tiki hut and covered lift on the canal":
                    "Le ponton composite, le tiki et l’élévateur couvert, sur le canal",
                "Paver walk along the seawall": "L’allée pavée le long du mur de quai",
                "Aerial view of the back: pool, dock, tiki hut and covered lift on a wide canal":
                    ("Vue aérienne de l’arrière : la piscine, le ponton, le tiki et l’élévateur couvert, sur "
                     "un large canal"),
                "Aerial view of the home on its canal": "Vue aérienne de la maison sur son canal",
                "Three-car garage with custom storage and an epoxy floor":
                    "Le garage trois voitures, avec rangements sur mesure et sol en époxy",
                "Aerial view of the canal and the neighborhood": "Vue aérienne du canal et du quartier",
                "Pool lit at sunset": "La piscine illuminée au coucher du soleil",
            },
        },
    },
    {
        "key": "se36",
        "slug": "1150-se-36th-st",
        "home": "cape",
        "address": "1150 SE 36th St",
        "city": "Cape Coral",
        "zip": "33904",
        "price": 429000,
        "mls": "2026049727",
        "status": {"en": "Active", "fr": "En vente"},
        "card": {
            "img": "site/assets/listings/se36-16.webp", "w": 1024, "h": 682,
            "en": {"title": "A slice of paradise", "line": "3 bed, 2 bath, 1,498 sq ft, Gulf access.",
                   "alt": "Dock and boat lift on the canal behind 1150 SE 36th St"},
            "fr": {"title": "Un coin de paradis", "line": "3 chambres, 2 salles de bains, 139&nbsp;m², accès au golfe.",
                   "alt": "Le ponton et l’élévateur à bateau sur le canal, derrière le 1150 SE 36th St"},
        },
        "fr_page": {
            "seo_title": "1150 SE 36th St, Cape Coral : accès au golfe | Soline Jellerson",
            "seo_desc": ("Maison de 3 chambres sur un canal avec accès au golfe, dans le sud-est de Cape Coral : ponton, "
                         "élévateur, toit 2022, climatisation 2024. 429 000 $."),
            "tr": {
                "A slice of paradise": "Un coin de paradis",
                "A 3-bedroom, 2-bath canal home on an 11,587 sq ft lot in SE Cape Coral, with Gulf access, a dock, a boat lift with power and a 2018 seawall. The roof was replaced in 2022, impact sliders went in during 2023 and the A/C in 2024. It sits in flood zone X and can be sold turnkey.":
                    ("Une maison de 3 chambres et 2 salles de bains au bord d’un canal, sur un terrain de 1&nbsp;076&nbsp;m² "
                     "(11&nbsp;587&nbsp;pi²) dans le sud-est de Cape Coral, avec accès au golfe, un ponton, un élévateur à "
                     "bateau électrifié et un mur de quai de 2018. Le toit a été refait en 2022, des baies vitrées "
                     "anti-ouragan posées en 2023 et la climatisation remplacée en 2024. Elle se trouve hors de la zone "
                     "inondable à haut risque et peut être vendue clés en main."),
                "15 min to the river": "15&nbsp;min jusqu’à la rivière",
                "1 bridge, 9′0″": "1 pont, 2,74&nbsp;m",
                "Dock, lift and electric": "Ponton, élévateur et électricité",
                "1,498 sq ft": "139&nbsp;m² (1&nbsp;498&nbsp;pi²)",
                "1,807 sq ft": "168&nbsp;m² (1&nbsp;807&nbsp;pi²)",
                "11,587 sq ft": "1&nbsp;076&nbsp;m² (11&nbsp;587&nbsp;pi²)",
                "Gulf, 1 bridge": "Golfe, 1 pont",
                "81 to 120 ft": "25 à 37&nbsp;m",
                "Dock, lift, electric": "Ponton, élévateur, électricité",
                "X": "Hors zone à haut risque (X)",
                "Front of 1150 SE 36th St at dusk": "La façade du 1150 SE 36th St au crépuscule",
                "Living room with sliders to the lanai": "Le séjour et ses baies coulissantes ouvertes sur le lanai",
                "Screened lanai looking out to the canal": "Le lanai moustiquaire, face au canal",
                "Dock and boat lift on the canal behind the home":
                    "Le ponton et l’élévateur à bateau sur le canal, derrière la maison",
                "Boat route from 1150 SE 36th St under one bridge to the Caloosahatchee River":
                    "L’itinéraire en bateau du 1150 SE 36th St jusqu’à la rivière Caloosahatchee, sous un pont",
                "Bridge 9′0″": "Pont 2,74&nbsp;m",
                "About 15 minutes from this dock to the Caloosahatchee River, under one bridge.":
                    "Environ 15&nbsp;minutes de ce ponton jusqu’à la rivière Caloosahatchee, en passant sous un pont.",
                "15 min": "15&nbsp;min",
                "2.0 miles": "3,2&nbsp;km (2,0&nbsp;milles)",
                "Del Prado Blvd S over Plato Canal, 9′0″": "Del Prado Blvd S, sur le canal Plato, 2,74&nbsp;m (9′0″)",
                "9′0″": "2,74&nbsp;m (9′0″)",
            },
        },
    },
    {
        "key": "nw41",
        "slug": "1425-nw-41st-pl",
        "home": "cape",
        "address": "1425 NW 41st Pl",
        "city": "Cape Coral",
        "zip": "33993",
        "price": 299000,
        "mls": "2026043580",
        "status": {"en": "Active", "fr": "En vente"},
        "card": {
            "img": "site/assets/listings/nw41-01.webp", "w": 1024, "h": 682,
            "en": {"title": "Build your dream waterfront home", "line": "Lot on the water, no bridges.",
                   "alt": "The lot at 1425 NW 41st Pl on its canal"},
            "fr": {"title": "Construisez votre maison au bord de l’eau", "line": "Terrain sur l’eau, sans pont.",
                   "alt": "Le terrain du 1425 NW 41st Pl sur son canal"},
        },
        "fr_page": {
            "seo_title": "1425 NW 41st Pl, Cape Coral : terrain sans pont | Soline Jellerson",
            "seo_desc": ("Terrain de 987 m² sur un canal avec accès au golfe et sans pont jusqu’à Matlacha Pass : "
                         "tous les bateaux passent, voiliers compris. 299 000 $."),
            "tr": {
                "Build your dream waterfront home": "Construisez votre maison au bord de l’eau",
                "A 0.244-acre homesite (Lots 12 and 13) with 85 ft on a Gulf-access canal and no bridges between the seawall and Matlacha Pass, so any boat fits, sailboats included. East exposure puts the sunrise over the water. Zoned R1-W, flood zone AE, currently on well and septic, and inside the City’s North 3 Utilities Extension Project area; ask Soline about assessments.":
                    ("Un terrain de 987&nbsp;m² (lots 12 et 13) avec 26&nbsp;m de façade sur un canal avec accès "
                     "au golfe, et aucun pont entre le mur de quai et Matlacha Pass&nbsp;: tous les bateaux passent, "
                     "voiliers compris. Orienté à l’est, il voit le soleil se lever sur l’eau. Zonage R1-W, en zone "
                     "inondable à haut risque (AE), actuellement sur puits et fosse septique, et dans le périmètre du "
                     "projet North 3 de raccordement aux réseaux de la Ville&nbsp;; demandez à Soline le coût prévu du "
                     "raccordement."),
                "No bridges, any boat": "Sans pont, tous les bateaux",
                "25 min to Matlacha Pass": "25&nbsp;min jusqu’à Matlacha Pass",
                "Sunrise over the water": "Lever de soleil sur l’eau",
                "0.244 acre": "987&nbsp;m²",
                "85 ft": "26&nbsp;m (85&nbsp;pi)",
                "Gulf, no bridges": "Golfe, sans pont",
                "31 to 80 ft": "9 à 24&nbsp;m",
                "AE": "À haut risque (AE)",
                "Well and septic": "Puits et fosse septique",
                "North 3 UEP area": "Secteur North 3 (UEP)",
                "$3,079": "3&nbsp;079&nbsp;$",
                "The lot at 1425 NW 41st Pl with the canal behind it":
                    "Le terrain du 1425 NW 41st Pl, avec le canal derrière",
                "Street view of the lot": "Le terrain vu de la rue",
                "Boat route from 1425 NW 41st Pl to Matlacha Pass with no bridges":
                    "L’itinéraire en bateau du 1425 NW 41st Pl jusqu’à Matlacha Pass, sans pont",
                "About 25 minutes from this lot to Matlacha Pass, with no bridges on the way.":
                    "Environ 25&nbsp;minutes de ce terrain jusqu’à Matlacha Pass, sans aucun pont sur le trajet.",
                "25 min": "25&nbsp;min",
                "3.4 miles": "5,5&nbsp;km (3,4&nbsp;milles)",
                "None, any boat height fits": "Aucun, quelle que soit la hauteur du bateau",
            },
        },
    },
    {
        "key": "se19",
        "slug": "1621-se-19th-ln",
        "home": "cape",
        "address": "1621 SE 19th Ln",
        "city": "Cape Coral",
        "zip": "33990",
        "price": 78500,
        "mls": "2026037322",
        "status": {"en": "Active", "fr": "En vente"},
        "card": {
            "img": "site/assets/listings/se19-01.webp", "w": 1024, "h": 682,
            "en": {"title": "Build in the heart of SE Cape", "line": "Homesite with city water and sewer.",
                   "alt": "The lot at 1621 SE 19th Ln between two newer homes"},
            "fr": {"title": "Construire au cœur du sud-est de Cape Coral",
                   "line": "Terrain constructible raccordé à l’eau et aux égouts de la ville.",
                   "alt": "Le terrain du 1621 SE 19th Ln entre deux maisons récentes"},
        },
        "fr_page": {
            "seo_title": "1621 SE 19th Ln, Cape Coral : terrain à bâtir | Soline Jellerson",
            "seo_desc": ("Terrain de 24 × 38 m dans un quartier établi du sud-est de Cape Coral, raccordé à l’eau "
                         "et aux égouts de la ville. Zonage R1-D. 78 500 $."),
            "tr": {
                "Build in the heart of SE Cape": "Construire au cœur du sud-est de Cape Coral",
                "An 80 × 125 ft homesite (Lots 37 and 38) in an established SE Cape Coral neighborhood, close to Del Prado Blvd, shopping, dining and schools, with quick access to Veterans Memorial Pkwy and Fort Myers. City water and sewer are connected, along with electricity and cable. Zoned R1-D. It isn’t on a canal, but the Horton Park Boat Ramp on the Caloosahatchee River is about 7 minutes away by car.":
                    ("Un terrain de 24&nbsp;×&nbsp;38&nbsp;m (lots 37 et 38) dans un quartier établi du sud-est "
                     "de Cape Coral, près de Del Prado Blvd, des commerces, des restaurants et des écoles, avec un accès "
                     "rapide à Veterans Memorial Pkwy et à Fort Myers. Il est raccordé à l’eau et aux égouts de la ville, "
                     "ainsi qu’à l’électricité et au câble. Zonage R1-D. Il n’est pas au bord d’un canal, mais la rampe "
                     "de mise à l’eau de Horton Park, sur la rivière Caloosahatchee, est à environ 7&nbsp;minutes en voiture."),
                "City water and sewer": "Eau et égouts de la ville",
                "7 min to the river ramp": "7&nbsp;min de la rampe sur la rivière",
                "80 × 125 ft": "24&nbsp;×&nbsp;38&nbsp;m",
                "37 and 38": "37 et 38",
                "Not on the water": "Pas au bord de l’eau",
                "Horton Park, 7 min": "Horton Park, 7&nbsp;min",
                "Electric and cable": "Électricité et câble",
                "$1,290 (2025)": "1&nbsp;290&nbsp;$ (2025)",
                "The lot at 1621 SE 19th Ln between two newer homes":
                    "Le terrain du 1621 SE 19th Ln, entre deux maisons récentes",
                "Street view of the lot with neighboring homes on both sides":
                    "Le terrain vu de la rue, entre les maisons voisines",
                "Looking across the lot along the side property line": "Le terrain, le long de sa limite latérale",
                "The lot and the neighborhood beyond": "Le terrain et le quartier au-delà",
                "The lot from the edge of the street": "Le terrain depuis le bord de la rue",
                "Map of the drive from 1621 SE 19th Ln to the Horton Park Boat Ramp on the Caloosahatchee River":
                    ("Carte du trajet en voiture du 1621 SE 19th Ln jusqu’à la rampe de Horton Park, sur la rivière "
                     "Caloosahatchee"),
                "No canal here, but the river is close. Trailer your boat to the Horton Park Boat Ramp, about 7 minutes away, and launch straight into the Caloosahatchee River.":
                    ("Pas de canal ici, mais la rivière est toute proche. Remorquez votre bateau jusqu’à la rampe de Horton "
                     "Park, à environ 7&nbsp;minutes, et mettez-le directement à l’eau dans la rivière Caloosahatchee."),
                "Horton Park Boat Ramp": "Rampe de Horton Park",
                "2.7 miles, about 7 min": "4,3&nbsp;km, environ 7&nbsp;min",
                "Straight into the Caloosahatchee": "Directement dans la Caloosahatchee",
            },
        },
    },
    {
        "key": "nw6",
        "slug": "2237-nw-6th-st",
        "home": "cape",
        "address": "2237 NW 6th St",
        "city": "Cape Coral",
        "zip": "33993",
        "price": 69000,
        "mls": "2026043587",
        "status": {"en": "Active", "fr": "En vente"},
        "card": {
            "img": "site/assets/listings/nw6-01.webp", "w": 1024, "h": 682,
            "en": {"title": "A homesite on a freshwater canal", "line": "Freshwater canal lot, 80 by 125 ft.",
                   "alt": "The lot at 2237 NW 6th St seen from the street"},
            "fr": {"title": "Un terrain sur un canal d’eau douce", "line": "Terrain sur canal d’eau douce, 24 × 38&nbsp;m.",
                   "alt": "Le terrain du 2237 NW 6th St vu depuis la rue"},
        },
        "fr_page": {
            "seo_title": "2237 NW 6th St, Cape Coral : terrain sur un canal | Soline Jellerson",
            "seo_desc": ("Terrain de 24 × 38 m sur un canal d’eau douce au nord-ouest de Cape Coral, hors zone "
                         "inondable à haut risque, à 5 min d’une rampe. 69 000 $."),
            "tr": {
                "A homesite on a freshwater canal": "Un terrain sur un canal d’eau douce",
                "An 80 × 125 ft homesite (Lots 19 and 20) on a freshwater canal in northwest Cape Coral, on a quiet, city-maintained street near Pine Island Rd and Burnt Store Rd. It sits in flood zone X, outside the high-risk flood area, which helps when you build and insure. Zoned R1-W with electricity on the property, currently well and septic, and inside the City’s future North 4 Utilities Extension area; ask Soline about assessments. The canal has no Gulf access; for saltwater trips, the Burnt Store Boat Ramp is about 5 minutes away by car.":
                    ("Un terrain de 24&nbsp;×&nbsp;38&nbsp;m (lots 19 et 20) sur un canal d’eau douce, dans le "
                     "nord-ouest de Cape Coral, dans une rue calme entretenue par la ville, près de Pine Island Rd et de "
                     "Burnt Store Rd. Il se trouve hors de la zone inondable à haut risque, ce qui aide pour construire et "
                     "pour s’assurer. Zonage R1-W, électricité sur le terrain, actuellement sur puits et fosse septique, "
                     "et dans le futur périmètre North 4 de raccordement aux réseaux de la Ville&nbsp;; demandez à Soline "
                     "le coût prévu du raccordement. Le canal n’a pas d’accès au golfe&nbsp;; pour sortir en mer, la "
                     "rampe de mise à l’eau de Burnt Store est à environ 5&nbsp;minutes en voiture."),
                "Freshwater canal": "Canal d’eau douce",
                "5 min to a Gulf ramp": "5&nbsp;min d’une rampe vers le golfe",
                "Flood zone X": "Hors zone à haut risque",
                "19 and 20": "19 et 20",
                "No, ramp 5 min away": "Non, rampe à 5&nbsp;min",
                "31 to 80 ft": "9 à 24&nbsp;m",
                "X": "Hors zone à haut risque (X)",
                "Well and septic, electric": "Puits, fosse septique, électricité",
                "Future North 4 UEP area": "Futur secteur North 4 (UEP)",
                "$964 (2025)": "964&nbsp;$ (2025)",
                "The lot at 2237 NW 6th St seen from the street": "Le terrain du 2237 NW 6th St, vu de la rue",
                "The freshwater canal behind the lot, with homes on the far bank":
                    "Le canal d’eau douce derrière le terrain, avec des maisons sur l’autre rive",
                "Wide view across the lot from the street": "Vue d’ensemble du terrain depuis la rue",
                "Map of the drive from 2237 NW 6th St to the Burnt Store Boat Ramp, then the boat route from the ramp under one bridge to Matlacha Pass":
                    ("Carte du trajet en voiture du 2237 NW 6th St jusqu’à la rampe de Burnt Store, puis de l’itinéraire "
                     "en bateau depuis la rampe jusqu’à Matlacha Pass, sous un pont"),
                "Burnt Store ramp": "Rampe de Burnt Store",
                "Bridge 9′0″": "Pont 2,74&nbsp;m",
                "The canal out back is fresh water. For the Gulf, trailer your boat to the Burnt Store Boat Ramp, about 5 minutes away, then it’s about 12 minutes by boat to Matlacha Pass.":
                    ("Le canal derrière le terrain est en eau douce. Pour le golfe, remorquez votre bateau jusqu’à la rampe "
                     "de Burnt Store, à environ 5&nbsp;minutes, puis comptez environ 12&nbsp;minutes en bateau jusqu’à Matlacha Pass."),
                "Burnt Store Boat Ramp": "Rampe de Burnt Store",
                "2.8 miles, about 5 min": "4,5&nbsp;km, environ 5&nbsp;min",
                "12 min to Matlacha Pass": "12&nbsp;min jusqu’à Matlacha Pass",
                "Old Burnt Store Rd S, 9′0″": "Old Burnt Store Rd S, 2,74&nbsp;m (9′0″)",
                "Drive time from Google Maps in typical traffic. Boat time is an estimate at a steady canal pace, and the clearance is the City figure at mean high water, lower at high tide. Trailer parking is paid with the Passport Parking app; the $75 annual decal (plus tax) is for Cape Coral residents.":
                    ("Temps de trajet selon Google Maps, en circulation habituelle. Le temps en bateau est une estimation à "
                     "allure régulière dans les canaux, et le tirant d’air est celui de la Ville à marée haute moyenne, plus "
                     "bas lors des plus hautes marées. Le stationnement de la remorque se paie avec l’application Passport "
                     "Parking&nbsp;; la vignette annuelle à 75&nbsp;$ (plus taxes) est réservée aux résidents de Cape Coral."),
            },
        },
    },
]
