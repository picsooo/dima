<?php
/* Page d'attente : le site complet n'est visible qu'avec le mot de passe.
   Active tant que le fichier bientot.on existe. Pour ouvrir le site à tous : supprimer bientot.on et pousser. */
$empreinte = '$2y$12$61emKhZsoVe8vNawIU6AQuNnqHGUN3x6aJfXrDCNyVnIdpitF2W02';
$duree = 30 * 86400;

header('Cache-Control: no-store, private');
header('X-LiteSpeed-Cache-Control: no-cache');
header('X-Robots-Tag: noindex, nofollow');
header('X-Frame-Options: SAMEORIGIN');

// clé propre à ce serveur, jamais dans le code
function cle() {
    foreach ([dirname(__DIR__) . '/.dima-acces', __DIR__ . '/.ht-dima-acces'] as $f) {
        $k = @file_get_contents($f);
        if ($k !== false && strlen($k) >= 64) return $k;
    }
    $k = bin2hex(random_bytes(32));
    foreach ([dirname(__DIR__) . '/.dima-acces', __DIR__ . '/.ht-dima-acces'] as $f)
        if (@file_put_contents($f, $k, LOCK_EX)) { @chmod($f, 0600); return $k; }
    http_response_code(500); exit('Accès momentanément indisponible.');
}
$cle = cle() . $empreinte; // changer le mot de passe coupe les anciens accès
$f = $_GET['f'] ?? '';
$page = is_string($f) && preg_match('/^[a-z0-9-]+\.html$/D', $f) ? $f : 'index.html';
$c = $_COOKIE['dima_acces'] ?? '';
$ok = is_string($c) && preg_match('/^(\d{10})\.([a-f0-9]{64})$/D', $c, $m) && $m[1] > time() && hash_equals(hash_hmac('sha256', $m[1], $cle), $m[2]);

if ($ok && $_SERVER['REQUEST_METHOD'] !== 'POST') {
    if (!is_file(__DIR__ . '/' . $page)) { http_response_code(404); $page = '404.html'; }
    elseif ($page === '404.html') http_response_code(404);
    header('Content-Type: text/html; charset=utf-8');
    readfile(__DIR__ . '/' . $page);
    exit;
}

$erreur = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $j = sys_get_temp_dir() . '/dimaa_' . hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . __DIR__);
    $t = array_filter(array_map('intval', @file($j) ?: []), function ($x) { return $x > time() - 900; });
    $p = $_POST['code'] ?? '';
    if (count($t) >= 8) $erreur = 'Trop d\'essais. Réessayez dans 15 minutes.';
    elseif (is_string($p) && strlen($p) < 100 && password_verify(trim($p), $empreinte)) {
        $e = time() + $duree;
        $https = ($_SERVER['HTTPS'] ?? '') === 'on' || ($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https';
        setcookie('dima_acces', $e . '.' . hash_hmac('sha256', (string)$e, $cle), ['expires' => $e, 'path' => '/', 'secure' => $https, 'httponly' => true, 'samesite' => 'Lax']);
        header('Location: /' . ($page === 'index.html' || $page === '404.html' ? '' : $page), true, 303);
        exit;
    } else { $t[] = time(); @file_put_contents($j, implode("\n", $t), LOCK_EX); $erreur = 'Mot de passe incorrect.'; }
}
header('Content-Type: text/html; charset=utf-8');
?><!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Dima Machinery</title><meta name="robots" content="noindex"><meta name="description" content="Le nouveau site de Dima Machinery arrive bientôt."><meta name="theme-color" content="#f7cf57"><link rel="icon" href="/a/fav.png"><link rel="preload" href="/a/mona.woff2" as="font" type="font/woff2" crossorigin>
<style>
@font-face{font-family:Mona;src:url(/a/mona.woff2) format("woff2");font-weight:200 900;font-stretch:75% 125%;font-display:swap}
*{box-sizing:border-box;margin:0;padding:0}
:root{--ink:#1c1e1f;--g:clamp(20px,4vw,72px)}
body{font:500 18px/1.5 Mona,system-ui,sans-serif;color:var(--ink);min-height:100svh;display:grid;grid-template-rows:auto 1fr auto;overflow-x:clip;background:linear-gradient(#f7cf57 0 calc(100svh - 21svh),#e6b833 calc(100svh - 21svh),#f0c544 100%)}
a{color:inherit}button,input{font:inherit;color:inherit}
header{display:flex;justify-content:space-between;align-items:center;padding:22px var(--g)}
header img{height:46px;display:block}
.b{display:inline-flex;align-items:center;min-height:52px;padding:12px 24px;border:0;border-radius:10px;font-weight:640;text-decoration:none;cursor:pointer;background:var(--ink);color:#fff;transition:background .2s,transform .2s}
.b:hover{background:#000;transform:translateY(-2px)}.b.c{background:#fff3cc;color:var(--ink)}.b.c:hover{background:#fff}
:focus-visible{outline:3px solid var(--ink);outline-offset:3px}
main{display:grid;align-content:space-between;gap:20px}
.t{padding:clamp(6px,3svh,40px) var(--g) 0}
h1{font-weight:780;font-stretch:76%;font-size:clamp(50px,min(10.4vw,18svh),184px);line-height:.9;letter-spacing:-.012em;text-wrap:balance}
.r{display:flex;flex-wrap:wrap;align-items:center;gap:18px clamp(24px,4vw,64px);margin-top:clamp(16px,3svh,34px)}
.r p{max-width:40ch;font-size:clamp(17px,1.4vw,21px)}.r div{display:flex;flex-wrap:wrap;gap:12px}
.l{overflow:hidden;padding:20px 0 0}
.l div{display:flex;align-items:flex-end;width:max-content;animation:l 75s linear infinite}
.l img{height:clamp(170px,38svh,420px);width:auto;margin-right:clamp(50px,7vw,130px);filter:drop-shadow(0 18px 12px rgba(60,44,4,.3));user-select:none}
.l .bouchonneuse{height:clamp(140px,31svh,340px)}.l .rotative{height:clamp(180px,41svh,450px)}
@keyframes l{to{transform:translateX(-50%)}}
footer{display:flex;flex-wrap:wrap;gap:6px 30px;justify-content:space-between;padding:20px var(--g) 22px;font-size:16px}footer a{font-weight:640;text-underline-offset:3px}
dialog{margin:auto;border:0;border-radius:18px;padding:clamp(26px,4vw,44px);width:min(460px,calc(100vw - 32px));color:var(--ink);background:#fff}
dialog::backdrop{background:rgba(28,30,31,.62)}
dialog h2{font-weight:740;font-stretch:80%;font-size:36px;line-height:1.05}dialog p{margin:10px 0 24px;color:#54595b}
label{display:block;font-weight:640;margin-bottom:8px}
.i{display:flex;border:2px solid #b9bfbf;border-radius:10px;overflow:hidden}.i:focus-within{border-color:var(--ink)}
.i input{flex:1;min-width:0;border:0;padding:14px 16px;outline:0;background:none}.i button{border:0;background:none;padding:0 16px;font-weight:600;font-size:16px;cursor:pointer}
.e{margin:12px 0 0!important;color:#a3190f!important;font-weight:600}
.f{display:flex;gap:12px;margin-top:22px}.f .b:last-child{background:#eef0f0;color:var(--ink)}
@media(max-width:700px){header img{height:38px}header .b{min-height:46px;padding:9px 16px;font-size:16px}.l img{height:30svh}.l .bouchonneuse{height:22svh}.l .rotative{height:33svh}.l div{animation-duration:55s}}
@media(prefers-reduced-motion:reduce){.l div{animation:none}.b{transition:none}}
</style></head><body>
<header><img src="/a/logo.webp" alt="Dima Machinery"><button class="b" id="o">Espace privé</button></header>
<main><div class="t"><h1>Notre nouveau site arrive</h1><div class="r"><p>Machines de process et de conditionnement agroalimentaire, de la cuve à l'emballage. En attendant, notre équipe vous répond.</p><div><a class="b" href="tel:+213561789477">0561 78 94 77</a><a class="b c" href="mailto:contact@dimamachinery.com">Écrire un e-mail</a></div></div></div>
<div class="l"><div><img class="monobloc" src="/a/m/monobloc.webp" alt="Monobloc full automatique" draggable="false"><img class="sauces" src="/a/m/sauces.webp" alt="Process pour sauces" draggable="false"><img class="etiqueteuse" src="/a/m/etiqueteuse.webp" alt="Étiqueteuse automatique" draggable="false"><img class="lineaire" src="/a/m/lineaire.webp" alt="Remplisseuse-scelleuse linéaire" draggable="false"><img class="cuiseur" src="/a/m/cuiseur.webp" alt="Cuiseur 200 kg" draggable="false"><img class="bouchonneuse" src="/a/m/bouchonneuse.webp" alt="Remplisseuse linéaire" draggable="false"><img class="rotative" src="/a/m/rotative.webp" alt="Conditionneuse rotative" draggable="false"><img class="boucheuse" src="/a/m/boucheuse.webp" alt="Boucheuse automatique" draggable="false"><img class="monobloc" src="/a/m/monobloc.webp" alt="" aria-hidden="true" draggable="false"><img class="sauces" src="/a/m/sauces.webp" alt="" aria-hidden="true" draggable="false"><img class="etiqueteuse" src="/a/m/etiqueteuse.webp" alt="" aria-hidden="true" draggable="false"><img class="lineaire" src="/a/m/lineaire.webp" alt="" aria-hidden="true" draggable="false"><img class="cuiseur" src="/a/m/cuiseur.webp" alt="" aria-hidden="true" draggable="false"><img class="bouchonneuse" src="/a/m/bouchonneuse.webp" alt="" aria-hidden="true" draggable="false"><img class="rotative" src="/a/m/rotative.webp" alt="" aria-hidden="true" draggable="false"><img class="boucheuse" src="/a/m/boucheuse.webp" alt="" aria-hidden="true" draggable="false"></div></div></main>
<footer><span>Groupe de propriétés n° 361, Khraicia, Alger</span><a href="https://www.webminds.dz" target="_blank" rel="noopener">Développé par Webminds</a></footer>
<dialog id="d" aria-labelledby="dt"><h2 id="dt">Espace privé</h2><p>Entrez le mot de passe pour voir le site en avant-première.</p><form method="post" action="/acces.php<?= $page !== 'index.html' ? '?f=' . $page : '' ?>"><label for="p">Mot de passe</label><div class="i"><input id="p" name="code" type="password" required autocomplete="current-password" autocapitalize="none" spellcheck="false"><button type="button" id="v" aria-pressed="false">Afficher</button></div><?php if ($erreur) echo '<p class="e" role="alert">' . htmlspecialchars($erreur, ENT_QUOTES, 'UTF-8') . '</p>'; ?><div class="f"><button class="b">Entrer</button><button class="b" type="button" id="x">Fermer</button></div></form></dialog>
<script>(function(){var d=document.getElementById("d"),p=document.getElementById("p"),v=document.getElementById("v"),o=function(){d.showModal();p.focus()};document.getElementById("o").onclick=o;document.getElementById("x").onclick=function(){d.close()};d.addEventListener("click",function(e){if(e.target===d)d.close()});v.onclick=function(){var s=p.type==="password";p.type=s?"text":"password";v.textContent=s?"Masquer":"Afficher";v.setAttribute("aria-pressed",s)};<?= $erreur ? 'o();' : '' ?>})()</script>
</body></html>
