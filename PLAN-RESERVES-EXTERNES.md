# Plan de levée des réserves externes (phase 2)

Établi le 30 novembre 2026 sur `main` 3552209 (artefact v286). Document de préparation uniquement : il ne modifie aucun mécanisme, ne clôt aucune réserve et ne lance pas la phase 3. Chaque levée reste une **décision de Max** (règle de `RESERVES.md`).

## 0. État vérifié avant rédaction

| Contrôle | Résultat |
|---|---|
| `main` | 3552209, descendant attendu ; aucun commit plus récent |
| Déploiement GitHub Pages de 3552209 | run n°148 « pages build and deployment » : **succès** (30/11, 00:30 UTC). Le site lui-même n'a pas été lu : `github.io` est bloqué depuis le conteneur |
| `sw.js` | `V = sobremesa-1795991714` |
| `python3 build_pwa.py --check` | `index.html` et rangs précalculés à jour |
| Empreintes de référence | `index.html` sha256 `7df011dacd3b65b6…4ef5ff` ; `sw.js` sha256 `d0479444105a3720…6a39` |
| Dépôt | **public** (donc GitHub Actions gratuit, y compris macOS) |
| Navigateurs dans le conteneur | Chromium seul ; le CDN de Playwright (WebKit, Firefox) est injoignable d'ici |

## 1. Vue d'ensemble classée par priorité

| Prio | Élément | Statut | Qui / où | Durée | Bloque la clôture de phase 2 ? |
|---|---|---|---|---|---|
| P0 | A. Site publié et service worker après 3552209 | Non vérifié | Claude in Chrome (PC de Max) | 15 min | **Oui** |
| P0 | B. Test physique Android (Chrome + APK) | Non fait | Max, téléphone | 30 min | **Oui** |
| P0 | C. Test physique iPhone (Safari) | Non fait | Max ou un proche avec iPhone | 30 min | **Oui** si un iPhone est accessible ; sinon réserve maintenue et écrite |
| P0 | D. Réserve n°15 (2 phrases galiciennes) | Ouverte | Relecteur galicien | 10 min | **Oui** (réserve ouverte) ; levée possible aussi par décision explicite de Max de garder l'option 1 |
| P1 | E. Traductions EN/DE/IT/PT : échantillon prioritaire | Non relu | 1 relecteur par langue | 1 h par langue | **Oui pour l'échantillon** ; l'exhaustif est facultatif |
| P1 | F. Exemples des exercices intégrés (`qa/integres_*.md`) | Non relu | Natifs es, ca, va, gl, eu | 1 à 2 h par langue | Recommandé ; peut passer en réserve documentée |
| P1 | G. Firefox et Safari bureau : contrôle de fumée | Non fait | Manuel sur le PC de Max, ou automatisé (§3) | 20 min manuel | **Oui pour Firefox bureau** (aucune reconnaissance vocale : repli à vérifier) |
| P1 | H. Accessibilité : lecteur d'écran réel | Non fait | TalkBack pendant B, NVDA sur le PC | 20 min | Recommandé |
| P2 | I. Contraste toro | Mesuré ce jour : conforme AA | — | — | Non (levée proposée) |
| P2 | J. Logo non activable au clavier | Constaté | Décision de Max | — | Non |
| P3 | K. Poids de la compréhension écrite | Décision pédagogique | Max | — | Non |
| P3 | L. Lot 4 animations | Facultatif, non commencé | Max | — | Non (abandon ou report recommandé) |
| P3 | M. Automatisation multi-navigateurs en CI | Proposition | Accord de Max (ajoute un workflow) | ½ journée | Non |

Ordre conseillé : A (préalable à tout test sur appareil, pour tester la bonne version), puis B et C le même jour, G et H dans la foulée sur le PC ; D, E, F en parallèle dès que les relecteurs sont trouvés ; K, L, J en une seule séance de décision.

## 2. Procédures obligatoires (P0, P1)

### A. Site publié et service worker (après chaque publication)

Dépendance : Claude in Chrome connecté au Chrome de Max (déjà utilisé le 28/11). Aucun compte supplémentaire.

1. GitHub : le dernier run « pages build and deployment » de `main` porte le sha publié et finit en succès (vérifiable aussi depuis le cloud, via l'API GitHub).
2. Ouvrir `https://maxxrqs.github.io/sobremesa1/`, attendre le chargement, puis exécuter dans la console :

```js
(async()=>{const h=async u=>{const b=await (await fetch(u,{cache:"no-store"})).arrayBuffer();return [...new Uint8Array(await crypto.subtle.digest("SHA-256",b))].map(x=>x.toString(16).padStart(2,"0")).join("")};
const sw=await (await fetch("sw.js",{cache:"no-store"})).text(),r=await navigator.serviceWorker.getRegistration();
return {V:(sw.match(/V="([^"]+)"/)||[])[1],actif:r&&r.active&&r.active.scriptURL,controle:!!navigator.serviceWorker.controller,
caches:(await caches.keys()).filter(k=>k.startsWith("sobremesa-")),index:await h("index.html"),sw:await h("sw.js")}})()
```

3. Attendu : `V` = valeur de `sw.js` sur `main` ; `actif` se termine par `sw.js` ; `controle: true` (après un rechargement) ; **une seule** entrée `sobremesa-…`, égale à `V` ; `index` et `sw` égaux aux sha256 calculés localement (`sha256sum index.html sw.js`).
4. Hors ligne : DevTools > Réseau > « Hors connexion », recharger : l'accueil s'affiche, une leçon déjà vue se lance.
5. Mise à jour : si un onglet ouvert avant la publication reste sur l'ancienne version, revenir sur l'onglet (l'appli appelle `update()` au retour de visibilité) puis recharger : `V` doit changer.

Preuve attendue : le JSON de l'étape 2, une capture hors ligne, et la ligne « site publié vérifié le … » dans le bilan. Écart d'empreinte = la publication n'est pas celle de `main` (cache Pages ou CDN) : réessayer après 10 min, puis signaler.

### B et C. Test physique court, Android et iPhone (≈ 30 min par appareil)

Préalable : A validé (pour savoir quelle version est testée). Noter : modèle, version du système, navigateur et version, `V` affichée par le snippet (ou date et heure du test).

| # | Étape | Attendu | Preuve |
|---|---|---|---|
| 1 | Ouvrir le site dans Chrome (Android) ou Safari (iPhone), réseau actif | Accueil sans erreur, polices correctes | Capture |
| 2 | Installer : Android « Installer l'application » ; iPhone Partager > « Sur l'écran d'accueil » | Icône Sobremesa ; ouverture en plein écran, sans barre d'adresse | Capture de l'icône et de l'appli ouverte |
| 3 | Depuis l'icône : choisir une langue et faire une leçon complète (avec un exercice d'écoute) | Voix enregistrée (pas robotique) pour un mot A1 castillan ; son présent (mode silencieux désactivé) | Note « voix humaine oui/non » |
| 4 | Outils : changer de voix (galicien, catalan ou valencien), écouter un mot | Nouvelle voix entendue | Note |
| 5 | Exercice oral : autoriser le micro, prononcer la réponse | Demande d'autorisation, transcription, correction | Capture du résultat |
| 6 | Refuser le micro une fois (réglages du site), relancer un exercice oral | Message clair, saisie écrite proposée, pas de blocage | Capture |
| 7 | Mode avion, fermer l'appli, la rouvrir depuis l'icône | Accueil affiché ; une leçon déjà faite se rejoue ; mots déjà écoutés audibles (les autres : voix de secours ou silence signalé) | Captures, liste de ce qui ne marche pas hors ligne |
| 8 | Toujours hors ligne : ouvrir la conversation IA | Message d'erreur compréhensible, saisie de nouveau disponible | Capture |
| 9 | Interruption : au milieu d'une leçon, recevoir un appel (ou passer à une autre appli 2 min, verrouiller l'écran) puis revenir | Même question ou reprise propre ; audio et micro de nouveau fonctionnels ; XP non perdue | Note |
| 10 | Tuer l'appli (balayage), la rouvrir | Progression, série et XP conservées | Capture du profil avant/après |
| 11 | Réseau rétabli, recharger | Pas de bandeau de conflit, progression identique | Note |
| 12 | Android seulement : installer l'APK (branche `android`) et refaire 3, 5 et 8 | Même comportement, pas de barre d'adresse (Digital Asset Links) | Capture |
| 13 | Pendant le test : TalkBack (Android) ou VoiceOver (iPhone), 5 min sur une question | Énoncé, options et retour « correct/incorrect » lus | Note (voir H) |

Points connus à surveiller : sur iPhone, le son peut être coupé par le bouton silencieux et l'`AudioContext` rester « interrupted » après un appel (modèle reproduit par `tests/ios.py`, jamais sur Safari réel) ; la reconnaissance vocale de Safari dépend de Siri/dictée activée ; les clips audio sont servis par requêtes `Range`, que le service worker laisse au réseau : un mot jamais écouté ne sera pas disponible hors ligne (comportement attendu, à confirmer).

Preuve attendue : grille remplie (un tableau par appareil) + captures, déposées dans `/mnt/project-files/tests-appareils/<date>/`. Réussite = étapes 1 à 11 sans blocage ; un écart non bloquant devient une réserve écrite.

### D. Réserve n°15 (galicien)

Fiche de relecture à transmettre telle quelle (aucune modification du texte de l'appli avant réponse) :

| Phrase actuelle | Question au relecteur | Options |
|---|---|---|
| « Gustaríame que estiveses alí. » | Naturelle et normative (norme RAG) ? | 1 garder ; 3 « Gustárame que estiveses alí. » ; autre (préciser) |
| « De sabelo antes, actuariamos doutro xeito. » | Le pospretérito pour l'irréel du passé est-il correct ici ? | 1 garder ; 2 « …actuaramos doutro xeito. » ; autre |

Demander aussi : niveau CECR où la phrase paraît juste, et si le relecteur est locuteur natif, enseignant ou traducteur. Preuve : réponse écrite (message ou courriel) archivée. Si une phrase change : suivre la fiche n°15 de `RESERVES.md` (régénération des 3 voix galiciennes, `?v=`, `tests/audio_cover_full.py`, `tests/reserves.py`).

### E. Traductions EN/DE/IT/PT (grille de relecture)

Volume : environ 20 250 entrées par langue dans `tr/*.json`. Une relecture exhaustive n'est pas réaliste ; l'échantillon prioritaire est obligatoire, le reste facultatif.

Échantillon obligatoire, par langue (≈ 150 entrées, 1 h) :
1. **Interface** visible à chaque séance (menus, boutons, barre du bas, messages d'erreur, micro, hors ligne) : toutes.
2. **Consignes d'exercices** (« Complète », « Traduis », dialogues `XD`) : toutes.
3. **Options traduites au lot C2** : 30 tirées au hasard.
4. **Explications de grammaire et gloses** (`XC`, `XE`, `RW`) : 50 au hasard, dont 10 gloses courtes, car elles sont traduites sans contexte (ex. constaté : « faire mot » → *to make a word*).
5. **Questions de lecture** (`RT`) et phrases (`RP`) : 20 au hasard.

Tirage reproductible (graine fixe, à lancer dans le dépôt) :
`python3 -c "import json,random,csv,sys;d=json.load(open('tr/en.json'));random.seed(30);w=csv.writer(sys.stdout);[w.writerow([k,d[k],'','','']) for k in random.sample(sorted(d),70)]" > relecture_en.csv`

Grille par entrée (colonnes du CSV) : `français` · `traduction` · **verdict** (OK / mineur / faux sens / à reformuler) · **proposition** · **remarque**. Critères : sens exact, registre adapté à un apprenant (tutoiement ou équivalent cohérent), terminologie grammaticale usuelle de la langue, longueur compatible avec l'écran (une entrée trop longue casse une tuile à 320 px), aucun texte en langue étudiée traduit par erreur.

Piège à signaler aux relecteurs : les questions « faux amis du français » perdent leur sens hors interface française (connu, non corrigé).

Seuil de levée proposé : moins de 2 % de faux sens dans l'échantillon et aucun dans l'interface et les consignes. Au-delà : correction par lot (hors de ce plan) puis nouvel échantillon.

### F. Exemples des exercices intégrés

Fichiers prêts : `qa/integres_es.md`, `_ca`, `_va`, `_gl`, `_eu` (888 lignes au total, rangés par niveau). Consigne déjà en tête de chaque fichier : phrases naturelles, formes correctes, consignes cohérentes, aucune réponse ambiguë. Ajouter pour le relecteur : marquer chaque ligne `OK`, `corriger : …` ou `ambigu : …`, et vérifier que les **étiquettes** (mots proposés) n'admettent qu'une seule bonne réponse. Les fichiers `qa/situations_*.md` peuvent suivre le même circuit (facultatif). Preuve : fichiers annotés renvoyés.

### G. Firefox et Safari bureau (contrôle de fumée)

Manuel, sur le PC de Max (gratuit) : Firefox à jour, parcours A étapes 2 à 4, puis une leçon et un exercice oral. Attendu sur Firefox : **pas** de reconnaissance vocale, l'appli doit afficher « Reconnaissance vocale indisponible sur ce navigateur : écris ta réponse. » et proposer la saisie ; audio, sauvegarde, hors ligne et installation (Firefox Android seulement) fonctionnels. Safari bureau exige un Mac : à défaut, Playwright WebKit (§3) couvre le moteur, pas Safari.

### H. Lecteur d'écran réel

- TalkBack (Android) ou VoiceOver (iPhone) pendant B/C, étape 13.
- NVDA (gratuit) sur le PC avec Chrome : 1 leçon au clavier seul. Attendu : focus visible et déplacé sur chaque nouvelle question, retour de réponse annoncé (`role=status`), erreurs annoncées (`role=alert`), champs nommés.
Preuve : notes « lu / non lu » par élément. Les écarts deviennent des corrections ciblées (hors de ce plan).

## 3. Tests automatisables sur d'autres moteurs et appareils (gratuit, sans compte externe)

| Solution | Couvre | Ne couvre pas | Dépendances / coût |
|---|---|---|---|
| **Playwright WebKit et Firefox sur GitHub Actions (Ubuntu)** | Moteurs WebKit et Gecko : chargement, service worker, hors ligne, stockage, absence de reconnaissance vocale | Safari réel, iOS, installation PWA, micro réel | Nouveau workflow + petit test de fumée dédié ; gratuit (dépôt public) |
| **Runner macOS de GitHub Actions** : Safari réel via `safaridriver`, simulateur iOS via `xcrun simctl` (ouvrir l'URL, captures) | Safari bureau réel ; Safari iOS visuel (captures, mise en page) | Micro, installation sur l'écran d'accueil, appels entrants | Workflow macOS ; gratuit (dépôt public). L'automatisation fine du simulateur (Appium/XCUITest) est lourde : réserver aux captures |
| **Émulateur Android sur GitHub Actions** (`reactivecircus/android-emulator-runner`) | Chrome Android et l'APK TWA installé par `adb`, captures | Micro réel, performances réelles | Workflow Ubuntu avec KVM ; gratuit ; lent (≈ 10 min de démarrage) |
| **Session Remote Control sur le PC de Max** | Playwright WebKit et Firefox **sous Windows** avec le même test de fumée, sans CI | Safari réel, iOS | Node sur le PC ; le PC reste allumé ; aucun coût |
| Débogage USB d'Android (`chrome://inspect` sur le PC) | Lire l'état du service worker et des caches du téléphone pendant B | — | Câble USB, options développeur ; gratuit |
| BrowserStack, Sauce Labs, LambdaTest | Vrais appareils à distance | — | **Exclu** : compte externe (même gratuit pour l'open source) |

Contrainte technique : la plupart des tests du dépôt utilisent Chromium et le protocole CDP (ralentissement processeur, `--use-fake-device…`), donc ne tournent pas tels quels sous WebKit ou Firefox. Il faut un **test de fumée dédié** (chargement, une leçon, sauvegarde/rechargement, hors ligne, repli sans reconnaissance vocale). Recommandation : Remote Control sur le PC d'abord (rien à ajouter au dépôt pour un essai), puis le workflow Ubuntu WebKit/Firefox si Max veut le rejouer à chaque publication. Aucune de ces solutions ne remplace B et C : micro, installation, interruptions et son réel exigent un appareil.

## 4. Accessibilité : état des trois réserves

- **Contraste toro — mesuré ce jour, conforme AA.** Couleur d'accent `#B5462C` : 4,10:1 sur le fond toro `#F3DCC8`, 5,15:1 sur les cartes `#FFF8F1`, 5,42:1 en blanc sur l'accent. Relevé automatique (Chromium, 375×667) de tout texte de couleur accent ou sous le seuil, sur 7 écrans en thème toro (accueil, parcours, outils, listes, questions lecture, trou, écoute) : le seul texte en accent posé sur le fond est le titre « Sobremesa » (22–23 px, gras 700), donc un **grand texte** dont le seuil AA est 3:1. Tout le reste est sur carte (≥ 5,15:1). Limite : écrans de fin de leçon et de profil non relevés ; AAA (7:1) non atteint. Proposition : levée de ce point, sur décision de Max.
- **Logo au clavier.** `<h1 onclick="setMode('cl')">` n'est pas focalisable. La même fonction est accessible au clavier par « Apprendre » dans la barre du bas, ce qui satisfait le critère 2.1.1 (fonctionnalité disponible au clavier). Options : garder tel quel (documenté) ou, plus tard, en faire un bouton (correction d'une ligne, hors de ce plan). Facultatif.
- **Lecteurs d'écran réels.** Voir H. Seul point d'accessibilité qui exige une vérification externe.

## 5. Compréhension écrite : conséquences pédagogiques (sans modification)

Constat (C3) : la compréhension écrite (`ce` : lecture, trous, remise en ordre, dialogues, repérage d'erreur, `itr`) représente environ 4 à 6 % des questions générées, contre environ 20 % pour la compréhension orale. Les exercices de vocabulaire (`voc`) mobilisent la lecture de mots, pas la compréhension d'un texte. La baisse de fréquence des exercices de lecture a été voulue (commit 42d187a, « pour garder l'équilibre des compétences »).

Conséquences :
- **A1–A2** : faible impact. La lecture de mots et de phrases courtes est déjà massive à travers le vocabulaire, les trous et les traductions.
- **B1–C1** : impact réel. Le CECR attend à ces niveaux la compréhension de textes longs, l'inférence et le repérage d'opinions ; les examens (DELE, CELI, EGA, HABE…) donnent généralement à la compréhension écrite un poids égal aux autres épreuves. Un apprenant qui valide le parcours B2/C1 aura beaucoup moins pratiqué la lecture de textes que l'écoute.
- **Mesure d'évaluation** : un écart de part n'est pas un défaut en soi ; la question est de savoir si l'évaluation de niveau mesure la lecture autant que le parcours l'enseigne.

Recommandation (décision de Max, aucune action en phase 2) : avant tout changement, mesurer la part de `ce` **par niveau** (le chiffre actuel est global) et la part de temps passé, pas seulement le nombre de questions. Si la part reste sous 10 % au B1–C1, envisager en phase ultérieure un apport par des textes plus longs (mises en situation) plutôt qu'une hausse de fréquence. Statut : **facultatif** pour la clôture de la phase 2.

## 6. Lot 4 animations : valeur restante

Fait : lots 1 à 3 (A1–A3, A5, B1–B4, C1–C3, D1–D4, E1–E3, H1–H3), chacun avec son test (`animations.py`, `anim_lot2.py`, `anim_lot3.py`) et le mode « réduire les animations ». Le périmètre exact du lot 4 n'est pas écrit dans le dépôt (les codes restants du catalogue, comme A4, ne sont décrits nulle part).

Évaluation : toutes les boucles motivantes (réponse, erreur, fin de leçon, série, objectif, niveau, chapitre) sont déjà animées. Un lot 4 apporterait du poli, pas de valeur pédagogique ; il coûte du temps de rendu au premier affichage (déjà le poste le plus lourd mesuré sur mobile : environ 2 s à processeur ×4), de nouveaux tests de non-régression et un risque sur les interactions validées. **Recommandation : ne pas le développer en phase 2** ; le classer abandonné ou reporté après la phase 3, où les essais sur vrais téléphones diront si l'appli paraît figée quelque part. Facultatif.

## 7. Récapitulatif obligatoire / facultatif

**Obligatoire pour clore la phase 2** : A (site publié), B (Android), C (iPhone, ou réserve écrite faute d'appareil), D (réserve n°15 relue ou décision de Max), E (échantillon de traductions), G (Firefox bureau). Puis `python3 tests/publication.py` sur la version finale et décision de clôture de Max.

**Recommandé** : F (exemples intégrés), H (lecteur d'écran), §3 automatisation par Remote Control.

**Facultatif / décision** : I (levée du contraste toro), J (logo), K (compréhension écrite), L (lot 4), M (CI multi-navigateurs).

Ce que ce plan ne fait pas : aucune modification de l'appli, aucune republication, aucun secret touché, pas de phase 3.
