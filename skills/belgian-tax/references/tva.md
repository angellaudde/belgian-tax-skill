# TVA — Taxe sur la Valeur Ajoutée

Référence détaillée pour les questions TVA belges. Charger ce fichier quand l'utilisateur pose une question TVA spécifique. **Toujours valider les seuils et taux par recherche web** — ils évoluent.

## Table des matières
1. [Taux et régimes](#taux-et-régimes)
2. [Identification et assujettissement](#identification)
3. [Déclarations et obligations périodiques](#déclarations)
4. [Règles de territorialité — l'arbre de décision](#territorialité)
5. [OSS / IOSS](#oss-ioss)
6. [Mentions obligatoires sur facture](#facture)
7. [Facturation électronique Peppol (obligatoire B2B BE)](#peppol)
8. [Pièges fréquents](#pièges)

---

## Taux et régimes <a name="taux-et-régimes"></a>

**Taux standards belges** (à confirmer pour l'année en cours) :

| Taux | Application |
|---|---|
| 21% | Taux normal — par défaut, inclut tous les services numériques |
| 12% | Restauration (hors boissons), certains logements sociaux, charbon |
| 6% | Alimentation, livres, médicaments, transport de personnes, travaux immobiliers logement >10 ans, énergie domestique (sous conditions, périodes ciblées) |
| 0% | Exportations hors UE, livraisons intracom B2B, certaines publications |

**Régimes spéciaux** :
- **Franchise** (petite entreprise) — réformé en profondeur au 1er janvier 2025 :
  - **Seuil national BE** : CA annuel < 25 000 € HTVA → pas de TVA facturée, pas de droit à déduction. Optionnel.
  - **Listing clients annuel obligatoire** depuis 2025 — **même en cas de néant** (premier listing à déposer pour le 31 mars 2026 portant sur 2025)
  - **Tolérance 10% supprimée** : dépassement ≤ 10% → bascule régime normal au 1er janvier suivant ; dépassement > 10% → bascule immédiate à partir de l'opération qui fait dépasser
  - **Régime SME inter-EM** : depuis 2025, une entreprise belge peut appliquer la franchise dans d'autres États membres UE sous double seuil (seuil national de l'EM concerné + seuil européen global de 100 000 € de CA cumulé UE)
  - Une notification préalable et un suffixe "EX" sur le n° TVA belge (`BE0XXX.XXX.XXX EX`) sont requis pour le régime inter-EM
  - Cas réciproque : entreprises d'autres EM peuvent appliquer la franchise BE sous les mêmes conditions
  - **Période de carence** d'1 année civile avant de pouvoir réintégrer le régime franchise après en être sorti
  - **Exclusions sectorielles** : travaux immobiliers, horeca avec caisse enregistreuse, marchands de matériaux de récupération
- **Régime forfaitaire** : pour quelques secteurs (boulangers, cafetiers, coiffeurs…) — voie d'extinction
- **Unité TVA** : groupe de sociétés liées = un seul assujetti
- **Marge** : antiquaires, voitures d'occasion (régime modifié 2025 : plus de marge sur biens importés/achetés à taux réduit)

---

## Identification et assujettissement <a name="identification"></a>

**Demande de numéro TVA** : via guichet d'entreprises (Liantis, Acerta, Securex, Xerius, Partena…) ou directement au SPF Finances. Délai ~1-2 semaines. Coûte ~90 € via guichet.

**Format numéro TVA belge** : `BE0123.456.789` (10 chiffres après BE). Identique au numéro d'entreprise BCE.

**Vérification numéro client UE** : `https://ec.europa.eu/taxation_customs/vies/` — **vérifier systématiquement** avant d'émettre une facture B2B intracom avec autoliquidation. Garder une preuve de la vérification (capture/PDF).

---

## Déclarations et obligations périodiques <a name="déclarations"></a>

**Dates depuis la réforme "Nouvelle chaîne TVA" (1er janvier 2025)** : les déclarants **trimestriels** ont gagné 5 jours (passage du 20 au 25 du mois suivant). Les déclarants **mensuels** conservent l'échéance au 20.

| Document | Déclarants | Échéance |
|---|---|---|
| **Déclaration TVA périodique** | Mensuel | **20 du mois suivant** (inchangé) |
| **Déclaration TVA périodique** | Trimestriel | **25 du mois suivant** le trimestre (réforme 2025) |
| **Paiement TVA** | Mensuel | 20 du mois suivant (inchangé, report jour ouvrable possible) |
| **Paiement TVA** | Trimestriel | **25 du mois suivant** le trimestre (réforme 2025, report jour ouvrable possible) |
| **Relevé intracommunautaire** | Mensuel (si livraisons biens > 50k€ sur un trimestre) | **20 du mois suivant** (inchangé) |
| **Relevé intracommunautaire** | Trimestriel | **25 du mois suivant** le trimestre (réforme 2025) |
| **Listing clients assujettis BE** | Annuel | **31 mars** de l'année suivante (concerne aussi les franchisés, même en cas de néant depuis 2025) |
| **Déclaration OSS** | Trimestrielle | Fin du mois suivant le trimestre |

⚠️ **Pas de report automatique** pour les déclarants **trimestriels** si l'échéance tombe un week-end ou jour férié (réforme 2025) — le contribuable doit déposer la veille. Les déclarants mensuels conservent le report au jour ouvrable suivant.

⚠️ Tolérance jusqu'au 1er octobre 2025 (période transitoire) : aucune pénalité si la déclaration est déposée dans les 10 jours de la date limite. **Depuis le 1er octobre 2025** : tolérance supprimée, sanctions immédiates.

**Plateforme** : Intervat (`https://eservices.minfin.fgov.be/intervat/`). Login avec eID, itsme, ou token.

**Si pas d'activité** : déclaration "nihil" toujours obligatoire — sinon amendes automatiques.

---

## Règles de territorialité — l'arbre de décision <a name="territorialité"></a>

**Question 1 : Bien ou service ?**

Pour un SaaS / service numérique → **service** (et plus précisément, service fourni par voie électronique au sens art. 18 §1 CTVA).

**Question 2 : B2B ou B2C ?**
- Le client fournit un numéro TVA valide UE → B2B
- Pas de numéro TVA (ou hors UE sans équivalent) → B2C par défaut

**Question 3 : Localisation du client ?**

### Service B2B
| Client | Règle | TVA facturée |
|---|---|---|
| BE | Lieu = BE | 21% BE |
| UE (autre EM) | Lieu = pays client, **autoliquidation** | 0% — mention "Autoliquidation" |
| Hors UE | Lieu = pays client (généralement) | 0% — hors champ |

### Service B2C
| Client | Type service | Règle | TVA facturée |
|---|---|---|---|
| BE | Tout | Lieu = BE | 21% BE |
| UE | Service numérique (SaaS, e-book, streaming, e-learning automatisé…) | Lieu = pays du client (sauf petit seuil) | Taux du pays client via OSS |
| UE | Service "classique" (consulting, formation présentielle…) | Règle générale = lieu prestataire | 21% BE |
| Hors UE | Service numérique | Lieu = pays consommateur | Hors champ TVA belge — vérifier obligations locales |

**Seuil OSS B2C UE** : 10 000 € HTVA cumulés de ventes intra-UE (services numériques + ventes à distance de biens). En dessous, on peut continuer à facturer la TVA belge. Au-dessus, OSS devient obligatoire dès le franchissement.

---

## OSS / IOSS <a name="oss-ioss"></a>

**OSS (One-Stop Shop)** : guichet unique pour déclarer la TVA due dans tous les pays UE où on a vendu à des particuliers. Évite de devoir s'immatriculer dans chaque pays.

- Inscription via Intervat (régime "Union")
- Déclaration trimestrielle séparée de la déclaration TVA classique
- Paiement en EUR au SPF Finances qui répartit aux autres pays
- Taux applicable : celui du pays de consommation

**IOSS (Import OSS)** : pour les ventes de biens importés (valeur ≤ 150€) à des particuliers UE. Peu probable pour un SaaS.

**Calcul du taux par pays** : utiliser la base de référence Commission UE (`taxation-customs.ec.europa.eu/taxation/vat/vat-rates`) ou un service comme `taxamo.com` / `quaderno.io` / `stripe tax` pour automatisation.

---

## Mentions obligatoires sur facture <a name="facture"></a>

Toute facture belge doit contenir (art. 5 AR n°1) :

1. Date d'émission + numéro séquentiel
2. Identité complète du fournisseur (nom, adresse, n° TVA)
3. Identité complète du client (n° TVA pour B2B)
4. Date de l'opération si différente de la date de facture
5. Description claire du bien/service avec quantité
6. Base d'imposition par taux + taux + montant TVA
7. Mention spécifique selon le régime :
   - Autoliquidation intracom : `"Autoliquidation - Article 21, §2 du Code TVA"`
   - Hors UE : `"Service localisé hors UE - Hors champ TVA belge"`
   - Franchise : `"Régime particulier de franchise des petites entreprises"`
   - OSS : pas de mention obligatoire mais facture facultative en B2C

**Délai d'émission** : 15e jour du mois suivant le fait générateur.

**Conservation** : 10 ans (factures émises et reçues).

---

## Facturation électronique Peppol — obligatoire B2B BE <a name="peppol"></a>

**En vigueur depuis le 1er janvier 2026.** Base légale : loi du 06/02/2024 (insertion art. 53 §2bis CTVA), AR du 08/07/2025 (modalités).

### Qui est concerné

**Obligatoire pour** :
- Tous les assujettis TVA établis en Belgique (sociétés, indépendants principaux et complémentaires, ASBL, professions libérales)
- **Y compris les bénéficiaires de la franchise** (CA < 25 000 €)
- Toutes les opérations B2B nationales (fournisseur BE → client BE assujetti TVA)

**Pas obligatoire** :
- Factures à des particuliers (B2C) → PDF/papier reste autorisé
- Opérations exonérées art. 44 CTVA (médical thérapeutique, enseignement, certaines opérations socio-culturelles et financières)
- Factures transfrontalières (intra-UE et hors UE) → Peppol possible si le client est connecté, mais non imposé
- Assujettis non établis en Belgique sans établissement stable

**Obligation de réception même pour les exemptés** : tout assujetti TVA doit pouvoir **recevoir** des factures Peppol de ses fournisseurs B2B, même s'il ne facture qu'à des particuliers ou s'il est sous régime art. 44.

### Format technique

- Format : **Peppol BIS Billing 3.0** (norme européenne EN 16931)
- Transmission : réseau **Peppol** (canal standard)
- Identifiant Peppol = numéro BCE/KBO (BE0XXX.XXX.XXX)
- Accès via un "Access Point" certifié, généralement intégré aux logiciels de facturation/comptabilité
- Une facture PDF par e-mail **n'est plus une e-facture** au sens légal

**Dérogation possible** vers un autre format/canal uniquement par **accord bilatéral documenté** entre les deux parties, sous réserve de respecter la norme EN 16931.

### Logiciels et solutions

Liste officielle des solutions agréées : https://bosa.belgium.be/fr/BPA

Solutions courantes pour indépendants et petites structures :
- **Accountable** (version gratuite avec Peppol)
- **Billit**
- **Horus**, **Yuki**, **Exact**, **WinBooks**, **Odoo**, **Sage** (intègrent Peppol)
- Les principales banques (KBC, BNP Paribas Fortis, ING, Belfius) proposent des solutions intégrées

### Sanctions

Amendes administratives :
- **1ère infraction : 1 500 €**
- **2ème infraction : 3 000 €**
- **3ème infraction et suivantes : 5 000 €** chacune

Période de tolérance **janvier-mars 2026** : **NON automatique**. Elle ne s'applique **que** sur démonstration positive et documentée des deux conditions cumulatives suivantes :
- **Preuve d'efforts raisonnables et en temps utile** (au moins quelques mois avant le 1/1/2026) pour se conformer : commandes de logiciel, échanges avec le comptable, attestations d'éditeur, etc.
- **Problème indépendant de la volonté** : fournisseur de logiciel en retard de livraison documenté, erreur technique tierce non maîtrisable, etc.

**L'oubli pur et simple ou la procrastination ne tombent pas dans la tolérance.** Source : `https://efacture.belgium.be/fr/news/periode-de-tolerance-pendant-les-trois-premiers-mois-de-2026`.

### Incentives fiscaux

- **Déduction pour investissement digital majorée à 20%** (depuis 1/1/2025) — pour les PME et indépendants investissant dans des logiciels ou équipements numériques
- **Déduction 120%** des coûts de logiciel/abonnement/formation pour les revenus 2024-2027 (= si tu paies 100 €, tu déduis 120 € de tes impôts)

### Workflow type pour un nouveau démarrage

1. **Choisir un logiciel** compatible Peppol (vérifier sur bosa.belgium.be)
2. **Inscription Peppol automatique** lors de l'activation du logiciel (ID = n° BCE)
3. **Tester** avec 2-3 clients/fournisseurs pilotes
4. **Activer** la réception Peppol — même si on facture uniquement B2C
5. **Communiquer** aux clients B2B qu'on émet désormais en Peppol

### Cas pratique — client B2B BE non encore Peppol

Scénario fréquent : tu envoies une facture Peppol mais ton client n'a pas encore activé sa boîte Peppol.

- C'est ton client qui est en tort (obligation de réception)
- Pour ne pas bloquer ton paiement : tu peux temporairement envoyer un PDF en parallèle
- L'informer par e-mail qu'il doit activer Peppol
- Documenter ton effort pour démontrer ta conformité

### Cas pratique — facturation cross-border

Pour un SaaS qui facture B2B France :
- Pas d'obligation Peppol belge
- Mais si le client français est connecté Peppol (cas fréquent), Peppol simplifie l'échange
- Continuer à appliquer les règles classiques (autoliquidation art. 21 §2 CTVA, mention obligatoire, grille 44, listing intracom)

⚠️ **Veille** : un système d'e-reporting en temps quasi réel (transmission automatique des données au SPF Finances) doit suivre en 2028 dans le cadre de l'initiative européenne ViDA. Peppol est la première étape.

---

## Pièges fréquents <a name="pièges"></a>

1. **Numéro TVA client invalide** : si le VIES dit "invalide" et qu'on autoliquide quand même → l'administration peut refacturer la TVA belge. Vérifier et garder la preuve.
2. **Mélange B2B/B2C dans la même facture** : impossible — il faut deux factures séparées.
3. **Oubli du listing intracom** : amende automatique. Même si zéro à déclarer, déposer le listing.
4. **OSS oublié alors qu'on dépasse 10k€** : régularisation lourde, intérêts de retard.
5. **Frais de représentation** : déduction TVA limitée à 50% (et seulement si vraiment professionnel).
6. **Voiture de société** : TVA déductible plafonnée à 50% (et limitée par l'usage privé).
7. **Forfait domicile / bureau à domicile** : règle complexe, dépendance entre IPP, ATN dirigeant et déductibilité TVA. À documenter.
8. **Acomptes** : la TVA est due à l'encaissement de l'acompte, pas à la livraison.
9. **Facture en devise étrangère** : montant TVA doit aussi être indiqué en EUR (taux BCE du jour de la facture ou date du fait générateur).
10. **Avoir / note de crédit** : doit référencer la facture initiale et porter un numéro séquentiel propre.

---

## Liens utiles

- Intervat : https://eservices.minfin.fgov.be/intervat/
- VIES : https://ec.europa.eu/taxation_customs/vies/
- SPF Finances TVA : https://finances.belgium.be/fr/entreprises/tva
- Commentaire administratif TVA (Fisconetplus) : https://eservices.minfin.fgov.be/myminfin-web/pages/fisconet
