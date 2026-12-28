/**
 * COMMANDES NERVINA
 * Chaque commande passée sur nervina.ma arrive ici :
 *   1. une ligne est ajoutée dans l'onglet « Commandes » ;
 *   2. un e-mail part vers ta boîte avec le produit, le total et l'acompte.
 *
 * Installation : choisis la fonction « installer » en haut, puis « Exécuter ».
 */

// Adresse qui reçoit les commandes. Vide = l'adresse du compte Google qui a installé le script.
const EMAIL = '';

const ONGLET = 'Commandes';
const FUSEAU = 'Africa/Casablanca';
const STATUTS = ['Nouvelle', 'Acompte reçu', 'En fabrication', 'Prête', 'Livrée', 'Annulée'];
const COLONNES = ['Référence', 'Date', 'Statut', 'Client', 'Téléphone', 'Ville', 'Adresse', 'Produits',
  'Total', 'Acompte demandé', 'Acompte reçu', 'Reste à encaisser', 'E-mail client', 'Remarque', 'E-mail envoyé'];

/** À lancer une seule fois : crée le tableau et envoie une commande d'essai. */
function installer() {
  const classeur = SpreadsheetApp.getActiveSpreadsheet();
  PropertiesService.getScriptProperties().setProperty('CLASSEUR', classeur.getId());
  const f = classeur.getSheetByName(ONGLET) || classeur.insertSheet(ONGLET, 0);
  const n = COLONNES.length;

  f.getRange(1, 1, 1, n).setValues([COLONNES])
    .setBackground('#2F353B').setFontColor('#F3F0E6').setFontWeight('bold').setVerticalAlignment('middle');
  f.setRowHeight(1, 36);
  f.setFrozenRows(1);
  const lignes = f.getMaxRows() - 1;
  f.getRange(2, 1, lignes, n).setVerticalAlignment('top').setWrap(true);
  f.getRange(2, 2, lignes, 1).setNumberFormat('dd/mm/yyyy hh:mm');
  f.getRange(2, 9, lignes, 4).setNumberFormat('#,##0 "dh"');
  f.getRange(2, 11, lignes, 1).setBackground('#FBF3E4'); // la colonne à remplir quand un client paie
  f.getRange(2, 3, lignes, 1).setDataValidation(
    SpreadsheetApp.newDataValidation().requireValueInList(STATUTS, true).build());
  [95, 125, 120, 150, 120, 110, 210, 270, 95, 120, 110, 130, 180, 200, 110]
    .forEach(function (l, i) { f.setColumnWidth(i + 1, l); });

  const couleurs = { 'Nouvelle': '#F6DFC4', 'Acompte reçu': '#E6CBA9', 'En fabrication': '#CFDDEE', 'Prête': '#DDD3EE', 'Livrée': '#CFE6D4', 'Annulée': '#E5E1DA' };
  f.setConditionalFormatRules(Object.keys(couleurs).map(function (s) {
    return SpreadsheetApp.newConditionalFormatRule().whenTextEqualTo(s)
      .setBackground(couleurs[s]).setRanges([f.getRange(2, 3, lignes, 1)]).build();
  }));

  const r = enregistrer({
    ref: 'TEST-' + Date.now().toString(36).toUpperCase().slice(-4), nom: 'Commande d’essai', tel: '0600000000',
    ville: 'Casablanca', adresse: 'À supprimer', email: '', remarque: 'Tu peux effacer cette ligne.',
    articles: [{ nom: 'Meuble TV Arrondis – 200 cm', qte: 1, prix: 3000 }]
  });
  if (!r.mail) throw new Error('Le tableau est prêt, mais l’e-mail n’est pas parti : ' + r.erreur);
}

/** Appelée par le site à chaque commande. */
function doPost(e) {
  let r;
  try {
    r = enregistrer(JSON.parse(e.postData.contents));
  } catch (err) {
    r = { ok: false, erreur: String(err && err.message || err) };
  }
  return ContentService.createTextOutput(JSON.stringify(r)).setMimeType(ContentService.MimeType.JSON);
}

/** Pour vérifier l'adresse dans un navigateur : elle affiche simplement que le script est actif. */
function doGet() {
  return ContentService.createTextOutput('Le script des commandes Nervina est actif.');
}

function enregistrer(o) {
  const articles = (Array.isArray(o.articles) ? o.articles : []).slice(0, 30).map(function (a) {
    return { nom: texte(a.nom, 120), qte: entier(a.qte, 1, 20), prix: entier(a.prix, 0, 1000000) };
  }).filter(function (a) { return a.nom; });
  const c = {
    ref: texte(o.ref, 20), nom: texte(o.nom, 100), tel: texte(o.tel, 30), ville: texte(o.ville, 80),
    adresse: texte(o.adresse, 250), email: texte(o.email, 120), remarque: texte(o.remarque, 500)
  };
  if (!c.ref || !c.nom || !c.tel || !articles.length) throw new Error('Commande incomplète');

  const total = articles.reduce(function (s, a) { return s + a.prix * a.qte; }, 0);
  const acompte = Math.round(total * 0.3);
  const produits = articles.map(function (a) { return a.qte + ' × ' + a.nom + ' – ' + dh(a.prix * a.qte); }).join('\n');

  const verrou = LockService.getScriptLock();
  verrou.waitLock(15000);
  let f, ligne;
  try {
    const id = PropertiesService.getScriptProperties().getProperty('CLASSEUR');
    const classeur = id ? SpreadsheetApp.openById(id) : SpreadsheetApp.getActiveSpreadsheet();
    if (classeur.getSpreadsheetTimeZone() !== FUSEAU) classeur.setSpreadsheetTimeZone(FUSEAU);
    f = classeur.getSheetByName(ONGLET);
    if (!f) throw new Error('Lance d’abord la fonction installer');
    const fin = f.getLastRow();
    // une commande renvoyée après une coupure n'est jamais notée deux fois
    if (fin > 1) {
      const pos = f.getRange(2, 1, fin - 1, 1).getValues().map(function (v) { return String(v[0]); }).indexOf(c.ref);
      if (pos >= 0) return { ok: true, mail: f.getRange(pos + 2, COLONNES.length).getValue() === 'Oui', deja: true };
    }
    ligne = fin + 1;
    if (ligne > f.getMaxRows()) f.insertRowsAfter(f.getMaxRows(), 100);
    f.getRange(ligne, 1, 1, COLONNES.length).setValues([[
      cellule(c.ref), new Date(), 'Nouvelle', cellule(c.nom), "'" + c.tel, cellule(c.ville), cellule(c.adresse),
      cellule(produits), total, acompte, 0, '=I' + ligne + '-K' + ligne, cellule(c.email), cellule(c.remarque), ''
    ]]);
    SpreadsheetApp.flush();
  } finally {
    verrou.releaseLock();
  }

  let mail = true, erreur = '';
  try {
    envoyer(c, articles, total, acompte, f.getParent().getUrl());
  } catch (err) {
    mail = false;
    erreur = String(err && err.message || err);
  }
  f.getRange(ligne, COLONNES.length).setValue(mail ? 'Oui' : 'Non : ' + erreur);
  return { ok: true, mail: mail, erreur: erreur };
}

function envoyer(c, articles, total, acompte, lien) {
  const wa = 'https://wa.me/' + c.tel.replace(/\D/g, '').replace(/^00/, '').replace(/^0/, '212');
  const l = function (a, b, style) {
    return '<tr><td style="padding:9px 0;border-bottom:1px solid #ddd6c6">' + html(a) + '</td><td align="right" style="padding:9px 0;border-bottom:1px solid #ddd6c6;white-space:nowrap;' + (style || '') + '">' + html(b) + '</td></tr>';
  };
  const corps =
    '<div style="background:#F3F0E6;padding:20px 10px;font-family:Arial,sans-serif;color:#111213">' +
    '<div style="max-width:520px;margin:auto;background:#fff;padding:24px">' +
    '<p style="margin:0 0 4px;font-size:20px"><b>Nouvelle commande ' + html(c.ref) + '</b></p>' +
    '<p style="margin:0 0 16px;color:#585C60">' + html(c.nom) + ', ' + html(c.ville) + '</p>' +
    '<table width="100%" cellspacing="0" style="font-size:15px;border-collapse:collapse">' +
    articles.map(function (a) { return l(a.qte + ' × ' + a.nom, dh(a.prix * a.qte)); }).join('') +
    l('Total', dh(total), 'font-weight:bold') + '</table>' +
    '<table width="100%" cellspacing="0" style="margin:16px 0;background:#F3E6D3"><tr><td style="padding:14px">Acompte à recevoir (30 %)</td><td align="right" style="padding:14px;font-size:22px;white-space:nowrap"><b>' + dh(acompte) + '</b></td></tr>' +
    '<tr><td style="padding:0 14px 14px">Reste à la livraison</td><td align="right" style="padding:0 14px 14px;white-space:nowrap">' + dh(total - acompte) + '</td></tr></table>' +
    '<p style="line-height:1.6;margin:0 0 16px"><b>' + html(c.nom) + '</b><br>' + html(c.tel) + '<br>' + html(c.adresse) + ', ' + html(c.ville) +
    (c.email ? '<br>' + html(c.email) : '') + (c.remarque ? '<br><i>' + html(c.remarque) + '</i>' : '') + '</p>' +
    '<p style="margin:0"><a href="' + wa + '" style="background:#111213;color:#fff;padding:12px 18px;text-decoration:none;display:inline-block">Écrire au client sur WhatsApp</a>' +
    ' &nbsp; <a href="' + html(lien) + '" style="color:#85582F">Ouvrir le tableau</a></p></div></div>';

  const options = { htmlBody: corps, name: 'Boutique Nervina' };
  if (/^[^\s@,;]+@[^\s@,;]+\.[^\s@,;]+$/.test(c.email)) options.replyTo = c.email;
  MailApp.sendEmail(EMAIL || Session.getEffectiveUser().getEmail(),
    'Commande ' + c.ref + ' – ' + articles[0].nom + (articles.length > 1 ? ' + ' + (articles.length - 1) : '') + ' – acompte ' + dh(acompte),
    'Client : ' + c.nom + '\nTéléphone : ' + c.tel + '\nAdresse : ' + c.adresse + ', ' + c.ville +
    '\n\n' + articles.map(function (a) { return a.qte + ' × ' + a.nom + ' – ' + dh(a.prix * a.qte); }).join('\n') +
    '\n\nTotal : ' + dh(total) + '\nAcompte à recevoir : ' + dh(acompte) + '\nReste à la livraison : ' + dh(total - acompte),
    options);
}

function texte(v, max) { return String(v == null ? '' : v).trim().slice(0, max); }
function entier(v, min, max) { return Math.min(max, Math.max(min, Math.round(Number(v) || 0))); }
function dh(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ' ') + ' dh'; }
function html(v) { return String(v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
// un texte de client qui commence par = + - @ ne doit pas devenir une formule
function cellule(v) { return /^[=+\-@]/.test(v) ? "'" + v : v; }
