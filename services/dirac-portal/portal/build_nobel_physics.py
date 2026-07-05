#!/usr/bin/env python3

import html
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import OrderedDict
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PRIZES_PATH = Path("/tmp/nobel_prizes_phy.json")
LAUREATES_PATH = Path("/tmp/nobel_phy_laureates.json")
OUTPUT_PATH = ROOT / "nobel-physics.json"
WIKI_CACHE_PATH = Path("/tmp/nobel_wikipedia_descriptions.json")


COUNTRY_TO_FR = {
    "France": "France",
    "Germany": "Allemagne",
    "United Kingdom": "Royaume-Uni",
    "United States": "Etats-Unis",
    "USA": "Etats-Unis",
    "Sweden": "Suede",
    "Switzerland": "Suisse",
    "Austria": "Autriche",
    "Hungary": "Hongrie",
    "Italy": "Italie",
    "Poland": "Pologne",
    "Netherlands": "Pays-Bas",
    "the Netherlands": "Pays-Bas",
    "Belgium": "Belgique",
    "Denmark": "Danemark",
    "Norway": "Norvege",
    "Finland": "Finlande",
    "Spain": "Espagne",
    "Ireland": "Irlande",
    "Canada": "Canada",
    "Australia": "Australie",
    "New Zealand": "Nouvelle-Zelande",
    "Japan": "Japon",
    "China": "Chine",
    "Taiwan": "Taiwan",
    "India": "Inde",
    "Pakistan": "Pakistan",
    "Israel": "Israel",
    "Russia": "Russie",
    "Soviet Union": "Union sovietique",
    "USSR": "Union sovietique",
    "Hong Kong": "Hong Kong",
    "Ukraine": "Ukraine",
    "Romania": "Roumanie",
    "Argentina": "Argentine",
    "South Africa": "Afrique du Sud",
    "Mexico": "Mexique",
    "Egypt": "Egypte",
    "Brazil": "Bresil",
    "Portugal": "Portugal",
    "Greece": "Grece",
    "Czech Republic": "Tchequie",
    "Slovakia": "Slovaquie",
    "Serbia": "Serbie",
    "Croatia": "Croatie",
    "Slovenia": "Slovenie",
    "Bosnia and Herzegovina": "Bosnie-Herzegovine",
    "Tunisia": "Tunisie",
}

ADJECTIVE_TO_COUNTRY_FR = {
    "French": "France",
    "German": "Allemagne",
    "British": "Royaume-Uni",
    "American": "Etats-Unis",
    "Dutch": "Pays-Bas",
    "Swedish": "Suede",
    "Swiss": "Suisse",
    "Hungarian": "Hongrie",
    "Austrian": "Autriche",
    "Italian": "Italie",
    "Polish": "Pologne",
    "Belgian": "Belgique",
    "Danish": "Danemark",
    "Norwegian": "Norvege",
    "Finnish": "Finlande",
    "Spanish": "Espagne",
    "Irish": "Irlande",
    "Canadian": "Canada",
    "Australian": "Australie",
    "New Zealand": "Nouvelle-Zelande",
    "Japanese": "Japon",
    "Chinese": "Chine",
    "Taiwanese": "Taiwan",
    "Indian": "Inde",
    "Pakistani": "Pakistan",
    "Israeli": "Israel",
    "Russian": "Russie",
    "Ukrainian": "Ukraine",
    "Romanian": "Roumanie",
    "Argentine": "Argentine",
    "South African": "Afrique du Sud",
    "Mexican": "Mexique",
    "Egyptian": "Egypte",
    "Brazilian": "Bresil",
    "Portuguese": "Portugal",
    "Greek": "Grece",
    "Czech": "Tchequie",
    "Slovak": "Slovaquie",
    "Serbian": "Serbie",
    "Croatian": "Croatie",
    "Slovenian": "Slovenie",
    "Bosnian": "Bosnie-Herzegovine",
    "Scottish": "Ecosse",
    "English": "Angleterre",
}


DESCRIPTION_PHRASES = OrderedDict(
    [
        ("theoretical physicist", "physicien theoricien"),
        ("experimental physicist", "physicien experimental"),
        ("quantum physicist", "physicien quantique"),
        ("particle physicist", "physicien des particules"),
        ("astrophysicist", "astrophysicien"),
        ("nuclear physicist", "physicien nucleaire"),
        ("solid-state physicist", "physicien de la matiere condensee"),
        ("condensed matter physicist", "physicien de la matiere condensee"),
        ("optical physicist", "physicien de l'optique"),
        ("applied physicist", "physicien applique"),
        ("physicist and chemist", "physicien et chimiste"),
        ("physicist", "physicien"),
        ("chemist", "chimiste"),
        ("astronomer", "astronome"),
        ("mathematician", "mathematicien"),
        ("engineer", "ingenieur"),
        ("inventor", "inventeur"),
        ("professor of physics", "professeur de physique"),
        ("academic", "universitaire"),
    ]
)


WORD_REPLACEMENTS = OrderedDict(
    [
        (" x-rays ", " rayons x "),
        (" x-ray ", " rayons x "),
        (" cathode rays", " rayons cathodiques"),
        (" radioactivity", " radioactivite"),
        (" radiation phenomena", " phenomenes de rayonnement"),
        (" radiation of heat", " rayonnement thermique"),
        (" wireless telegraphy", " telegraphie sans fil"),
        (" equation of state", " equation d'etat"),
        (" low temperatures", " basses temperatures"),
        (" liquid helium", " helium liquide"),
        (" crystals", " cristaux"),
        (" crystal structure", " structure cristalline"),
        (" energy quanta", " quanta d'energie"),
        (" photoelectric effect", " effet photoelectrique"),
        (" structure of atoms", " structure des atomes"),
        (" x-ray spectroscopy", " spectroscopie des rayons x"),
        (" wave nature of electrons", " nature ondulatoire des electrons"),
        (" quantum mechanics", " mecanique quantique"),
        (" cosmic radiation", " rayonnement cosmique"),
        (" positron", " positon"),
        (" neutron", " neutron"),
        (" cyclotron", " cyclotron"),
        (" magnetic moment of the proton", " moment magnetique du proton"),
        (" atomic nuclei", " noyaux atomiques"),
        (" exclusion principle", " principe d'exclusion"),
        (" upper atmosphere", " haute atmosphere"),
        (" mesons", " mesons"),
        (" atomic nuclei", " noyaux atomiques"),
        (" semiconductors", " semi-conducteurs"),
        (" transistor effect", " effet transistor"),
        (" parity laws", " lois de parite"),
        (" cherenkov effect", " effet Tcherenkov"),
        (" bubble chamber", " chambre a bulles"),
        (" elementary particles", " particules elementaires"),
        (" superconductivity", " supraconductivite"),
        (" tunnel barrier", " barriere tunnel"),
        (" pulsars", " pulsars"),
        (" blackbody form", " forme de corps noir"),
        (" cosmic microwave background radiation", " rayonnement fossile cosmologique"),
        (" giant magnetoresistance", " magnetoresistance geante"),
        (" integrated circuit", " circuit integre"),
        (" bose-einstein condensation", " condensation de Bose-Einstein"),
        (" cosmic neutrinos", " neutrinos cosmiques"),
        (" cosmic x-ray sources", " sources cosmiques de rayons x"),
        (" strong interaction", " interaction forte"),
        (" laser-based precision spectroscopy", " spectroscopie de precision fondee sur le laser"),
        (" optical frequency comb technique", " technique du peigne de frequences optiques"),
        (" graphene", " graphene"),
        (" supernovae", " supernovas"),
        (" individual quantum systems", " systemes quantiques individuels"),
        (" blue light-emitting diodes", " diodes electroluminescentes bleues"),
        (" neutrino oscillations", " oscillations de neutrinos"),
        (" gravitational waves", " ondes gravitationnelles"),
        (" optical tweezers", " pinces optiques"),
        (" exoplanet orbiting a solar-type star", " exoplanete en orbite autour d'une etoile semblable au Soleil"),
        (" global warming", " rechauffement climatique"),
        (" quantum information science", " science de l'information quantique"),
        (" entangled photons", " photons intriques"),
        (" bell inequalities", " inegalites de Bell"),
        (" attosecond pulses of light", " impulsions lumineuses attosecondes"),
        (" electron dynamics in matter", " dynamique des electrons dans la matiere"),
        (" artificial neural networks", " reseaux de neurones artificiels"),
        (" machine learning", " apprentissage automatique"),
    ]
)


PHRASE_REPLACEMENTS = OrderedDict(
    [
        ("in recognition of the extraordinary services he has rendered by the discovery of ", "la decouverte de "),
        ("in recognition of the extraordinary services he has rendered by his discovery of ", "la decouverte de "),
        ("in recognition of the extraordinary services she has rendered by the discovery of ", "la decouverte de "),
        ("in recognition of the extraordinary services they have rendered by their joint researches on ", "leurs recherches communes sur "),
        ("in recognition of the extraordinary service they rendered by their researches into ", "leurs recherches sur "),
        ("in recognition of the extraordinary service they rendered by ", ""),
        ("in recognition of the great merits of his theoretical and experimental investigations on ", "ses recherches theoriques et experimentales sur "),
        ("in recognition of the services he rendered to the advancement of physics by his discovery of ", "sa decouverte de "),
        ("in recognition of the service he has rendered to precision measurements in physics by his discovery of ", "sa decouverte de "),
        ("in recognition of their contributions to the development of ", "leurs contributions au developpement de "),
        ("for his discovery of the characteristic röntgen radiation of the elements", "la mise en evidence du rayonnement X caracteristique des elements"),
        ("for his services to theoretical physics, and especially for his discovery of the law of the photoelectric effect", "ses contributions a la physique theorique, en particulier la loi de l'effet photoelectrique"),
        ("for his optical precision instruments and the spectroscopic and metrological investigations carried out with their aid", "ses instruments optiques de precision et les recherches spectroscopiques et metrologiques rendues possibles par ceux-ci"),
        ("for his method of reproducing colours photographically based on the phenomenon of interference", "sa methode de reproduction photographique des couleurs fondee sur les phenomenes d'interference"),
        ("for his work on the equation of state for gases and liquids", "ses travaux sur l'equation d'etat des gaz et des liquides"),
        ("for his work on cathode rays", "ses travaux sur les rayons cathodiques"),
        ("for his work on the elementary charge of electricity and on the photoelectric effect", "ses travaux sur la charge elementaire de l'electricite et sur l'effet photoelectrique"),
        ("for his work on the scattering of light and for the discovery of the effect named after him", "ses travaux sur la diffusion de la lumiere et la decouverte de l'effet Raman"),
        ("for his discovery of the wave nature of electrons", "la decouverte de la nature ondulatoire des electrons"),
        ("for the creation of quantum mechanics, the application of which has, inter alia, led to the discovery of the allotropic forms of hydrogen", "la creation de la mecanique quantique, dont l'application a notamment mene a la decouverte des formes allotropiques de l'hydrogene"),
        ("for the discovery of new productive forms of atomic theory", "la decouverte de nouvelles formes fecondes de la theorie atomique"),
        ("for his discovery of cosmic radiation", "la decouverte du rayonnement cosmique"),
        ("for his discovery of the positron", "la decouverte du positon"),
        ("for their experimental discovery of the diffraction of electrons by crystals", "la mise en evidence experimentale de la diffraction des electrons par les cristaux"),
        ("for his demonstrations of the existence of new radioactive elements produced by neutron irradiation, and for his related discovery of nuclear reactions brought about by slow neutrons", "la mise en evidence de nouveaux elements radioactifs produits par irradiation neutronique et la decouverte des reactions nucleaires provoquees par les neutrons lents"),
        ("for the invention and development of the cyclotron and for results obtained with it, especially with regard to artificial radioactive elements", "l'invention et le developpement du cyclotron, ainsi que les resultats obtenus grace a lui, notamment sur les elements radioactifs artificiels"),
        ("for his resonance method for recording the magnetic properties of atomic nuclei", "sa methode de resonance pour enregistrer les proprietes magnetiques des noyaux atomiques"),
        ("for the discovery of the exclusion principle, also called the pauli principle", "la decouverte du principe d'exclusion, aussi appele principe de Pauli"),
        ("for the invention of an apparatus to produce extremely high pressures, and for the discoveries he made therewith in the field of high pressure physics", "l'invention d'un appareil permettant de produire des pressions extremes, ainsi que les decouvertes realisees grace a lui en physique des hautes pressions"),
        ("for the discovery of giant magnetoresistance", "la decouverte de la magnetoresistance geante"),
        ("for decisive contributions to the ligo detector and the observation of gravitational waves", "des contributions decisives au detecteur LIGO et a l'observation des ondes gravitationnelles"),
        ("for experimental methods that generate attosecond pulses of light for the study of electron dynamics in matter", "des methodes experimentales generant des impulsions lumineuses attosecondes pour etudier la dynamique des electrons dans la matiere"),
        ("for foundational discoveries and inventions that enable machine learning with artificial neural networks", "des decouvertes et inventions fondatrices qui rendent possible l'apprentissage automatique avec des reseaux de neurones artificiels"),
        ("for the discovery of macroscopic quantum mechanical tunnelling and energy quantisation in an electric circuit", "la decouverte de l'effet tunnel quantique macroscopique et de la quantification de l'energie dans un circuit electrique"),
        ("for the physical modelling of earth’s climate, quantifying variability and reliably predicting global warming", "la modelisation physique du climat terrestre, la quantification de sa variabilite et la prediction fiable du rechauffement climatique"),
        ("for the discovery of the interplay of disorder and fluctuations in physical systems from atomic to planetary scales", "la decouverte du role conjoint du desordre et des fluctuations dans des systemes physiques allant de l'echelle atomique a l'echelle planetaire"),
        ("the remarkable rays subsequently named after him", "ces rayons remarquables, plus tard appeles rayons X"),
        ("the influence of magnetism upon radiation phenomena", "l'influence du magnetisme sur les phenomenes de rayonnement"),
        ("the radiation phenomena discovered by professor henri becquerel", "les phenomenes de rayonnement mis en evidence par Henri Becquerel"),
        ("spontaneous radioactivity", "radioactivite spontanee"),
        ("his investigations of the densities of the most important gases and his discovery of argon in connection with these studies", "ses recherches sur la densite des principaux gaz et sa decouverte de l'argon"),
    ]
)

DESCRIPTOR_OVERRIDES = {
    "26": "physicien theoricien germano-suisse",
    "33": "physicien americain",
    "43": "physicien americain",
    "44": "physicien americain",
    "55": "physicien britannique",
    "93": "physicien hongrois-britannique",
    "101": "radioastronome britannique",
    "102": "physicien danois",
    "103": "physicien nucleaire americain-danois",
    "105": "physicien americain",
    "111": "physicien americain",
    "114": "physicien theoricien pakistanais",
    "119": "physicien americain",
    "124": "physicien des particules italien",
    "145": "physicien canadien",
    "146": "physicien americain",
    "150": "physicien americain",
    "153": "physicien francais",
    "157": "physicien chinois-americain",
    "740": "physicien americain",
    "776": "physicien des particules et theoricien des cordes americain",
    "814": "physicien francais",
    "849": "physicien neerlandais-britannique",
    "865": "astrophysicien australien",
    "866": "astrophysicien americain",
    "877": "physicien americain",
    "920": "astrophysicien canadien",
    "942": "physicien americain",
    "960": "physicien americain",
    "962": "physicienne et ingenieure canadienne",
    "975": "astronome suisse",
    "990": "astronome americaine",
    "1012": "physicien francais",
    "1014": "physicien quantique autrichien",
    "1026": "physicien francais",
    "1027": "physicien hongrois-autrichien",
    "1028": "physicienne franco-suedoise",
}


NON_AWARDED_REASONS = {
    1916: "Le prix n'a pas ete attribue en raison du contexte de la Premiere Guerre mondiale; la somme a ete versee au fonds special de la categorie.",
    1931: "Le prix n'a pas ete attribue faute de candidature jugee suffisamment convaincante; la somme a ete versee au fonds special de la categorie.",
    1934: "Le prix n'a pas ete attribue faute de candidature jugee suffisamment convaincante; un tiers a ete reverse au fonds principal et le reste au fonds special de la categorie.",
    1940: "Le prix n'a pas ete attribue en raison de la Seconde Guerre mondiale; un tiers a ete reverse au fonds principal et le reste au fonds special de la categorie.",
    1941: "Le prix n'a pas ete attribue en raison de la Seconde Guerre mondiale; un tiers a ete reverse au fonds principal et le reste au fonds special de la categorie.",
    1942: "Le prix n'a pas ete attribue en raison de la Seconde Guerre mondiale; un tiers a ete reverse au fonds principal et le reste au fonds special de la categorie.",
}

TITLE_OVERRIDES = {
    1901: "Rayons X",
    1902: "Magnetisme et lumiere",
    1903: "Radioactivite",
    1904: "Argon et gaz",
    1905: "Rayons cathodiques",
    1906: "Electricite dans les gaz",
    1907: "Optique de precision",
    1908: "Couleurs par interference",
    1909: "Telegraphie sans fil",
    1910: "Equation d'etat",
    1911: "Rayonnement thermique",
    1912: "Phares automatiques",
    1913: "Helium liquide",
    1914: "Rayons X et cristaux",
    1915: "Cristallographie X",
    1916: "Le prix suspendu par la guerre",
    1917: "Spectres X des elements",
    1918: "Quanta d'energie",
    1919: "Doppler et effet Stark",
    1920: "Alliages de precision",
    1921: "Effet photoelectrique",
    1922: "Structure de l'atome",
    1923: "Charge de l'electron",
    1924: "Spectroscopie X",
    1925: "Collisions electron-atome",
    1926: "Matiere discontinue",
    1927: "Photons et traces de particules",
    1928: "Emission thermoionique",
    1929: "Ondes de matiere",
    1930: "Effet Raman",
    1931: "Une annee sans laureat",
    1932: "Mecanique quantique",
    1933: "Theorie atomique moderne",
    1934: "Le jury retient son choix",
    1935: "Neutron",
    1936: "Rayons cosmiques et positon",
    1937: "Diffraction des electrons",
    1938: "Neutrons lents",
    1939: "Cyclotron",
    1940: "La physique dans la guerre",
    1941: "Prix interrompu par la guerre",
    1942: "Science, guerre et secret",
    1943: "Jets moleculaires",
    1944: "Resonance nucleaire",
    1945: "Principe d'exclusion",
    1946: "Hautes pressions",
    1947: "Haute atmosphere",
    1948: "Chambre a brouillard",
    1949: "Mesons",
    1950: "Photographies nucleaires",
    1951: "Transmutation des noyaux",
    1952: "Resonance magnetique nucleaire",
    1953: "Microscope a contraste de phase",
    1954: "Fonction d'onde et coincidences",
    1955: "Hydrogene et moment electronique",
    1956: "Transistor",
    1957: "Violation de parite",
    1958: "Effet Tcherenkov",
    1959: "Antiproton",
    1960: "Chambre a bulles",
    1961: "Nucleons et effet Mossbauer",
    1962: "Matiere condensee",
    1963: "Structure du noyau",
    1964: "Masers et lasers",
    1965: "Electrodynamique quantique",
    1966: "Resonances atomiques",
    1967: "Energie des etoiles",
    1968: "Resonances de particules",
    1969: "Classification des particules",
    1970: "Plasmas et magnetisme",
    1971: "Holographie",
    1972: "Supraconductivite BCS",
    1973: "Effet tunnel et Josephson",
    1974: "Radioastronomie et pulsars",
    1975: "Noyau collectif",
    1976: "Nouvelle particule lourde",
    1977: "Desordre electronique",
    1978: "Basses temperatures et fond cosmique",
    1979: "Interaction electrofaible",
    1980: "Symetries brisees",
    1981: "Spectroscopies de precision",
    1982: "Transitions de phase",
    1983: "Etoiles et elements",
    1984: "Bosons W et Z",
    1985: "Effet Hall quantique",
    1986: "Microscopes de l'invisible",
    1987: "Supraconducteurs ceramiques",
    1988: "Neutrino muonique",
    1989: "Horloges atomiques et pieges a ions",
    1990: "Quarks dans le proton",
    1991: "Matiere molle",
    1992: "Detecteurs de particules",
    1993: "Pulsar binaire",
    1994: "Neutrons et matiere",
    1995: "Tau et neutrino",
    1996: "Superfluidite helium-3",
    1997: "Atomes refroidis par laser",
    1998: "Charges fractionnaires",
    1999: "Interactions electrofaibles",
    2000: "Electronique moderne",
    2001: "Condensat de Bose-Einstein",
    2002: "Messagers cosmiques",
    2003: "Supraconducteurs et superfluides",
    2004: "Liberte asymptotique",
    2005: "Coherence optique",
    2006: "Rayonnement fossile",
    2007: "Magnetoresistance geante",
    2008: "Brisure de symetrie",
    2009: "Fibres optiques et CCD",
    2010: "Graphene",
    2011: "Expansion acceleree",
    2012: "Systemes quantiques individuels",
    2013: "Mecanisme de Higgs",
    2014: "LED bleues",
    2015: "Oscillations de neutrinos",
    2016: "Topologie de la matiere",
    2017: "LIGO et ondes gravitationnelles",
    2018: "Pinces optiques et lasers ultracourts",
    2019: "Cosmologie et exoplanetes",
    2020: "Trous noirs",
    2021: "Climat, hasard et fluctuations",
    2022: "Intrication quantique",
    2023: "Impulsions attosecondes",
    2024: "Reseaux de neurones",
    2025: "Circuit quantique macroscopique",
}

SUMMARY_OVERRIDES = {
    1916: "En 1916, la Premiere Guerre mondiale fracture l'Europe savante: laboratoires, correspondances et voyages scientifiques sont bouleverses. Le comite ne decerne pas le prix et verse la dotation au fonds special de la categorie.",
    1931: "En 1931, la physique avance pourtant a grande vitesse entre mecanique quantique et noyau atomique. Mais le comite ne retient aucun travail comme suffisamment decisif cette annee-la, et le prix reste sans laureat.",
    1934: "En 1934, l'entre-deux-guerres est scientifiquement bouillonnant, mais le jury ne trouve pas de decouverte a distinguer selon le seuil exige par le testament Nobel. La dotation est alors repartie entre fonds principal et fonds special.",
    1940: "En 1940, la Seconde Guerre mondiale coupe brutalement les echanges scientifiques europeens. Dans ce climat d'occupation, d'exil et de mobilisation, le prix de physique n'est pas attribue.",
    1941: "En 1941, la guerre s'etend et la recherche bascule vers l'urgence militaire ou le secret. Le Nobel de physique reste en suspens, signe que la communaute scientifique internationale ne fonctionne plus normalement.",
    1942: "En 1942, au coeur du conflit mondial, une partie de la physique nucleaire devient strategique et confidentielle. Le prix n'est pas decerne: l'histoire de la science se joue alors loin des ceremonies publiques.",
    1901: "En 1901, le prix recompense la decouverte des rayons X, qui rendent l'interieur de la matiere et du corps humain directement observable.",
    1902: "En 1902, le prix distingue l'effet du magnetisme sur la lumiere emise par les atomes, une porte d'entree vers la physique atomique moderne.",
    1903: "En 1903, le prix consacre la radioactivite: la matiere revele qu'elle porte en elle des transformations et des energies inattendues.",
    1904: "En 1904, le prix recompense la mesure precise des gaz et la decouverte de l'argon, qui enrichit la comprehension de l'atmosphere.",
    1905: "En 1905, le prix distingue les rayons cathodiques, essentiels pour comprendre les electrons et les decharges electriques dans les gaz.",
    1906: "En 1906, le prix recompense les travaux sur la conduction de l'electricite dans les gaz, au coeur de la physique de l'electron.",
    1907: "En 1907, le prix salue des instruments optiques de precision qui transforment la spectroscopie et la mesure des longueurs.",
    1908: "En 1908, le prix distingue une methode de photographie des couleurs fondee sur les interferences lumineuses.",
    1909: "En 1909, le prix recompense la telegraphie sans fil, ou les ondes electromagnetiques deviennent un moyen de communication mondial.",
    1910: "En 1910, le prix consacre l'equation d'etat des gaz et des liquides, qui relie pression, volume et temperature.",
    1911: "En 1911, le prix distingue les lois du rayonnement thermique, une etape cle vers la physique quantique.",
    1912: "En 1912, le prix recompense des regulateurs automatiques pour l'eclairage maritime, application de precision au service des phares et balises.",
    1913: "En 1913, le prix consacre la physique des basses temperatures et la liquefaction de l'helium.",
    1914: "En 1914, le prix distingue la diffraction des rayons X par les cristaux, qui rend visible l'ordre atomique des solides.",
    1915: "En 1915, le prix recompense l'analyse des structures cristallines par rayons X, devenue une methode centrale pour sonder la matiere.",
    1917: "En 1917, le prix salue la decouverte du rayonnement X caracteristique des elements, outil majeur de spectroscopie atomique.",
    1918: "En 1918, le prix consacre les quanta d'energie de Planck, point de depart de la revolution quantique.",
    1919: "En 1919, le prix distingue l'effet Doppler dans les rayons canaux et le dedoublement des raies spectrales par champ electrique.",
    1920: "En 1920, le prix recompense la decouverte d'anomalies dans les alliages nickel-acier, cruciales pour les mesures de precision.",
    1921: "En 1921, le prix distingue la physique theorique d'Einstein, en particulier la loi de l'effet photoelectrique.",
    1922: "En 1922, le prix consacre la structure de l'atome et le rayonnement qu'il emet, au coeur du modele quantique de Bohr.",
    1923: "En 1923, le prix recompense la mesure de la charge elementaire et les travaux sur l'effet photoelectrique.",
    1924: "En 1924, le prix distingue la spectroscopie des rayons X, qui identifie les elements par leurs signatures atomiques.",
    1925: "En 1925, le prix recompense les lois de collision entre electrons et atomes, preuve directe des niveaux d'energie quantifies.",
    1926: "En 1926, le prix salue l'etude de la structure discontinue de la matiere et l'equilibre de sedimentation.",
    1927: "En 1927, le prix relie diffusion des photons et trajectoires de particules chargees, avec l'effet Compton et la chambre a brouillard.",
    1928: "En 1928, le prix distingue l'emission thermoionique, ou la chaleur permet d'arracher des electrons a un metal.",
    1929: "En 1929, le prix consacre l'idee de de Broglie: les electrons ont aussi une nature ondulatoire.",
    1930: "En 1930, le prix recompense l'effet Raman, qui revele les vibrations de la matiere par diffusion de la lumiere.",
    1932: "En 1932, le prix distingue la creation de la mecanique quantique et ses consequences sur la structure de la matiere.",
    1933: "En 1933, le prix consacre les formes nouvelles de la theorie atomique: equation d'onde de Schrodinger et mecanique de Dirac.",
    1935: "En 1935, le prix recompense la decouverte du neutron, piece manquante pour comprendre le noyau atomique.",
    1936: "En 1936, le prix distingue le rayonnement cosmique et le positon, premiere antiparticule observee.",
    1937: "En 1937, le prix recompense la diffraction des electrons par les cristaux, confirmation spectaculaire de leur nature ondulatoire.",
    1938: "En 1938, le prix salue les reactions nucleaires provoquees par les neutrons lents et la production d'elements radioactifs artificiels.",
    1939: "En 1939, le prix distingue le cyclotron, accelerateur compact qui ouvre une nouvelle ere de physique nucleaire.",
    1943: "En 1943, le prix recompense la methode des jets moleculaires et la mesure du moment magnetique du proton.",
    1944: "En 1944, le prix salue la resonance magnetique des noyaux atomiques, principe qui deviendra central en physique et en imagerie.",
    1945: "En 1945, le prix consacre le principe d'exclusion de Pauli, cle de la structure electronique des atomes.",
    1946: "En 1946, le prix distingue la physique des tres hautes pressions, ou la matiere adopte des comportements nouveaux.",
    1947: "En 1947, le prix recompense l'etude de la haute atmosphere et la decouverte de la couche ionisee dite couche d'Appleton.",
    1948: "En 1948, le prix salue la chambre a brouillard de Wilson et ses decouvertes en physique nucleaire et rayons cosmiques.",
    1949: "En 1949, le prix distingue la prediction des mesons, particules mediatrices des forces nucleaires.",
    1950: "En 1950, le prix recompense la methode photographique d'etude des processus nucleaires et les decouvertes sur les mesons.",
    1951: "En 1951, le prix salue la transmutation des noyaux par particules accelerees, premiere demonstration controlee de reactions nucleaires.",
    1952: "En 1952, le prix distingue les methodes de mesure par resonance magnetique nucleaire.",
    1953: "En 1953, le prix recompense le contraste de phase, qui rend visibles des structures transparentes au microscope.",
    1954: "En 1954, le prix salue l'interpretation statistique de la fonction d'onde et la methode des coincidences.",
    1955: "En 1955, le prix distingue la structure fine de l'hydrogene et la mesure precise du moment magnetique de l'electron.",
    1956: "En 1956, le prix consacre le transistor, composant qui fonde l'electronique moderne.",
    1957: "En 1957, le prix recompense la mise en cause de la parite dans les interactions faibles, choc conceptuel pour les symetries.",
    1958: "En 1958, le prix distingue l'effet Tcherenkov, lumiere emise quand une particule traverse un milieu plus vite que la lumiere dans ce milieu.",
    1959: "En 1959, le prix recompense la decouverte de l'antiproton, preuve experimentale de l'antimatiere baryonique.",
    1960: "En 1960, le prix salue la chambre a bulles, detecteur qui photographie les trajectoires de particules.",
    1961: "En 1961, le prix distingue la structure des nucleons par diffusion d'electrons et l'absorption resonante des rayons gamma.",
    1962: "En 1962, le prix recompense les theories pionnieres de la matiere condensee, notamment l'helium liquide.",
    1963: "En 1963, le prix relie symetries fondamentales et structure en couches du noyau atomique.",
    1964: "En 1964, le prix consacre l'electronique quantique, base des masers et des lasers.",
    1965: "En 1965, le prix recompense l'electrodynamique quantique, theorie de precision des interactions entre lumiere et matiere.",
    1966: "En 1966, le prix salue les methodes optiques permettant d'etudier les resonances hertziennes des atomes.",
    1967: "En 1967, le prix distingue les reactions nucleaires qui expliquent la production d'energie dans les etoiles.",
    1968: "En 1968, le prix recompense la decouverte de nombreux etats de resonance en physique des particules.",
    1969: "En 1969, le prix consacre la classification des particules elementaires et de leurs interactions.",
    1970: "En 1970, le prix associe magnetohydrodynamique des plasmas et magnetisme de la matiere solide.",
    1971: "En 1971, le prix distingue l'holographie, methode qui enregistre l'amplitude et la phase de la lumiere.",
    1972: "En 1972, le prix consacre la theorie BCS de la supraconductivite.",
    1973: "En 1973, le prix recompense l'effet tunnel dans les semi-conducteurs et supraconducteurs, ainsi que l'effet Josephson.",
    1974: "En 1974, le prix distingue la radioastronomie, la synthese d'ouverture et la decouverte des pulsars.",
    1975: "En 1975, le prix relie mouvement collectif et mouvement individuel des particules dans le noyau atomique.",
    1976: "En 1976, le prix salue la decouverte d'une particule elementaire lourde, signe d'une nouvelle famille de quarks.",
    1977: "En 1977, le prix recompense la theorie de la structure electronique des systemes magnetiques et desordonnes.",
    1978: "En 1978, le prix distingue la physique des basses temperatures et la decouverte du rayonnement fossile cosmologique.",
    1979: "En 1979, le prix consacre l'unification electromagnetique et faible, qui predit notamment le courant neutre faible.",
    1980: "En 1980, le prix recompense la violation de symetries fondamentales dans la desintegration des mesons K neutres.",
    1981: "En 1981, le prix distingue la spectroscopie laser et la spectroscopie electronique de haute resolution.",
    1982: "En 1982, le prix consacre la theorie des phenomenes critiques pres des transitions de phase.",
    1983: "En 1983, le prix relie evolution des etoiles et reactions nucleaires responsables de la formation des elements.",
    1984: "En 1984, le prix recompense la decouverte des bosons W et Z, messagers de l'interaction faible.",
    1985: "En 1985, le prix distingue l'effet Hall quantique, ou la resistance devient quantifiee avec une precision remarquable.",
    1986: "En 1986, le prix salue le microscope electronique et le microscope a effet tunnel, deux outils pour voir la matiere autrement.",
    1987: "En 1987, le prix recompense la decouverte de supraconducteurs ceramiques a temperature critique elevee.",
    1988: "En 1988, le prix distingue la methode des faisceaux de neutrinos et la decouverte du neutrino muonique.",
    1989: "En 1989, le prix recompense les champs oscillants separes, les horloges atomiques et les pieges a ions.",
    1990: "En 1990, le prix salue la diffusion profondement inelastique, decisive pour etablir le modele des quarks.",
    1991: "En 1991, le prix distingue l'ordre dans la matiere complexe, des cristaux liquides aux polymeres.",
    1992: "En 1992, le prix recompense la chambre proportionnelle multifils, detecteur cle de la physique des particules.",
    1993: "En 1993, le prix consacre le pulsar binaire, laboratoire cosmique pour tester la gravitation.",
    1994: "En 1994, le prix distingue la spectroscopie neutronique et la diffraction des neutrons.",
    1995: "En 1995, le prix recompense la decouverte du lepton tau et la detection du neutrino.",
    1996: "En 1996, le prix salue la superfluidite de l'helium-3, fluide quantique aux proprietes etonnantes.",
    1997: "En 1997, le prix distingue le refroidissement et le piegeage d'atomes par laser.",
    1998: "En 1998, le prix consacre un fluide quantique dont les excitations portent des charges fractionnaires.",
    1999: "En 1999, le prix recompense la structure quantique des interactions electrofaibles.",
    2000: "En 2000, le prix relie heterostructures semi-conductrices et circuit integre, deux piliers de l'electronique moderne.",
    2001: "En 2001, le prix consacre la condensation de Bose-Einstein dans des gaz atomiques dilues.",
    2002: "En 2002, le prix distingue l'astrophysique des neutrinos cosmiques et des sources cosmiques de rayons X.",
    2003: "En 2003, le prix recompense les theories des supraconducteurs et des superfluides.",
    2004: "En 2004, le prix consacre la liberte asymptotique, propriete essentielle de l'interaction forte.",
    2005: "En 2005, le prix distingue la coherence optique quantique et les peignes de frequences optiques.",
    2006: "En 2006, le prix recompense la forme de corps noir et les anisotropies du rayonnement fossile cosmologique.",
    2007: "En 2007, le prix salue la magnetoresistance geante, qui permet de lire des donnees magnetiques avec une sensibilite nouvelle.",
    2008: "En 2008, le prix consacre la brisure spontanee de symetrie et l'origine de familles de quarks.",
    2009: "En 2009, le prix relie fibres optiques de communication et capteurs CCD, deux technologies majeures de l'information.",
    2010: "En 2010, le prix distingue le graphene, cristal de carbone epais d'un seul atome aux proprietes exceptionnelles.",
    2011: "En 2011, le prix recompense la decouverte de l'expansion acceleree de l'Univers par l'observation de supernovas lointaines.",
    2012: "En 2012, le prix consacre la mesure et la manipulation de systemes quantiques individuels.",
    2013: "En 2013, le prix distingue le mecanisme de Higgs, qui explique l'origine de la masse de particules elementaires.",
    2014: "En 2014, le prix recompense les diodes electroluminescentes bleues, qui rendent possibles les sources de lumiere blanche efficaces.",
    2015: "En 2015, le prix consacre les oscillations de neutrinos, preuve que ces particules ont une masse.",
    2016: "En 2016, le prix distingue les transitions de phase topologiques et les phases topologiques de la matiere.",
    2017: "En 2017, le prix recompense LIGO et la premiere observation directe des ondes gravitationnelles.",
    2018: "En 2018, le prix relie pinces optiques et impulsions laser ultracourtes, deux manieres de saisir ou sonder l'infiniment petit.",
    2019: "En 2019, le prix distingue la cosmologie physique et la decouverte d'une exoplanete autour d'une etoile semblable au Soleil.",
    2020: "En 2020, le prix consacre les trous noirs, de leur prediction relativiste a l'objet compact au centre de la Voie lactee.",
    2021: "En 2021, le prix relie modelisation du climat et physique des systemes desordonnes, ou fluctuations et hasard deviennent calculables.",
    2022: "En 2022, le prix recompense l'intrication quantique, les inegalites de Bell et les bases experimentales de l'information quantique.",
    2023: "En 2023, le prix distingue les impulsions attosecondes, assez breves pour suivre le mouvement des electrons dans la matiere.",
    2024: "En 2024, le prix recompense les idees physiques qui ont rendu possibles les reseaux de neurones artificiels modernes.",
    2025: "En 2025, le prix consacre l'effet tunnel quantique macroscopique et la quantification de l'energie dans un circuit electrique.",
}


def load_json(path: Path):
    with path.open() as handle:
        return json.load(handle)


def normalize_spaces(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def sentence_case(text: str) -> str:
    text = text.strip()
    if not text:
        return text
    return text[0].upper() + text[1:]


def french_join(items):
    items = [item for item in items if item]
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} et {items[1]}"
    return ", ".join(items[:-1]) + f" et {items[-1]}"


def translate_motivation(text: str) -> str:
    text = html.unescape(text or "")
    text = normalize_spaces(text)
    lowered = text.lower()

    for source, target in PHRASE_REPLACEMENTS.items():
        lowered = lowered.replace(source, target)

    lowered = lowered.replace("for his ", "ses ")
    lowered = lowered.replace("for her ", "ses ")
    lowered = lowered.replace("for their ", "leurs ")
    lowered = lowered.replace("for the ", "")
    lowered = lowered.replace("for ", "")

    lowered = lowered.replace(" and for ", " et ")
    lowered = lowered.replace(" and especially for ", ", en particulier ")
    lowered = lowered.replace(" and especially ", ", en particulier ")
    lowered = lowered.replace(" especially for ", " en particulier pour ")
    lowered = lowered.replace(" especially ", " en particulier ")
    lowered = lowered.replace(" which has enabled ", " qui a permis ")
    lowered = lowered.replace(" which have led to ", " qui ont conduit a ")
    lowered = lowered.replace(" which shows that ", " qui montre que ")
    lowered = lowered.replace(" through observations of ", " grace a l'observation de ")
    lowered = lowered.replace(" through the discovery of ", " grace a la decouverte de ")
    lowered = lowered.replace(" by observations of ", " grace a l'observation de ")
    lowered = lowered.replace(" by means of ", " par ")
    lowered = lowered.replace(" in the field of ", " dans le domaine de ")
    lowered = lowered.replace(" for the study of ", " pour l'etude de ")
    lowered = lowered.replace(" with artificial ", " avec des ")

    padded = f" {lowered} "
    for source, target in WORD_REPLACEMENTS.items():
        padded = padded.replace(source, target)
    lowered = normalize_spaces(padded)

    lowered = lowered.replace("theoretical discoveries", "des decouvertes theoriques")
    lowered = lowered.replace("ground-breaking experimental methods", "des methodes experimentales decisives")
    lowered = lowered.replace("groundbreaking experiments", "des experiences decisives")
    lowered = lowered.replace("groundbreaking achievements", "des avancees decisives")
    lowered = lowered.replace("pioneering contributions", "des contributions pionnieres")
    lowered = lowered.replace("pioneering investigations", "des recherches pionnieres")
    lowered = lowered.replace("foundational discoveries and inventions", "des decouvertes et inventions fondatrices")
    lowered = lowered.replace("contribution to the quantum theory of optical coherence", "sa contribution a la theorie quantique de la coherence optique")
    lowered = lowered.replace("contributions to the development of", "des contributions au developpement de")
    lowered = lowered.replace("development of methods to cool and trap atoms with laser light", "le developpement de methodes pour refroidir et pieger des atomes a l'aide de la lumiere laser")
    lowered = lowered.replace("development of neutron spectroscopy", "le developpement de la spectroscopie neutronique")
    lowered = lowered.replace("development of the neutron diffraction technique", "le developpement de la technique de diffraction des neutrons")
    lowered = lowered.replace("detection of the neutrino", "la detection du neutrino")
    lowered = lowered.replace("discovery of a new form of quantum fluid with fractionally charged excitations", "la decouverte d'une nouvelle forme de fluide quantique avec des excitations a charge fractionnaire")
    lowered = lowered.replace("elucidating the quantum structure of electroweak interactions in physics", "l'elucidation de la structure quantique des interactions electrofaibles")
    lowered = lowered.replace("developing semiconductor heterostructures used in high-speed- and opto-electronics", "le developpement d'heterostructures semi-conductrices utilisees en electronique rapide et en optoelectronique")
    lowered = lowered.replace("for his part in the invention of the integrated circuit", "sa contribution a l'invention du circuit integre")
    lowered = lowered.replace("achievement of bose-einstein condensation in dilute gases of alkali atoms, and early fundamental studies of the properties of the condensates", "la realisation de la condensation de Bose-Einstein dans des gaz dilues d'atomes alcalins, ainsi que les premieres etudes fondamentales des proprietes de ces condensats")
    lowered = lowered.replace("theoretical discovery of a mechanism that contributes to our understanding of the origin of mass of subatomic particles, and which recently was confirmed through the discovery of the predicted fundamental particle, by the atlas and cms experiments at cern's large hadron collider", "la decouverte theorique d'un mecanisme qui eclaire l'origine de la masse des particules subatomiques, confirmee ensuite par la mise en evidence de la particule predite dans les experiences ATLAS et CMS du Grand collisionneur de hadrons du CERN")
    lowered = lowered.replace("experiments with entangled photons, establishing the violation of bell inequalities and pioneering quantum information science", "des experiences sur des photons intriques, etablissant la violation des inegalites de Bell et ouvrant la voie a la science de l'information quantique")
    lowered = lowered.replace("discovery of the interplay of disorder and fluctuations in physical systems from atomic to planetary scales", "la decouverte du role conjoint du desordre et des fluctuations dans des systemes physiques allant de l'echelle atomique a l'echelle planetaire")

    lowered = lowered.strip(" .")
    return sentence_case(lowered)


def summary_from_prize(year: int, prize: dict) -> str:
    if year in SUMMARY_OVERRIDES:
        return SUMMARY_OVERRIDES[year]

    laureates = prize.get("laureates") or []
    motivations = []
    for laureate in laureates:
        motivation = laureate.get("motivation", {}).get("en")
        if motivation and motivation not in motivations:
            motivations.append(motivation)

    if not motivations:
        return NON_AWARDED_REASONS.get(year, "Le prix n'a pas ete attribue cette annee.")

    translated = [translate_motivation(motivation) for motivation in motivations]
    if translated:
        translated = [translated[0]] + [item[:1].lower() + item[1:] for item in translated[1:]]
    joined = french_join(translated)
    return f"En {year}, le prix recompense {joined[0].lower() + joined[1:] if joined else ''}."


def decode_wiki_title(laureate: dict) -> str | None:
    english = laureate.get("wikipedia", {}).get("english")
    if english:
        return urllib.parse.unquote(english.rsplit("/", 1)[-1]).replace("_", " ")
    slug = laureate.get("wikipedia", {}).get("slug")
    if slug:
        return urllib.parse.unquote(slug).replace("_", " ")
    return None


def fetch_wikipedia_descriptions(laureates: list[dict]) -> dict[str, str]:
    if WIKI_CACHE_PATH.exists():
        descriptions = load_json(WIKI_CACHE_PATH)
    else:
        descriptions = {}

    if os.environ.get("NO_WIKI_FETCH") == "1":
        return descriptions

    titles = []
    seen = set()
    for laureate in laureates:
        title = decode_wiki_title(laureate)
        if title and title not in seen and title not in descriptions:
            seen.add(title)
            titles.append(title)

    for index in range(0, len(titles), 1):
        batch = titles[index:index + 1]
        params = {
            "action": "query",
            "prop": "description",
            "titles": "|".join(batch),
            "format": "json",
            "formatversion": "2",
            "redirects": "1",
        }
        url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
        request = urllib.request.Request(url, headers={"User-Agent": "codex-infra/1.0"})
        payload = None
        for attempt in range(8):
            try:
                with urllib.request.urlopen(request, timeout=30) as response:
                    payload = json.load(response)
                break
            except urllib.error.HTTPError as error:
                if error.code != 429 or attempt == 7:
                    raise
                time.sleep(3.0 + attempt * 2.0)
        if payload is None:
            continue
        for page in payload.get("query", {}).get("pages", []):
            title = page.get("title")
            description = page.get("description")
            if title and description:
                descriptions[title] = description
        with WIKI_CACHE_PATH.open("w") as handle:
            json.dump(descriptions, handle, indent=2, ensure_ascii=False)
        time.sleep(1.25)

    return descriptions


def translate_description(description: str, gender: str) -> str:
    text = html.unescape(description or "")
    text = re.sub(r"\s*\([^)]*\)", "", text).strip()
    text = text.replace("Nobel laureate", "")
    text = text.replace("Nobel Prize winner", "")
    text = text.replace("nobel laureate", "")
    text = text.replace("nobel prize winner", "")
    text = text.replace("from the United States", "American")

    born_match = re.match(r"^([A-Za-z-]+)-born (.+)$", text)
    born_prefix = ""
    if born_match:
        demonym = born_match.group(1)
        country = ADJECTIVE_TO_COUNTRY_FR.get(demonym.rstrip("-"), demonym)
        born_prefix = f"{'nee' if gender == 'female' else 'ne'} en {country}, "
        text = born_match.group(2)

    text = text.replace(" and naturalized-", " and ")
    text = text.replace("naturalized-", "")

    for source, target in DESCRIPTION_PHRASES.items():
        text = re.sub(rf"\b{re.escape(source)}\b", target, text, flags=re.IGNORECASE)

    adjective_replacements = OrderedDict(
        [
            ("French", "francais"),
            ("German", "allemand"),
            ("British", "britannique"),
            ("American", "americain"),
            ("Dutch", "neerlandais"),
            ("Swedish", "suedois"),
            ("Swiss", "suisse"),
            ("Hungarian", "hongrois"),
            ("Austrian", "autrichien"),
            ("Italian", "italien"),
            ("Polish", "polonais"),
            ("Belgian", "belge"),
            ("Danish", "danois"),
            ("Norwegian", "norvegien"),
            ("Finnish", "finlandais"),
            ("Spanish", "espagnol"),
            ("Irish", "irlandais"),
            ("Canadian", "canadien"),
            ("Australian", "australien"),
            ("New Zealand", "neo-zelandais"),
            ("Japanese", "japonais"),
            ("Chinese", "chinois"),
            ("Taiwanese", "taiwanais"),
            ("Indian", "indien"),
            ("Pakistani", "pakistanais"),
            ("Israeli", "israelien"),
            ("Russian", "russe"),
            ("Ukrainian", "ukrainien"),
            ("Romanian", "roumain"),
            ("Argentine", "argentin"),
            ("South African", "sud-africain"),
            ("Mexican", "mexicain"),
            ("Egyptian", "egyptien"),
            ("Brazilian", "bresilien"),
            ("Portuguese", "portugais"),
            ("Greek", "grec"),
            ("Czech", "tcheque"),
            ("Slovak", "slovaque"),
            ("Serbian", "serbe"),
            ("Croatian", "croate"),
            ("Slovenian", "slovene"),
            ("Bosnian", "bosnien"),
            ("Scottish", "ecossais"),
            ("English", "anglais"),
        ]
    )
    for source, target in adjective_replacements.items():
        text = re.sub(rf"\b{re.escape(source)}\b", target, text)

    text = text.lower()
    text = text.replace(" and ", " et ")
    text = text.replace("-", "-")
    text = normalize_spaces(text)

    if gender == "female":
        text = re.sub(r"\bphysicien\b", "physicienne", text)
        text = re.sub(r"\btheoricien\b", "theoricienne", text)
        text = re.sub(r"\bexperimental\b", "experimentale", text)
        text = re.sub(r"\bchimiste\b", "chimiste", text)
        text = re.sub(r"\bprofesseur\b", "professeure", text)
        text = re.sub(r"\binventeur\b", "inventrice", text)
        text = re.sub(r"\buniversitaire\b", "universitaire", text)
        text = re.sub(r"\bfrancais\b", "francaise", text)
        text = re.sub(r"\bamericain\b", "americaine", text)
        text = re.sub(r"\ballemand\b", "allemande", text)
        text = re.sub(r"\bautrichien\b", "autrichienne", text)
        text = re.sub(r"\bhongrois\b", "hongroise", text)
        text = re.sub(r"\bitalien\b", "italienne", text)
        text = re.sub(r"\bjaponais\b", "japonaise", text)
        text = re.sub(r"\bpolonais\b", "polonaise", text)
        text = re.sub(r"\bcanadien\b", "canadienne", text)
        text = re.sub(r"\baustralien\b", "australienne", text)
        text = re.sub(r"\bsuedois\b", "suedoise", text)
        text = re.sub(r"\bneerlandais\b", "neerlandaise", text)

    return f"{born_prefix}{text}".strip(", ")


def descriptor_for_laureate(laureate: dict, wiki_descriptions: dict[str, str]) -> str:
    laureate_id = laureate.get("id")
    if laureate_id in DESCRIPTOR_OVERRIDES:
        return DESCRIPTOR_OVERRIDES[laureate_id]

    title = decode_wiki_title(laureate)
    description = ""
    if title:
        description = wiki_descriptions.get(title, "")
        if not description:
            description = wiki_descriptions.get(title.replace("’", "'"), "")
        if not description:
            description = wiki_descriptions.get(title.replace("'", "’"), "")
    if description:
        return translate_description(description, laureate.get("gender", "male"))

    birth_country = laureate.get("birth", {}).get("place", {}).get("countryNow", {}).get("en")
    affiliation_country = None
    for prize in laureate.get("nobelPrizes", []):
        affiliations = prize.get("affiliations") or []
        if affiliations:
            affiliation_country = affiliations[0].get("countryNow", {}).get("en") or affiliations[0].get("country", {}).get("en")
            if affiliation_country:
                break

    fragments = []
    if birth_country:
        fragments.append(f"{'nee' if laureate.get('gender') == 'female' else 'ne'} en {COUNTRY_TO_FR.get(birth_country, birth_country)}")
    if affiliation_country:
        fragments.append(f"affilie a {COUNTRY_TO_FR.get(affiliation_country, affiliation_country)}")
    if fragments:
        return ", ".join(fragments)
    return "physicien"


def build_dataset():
    prizes = load_json(PRIZES_PATH)["nobelPrizes"]
    laureates = load_json(LAUREATES_PATH)["laureates"]
    laureates_by_id = {entry["id"]: entry for entry in laureates}
    wiki_descriptions = fetch_wikipedia_descriptions(laureates)

    years = []
    for prize in prizes:
        year = int(prize["awardYear"])
        awarded = bool(prize.get("laureates"))
        year_entry = {
            "year": year,
            "awarded": awarded,
            "title": TITLE_OVERRIDES.get(year, f"Nobel de physique {year}"),
            "summary": summary_from_prize(year, prize),
            "summaryOfficialEn": (prize.get("topMotivation", {}).get("en") or ""),
            "learnUrl": f"https://www.nobelprize.org/prizes/physics/{year}/summary/",
            "reason": NON_AWARDED_REASONS.get(year, "") if not awarded else "",
            "laureates": [],
        }

        unique_motivations = []
        for laureate in prize.get("laureates", []):
            motivation = laureate.get("motivation", {}).get("en", "")
            if motivation and motivation not in unique_motivations:
                unique_motivations.append(motivation)
            laureate_record = laureates_by_id.get(laureate["id"], {})
            year_entry["laureates"].append(
                {
                    "id": laureate["id"],
                    "name": laureate.get("fullName", {}).get("en") or laureate.get("knownName", {}).get("en"),
                    "descriptor": descriptor_for_laureate(laureate_record, wiki_descriptions),
                    "motivation": motivation,
                    "portion": laureate.get("portion", ""),
                }
            )

        if unique_motivations:
            year_entry["summaryOfficialEn"] = " ".join(unique_motivations)

        years.append(year_entry)

    payload = {
        "updatedFrom": "api.nobelprize.org 2.1 + Wikipedia descriptions",
        "category": "physics",
        "years": years,
    }
    with OUTPUT_PATH.open("w") as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


if __name__ == "__main__":
    build_dataset()
