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
                 "with the Gulf about 20 minutes by boat."),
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
                 "grand ponton en composite et son élévateur à bateau&nbsp;; le golfe est à une vingtaine de minutes en "
                 "bateau."),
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
    {
        "key": "se36",
        "slug": "1150-se-36th-st",
        "home": "cape",
        "address": "1150 SE 36th St",
        "city": "Cape Coral",
        "price": 429000,
        "card": {
            "img": "site/assets/listings/se36-16.webp", "w": 1024, "h": 682,
            "en": {"title": "A slice of paradise", "line": "3 bed, 2 bath, 1,498 sq ft, Gulf access.",
                   "alt": "Dock and boat lift on the canal behind 1150 SE 36th St"},
            "fr": {"title": "Un coin de paradis", "line": "3 chambres, 2 salles de bains, 139&nbsp;m², accès au golfe.",
                   "alt": "Le ponton et l’élévateur à bateau sur le canal, derrière le 1150 SE 36th St"},
        },
    },
    {
        "key": "nw41",
        "slug": "1425-nw-41st-pl",
        "home": "cape",
        "address": "1425 NW 41st Pl",
        "city": "Cape Coral",
        "price": 299000,
        "card": {
            "img": "site/assets/listings/nw41-01.webp", "w": 1024, "h": 682,
            "en": {"title": "Build your dream waterfront home", "line": "Double lot on the water, no bridges.",
                   "alt": "The double lot at 1425 NW 41st Pl on its canal"},
            "fr": {"title": "Construisez votre maison au bord de l’eau", "line": "Double terrain sur l’eau, sans pont.",
                   "alt": "Le double terrain du 1425 NW 41st Pl sur son canal"},
        },
    },
    {
        "key": "se19",
        "slug": "1621-se-19th-ln",
        "home": "cape",
        "address": "1621 SE 19th Ln",
        "city": "Cape Coral",
        "price": 78500,
        "card": {
            "img": "site/assets/listings/se19-01.webp", "w": 1024, "h": 682,
            "en": {"title": "Build in the heart of SE Cape", "line": "Homesite with city water and sewer.",
                   "alt": "The lot at 1621 SE 19th Ln between two newer homes"},
            "fr": {"title": "Construire au cœur du sud-est de Cape Coral",
                   "line": "Terrain constructible raccordé à l’eau et aux égouts de la ville.",
                   "alt": "Le terrain du 1621 SE 19th Ln entre deux maisons récentes"},
        },
    },
    {
        "key": "nw6",
        "slug": "2237-nw-6th-st",
        "home": "cape",
        "address": "2237 NW 6th St",
        "city": "Cape Coral",
        "price": 69000,
        "card": {
            "img": "site/assets/listings/nw6-01.webp", "w": 1024, "h": 682,
            "en": {"title": "A homesite on a freshwater canal", "line": "Freshwater canal lot, 80 by 125 ft.",
                   "alt": "The lot at 2237 NW 6th St seen from the street"},
            "fr": {"title": "Un terrain sur un canal d’eau douce", "line": "Terrain sur canal d’eau douce, 24 × 38&nbsp;m.",
                   "alt": "Le terrain du 2237 NW 6th St vu depuis la rue"},
        },
    },
]
