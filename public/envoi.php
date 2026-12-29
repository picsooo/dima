<?php
/* Réception des demandes de devis et des candidatures, envoyées par e-mail. */
$destinataires = 'contact@dimamachinery.com';
$expediteur    = 'site@dimamachinery.com';

header('Content-Type: application/json; charset=utf-8');
header('X-Robots-Tag: noindex');
function fin($ok, $msg = '', $code = 200) {
    http_response_code($code);
    echo json_encode(['ok' => $ok, 'message' => $msg], JSON_UNESCAPED_UNICODE);
    exit;
}
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') fin(false, 'Méthode non autorisée.', 405);

// envoi depuis un autre site : refusé
$orig = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($orig !== '' && parse_url($orig, PHP_URL_HOST) !== preg_replace('/:\d+$/', '', $_SERVER['HTTP_HOST'] ?? '')) fin(false, 'Demande refusée.', 403);

// robots : champ caché rempli ou formulaire envoyé en moins de 3 secondes
if (!empty($_POST['site_web']) || (int)($_POST['duree'] ?? 0) < 3) fin(false, 'Merci de patienter quelques secondes puis de renvoyer.', 400);

function champ($n, $max = 200) {
    $v = $_POST[$n] ?? '';
    if (!is_string($v)) return '';
    $v = trim(preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/', '', $v));
    if ($n !== 'message') $v = preg_replace('/\s+/u', ' ', $v) ?? '';
    return function_exists('mb_substr') ? mb_substr($v, 0, $max, 'UTF-8') : substr($v, 0, $max);
}
$nom = champ('nom'); $tel = champ('tel', 40); $email = champ('email');
if ($nom === '' || strlen(preg_replace('/\D/', '', $tel)) < 8) fin(false, 'Indiquez votre nom et un numéro de téléphone valide.', 400);
if ($email !== '' && !filter_var($email, FILTER_VALIDATE_EMAIL)) fin(false, "L'adresse e-mail n'est pas valide.", 400);

// 5 envois par heure et par adresse IP
$f = sys_get_temp_dir() . '/dima_' . hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . __DIR__);
$t = array_filter(array_map('intval', @file($f) ?: []), function ($x) { return $x > time() - 3600; });
if (count($t) >= 5) fin(false, 'Trop de demandes envoyées. Réessayez plus tard ou appelez-nous.', 429);

$cv = null;
if (!empty($_FILES['cv']) && is_string($_FILES['cv']['name']) && $_FILES['cv']['error'] !== UPLOAD_ERR_NO_FILE) {
    $c = $_FILES['cv'];
    if ($c['error'] !== UPLOAD_ERR_OK || $c['size'] > 5 * 1024 * 1024) fin(false, 'Le CV doit être un PDF de 5 Mo maximum.', 400);
    $cv = file_get_contents($c['tmp_name']);
    if (strncmp($cv, '%PDF', 4) !== 0) fin(false, 'Le CV doit être au format PDF.', 400);
}
$candidature = isset($_POST['poste']);
$lignes = [];
foreach (['nom' => 'Nom', 'societe' => 'Société', 'tel' => 'Téléphone', 'email' => 'E-mail', 'machine' => 'Machine ou ligne', 'poste' => 'Poste souhaité'] as $k => $l) {
    $v = champ($k); if ($v !== '') $lignes[] = "$l : $v";
}
$texte = implode("\r\n", $lignes) . "\r\n\r\n" . champ('message', 5000) . "\r\n\r\nEnvoyé depuis le site dimamachinery.com le " . date('d/m/Y à H:i');
$sujet = '=?UTF-8?B?' . base64_encode(($candidature ? 'Candidature : ' : 'Demande de devis : ') . $nom) . '?=';
$tete = "From: Site Dima Machinery <$expediteur>\r\nMIME-Version: 1.0\r\n";
if ($email !== '') $tete .= "Reply-To: $email\r\n";
if ($cv === null) {
    $tete .= "Content-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64";
    $corps = chunk_split(base64_encode($texte));
} else {
    $b = 'b' . bin2hex(random_bytes(12));
    $tete .= "Content-Type: multipart/mixed; boundary=\"$b\"";
    $corps = "--$b\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n" . chunk_split(base64_encode($texte))
        . "--$b\r\nContent-Type: application/pdf; name=\"cv.pdf\"\r\nContent-Disposition: attachment; filename=\"cv.pdf\"\r\nContent-Transfer-Encoding: base64\r\n\r\n" . chunk_split(base64_encode($cv)) . "--$b--";
}
if (!@mail($destinataires, $sujet, $corps, $tete, '-f' . $expediteur)) fin(false, "L'envoi n'a pas abouti. Appelez-nous ou écrivez-nous sur WhatsApp.", 500);
$t[] = time(); @file_put_contents($f, implode("\n", $t), LOCK_EX);
fin(true);
