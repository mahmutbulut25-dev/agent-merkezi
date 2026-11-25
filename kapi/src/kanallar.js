// ============================================================================
// KANAL BAĞLANTILARI (OAuth izin alıcı) — Blogger, WordPress.com, Tumblr
//
// Akış:
//   1. Patron Telegram'da /bloglari_bagla yazar → her blog için imzalı, 48 saat geçerli bir "Bağla" bağlantısı gelir.
//   2. Bağlantı → /baglan?d=... → platformun kendi izin sayfası (patron "İzin ver"e basar).
//   3. Platform → /oauth/geri?code=...&state=... → kapı kodu anahtarla değiştirir, ŞİFRELİ olarak KV'ye yazar.
//   4. GitHub'daki çalıştırıcı yayın yapacağı zaman /kanal/jeton ile KISA ÖMÜRLÜ erişim anahtarı ister.
//      Kalıcı (yenileme) anahtarlar kapıdan hiç çıkmaz; süresi dolanları kapı kendisi yeniler.
//
// Uygulama kimlikleri Cloudflare'de gizli değişken olarak girilir (kodda/depoda YOK):
//   GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET   (Blogger)
//   WP_CLIENT_ID, WP_CLIENT_SECRET           (WordPress.com)
//   TUMBLR_CLIENT_ID, TUMBLR_CLIENT_SECRET   (Tumblr)
// ============================================================================

export const SAGLAYICILAR = {
  blogger: {
    ad: "Blogger",
    kimlik: "GOOGLE_CLIENT_ID",
    sir: "GOOGLE_CLIENT_SECRET",
    izin: "https://accounts.google.com/o/oauth2/v2/auth",
    jeton: "https://oauth2.googleapis.com/token",
    izinParam: (b) => ({ scope: "https://www.googleapis.com/auth/blogger", access_type: "offline", prompt: "consent", ...(b.hesap && b.hesap.includes("@") ? { login_hint: b.hesap.split(" ")[0] } : {}) }),
  },
  wordpress: {
    ad: "WordPress.com",
    kimlik: "WP_CLIENT_ID",
    sir: "WP_CLIENT_SECRET",
    izin: "https://public-api.wordpress.com/oauth2/authorize",
    jeton: "https://public-api.wordpress.com/oauth2/token",
    izinParam: (b) => ({ blog: hostAl(b.adres) }),
  },
  tumblr: {
    ad: "Tumblr",
    kimlik: "TUMBLR_CLIENT_ID",
    sir: "TUMBLR_CLIENT_SECRET",
    izin: "https://www.tumblr.com/oauth2/authorize",
    jeton: "https://api.tumblr.com/v2/oauth2/token",
    izinParam: () => ({ scope: "basic write offline_access" }),
  },
};

const BAGLANTI_OMRU_MS = 48 * 3600 * 1000;

// --- Bağlantı üretimi ----------------------------------------------------------
export async function baglantiUret(env, koken, marka, kanal, simdi = Date.now()) {
  const veri = b64url(new TextEncoder().encode(JSON.stringify({ m: marka, k: kanal, s: simdi + BAGLANTI_OMRU_MS, n: rastgele(8) })));
  return `${koken}/baglan?d=${veri}.${await imza(env, veri)}`;
}

async function durumCoz(env, d, simdi = Date.now()) {
  const [veri, imz] = String(d || "").split(".");
  if (!veri || !imz || imz !== (await imza(env, veri))) return null;
  let g;
  try { g = JSON.parse(new TextDecoder().decode(b64urlCoz(veri))); } catch (e) { return null; }
  if (!g || typeof g.s !== "number" || g.s < simdi || !SAGLAYICILAR[g.k] || !/^[a-z0-9-]+$/.test(g.m)) return null;
  return { ...g, veri, imz };
}

// GET /baglan?d=...  → platformun izin sayfasına yönlendir
export async function baglan(url, env, blogAgi) {
  const g = await durumCoz(env, url.searchParams.get("d"));
  if (!g) return sayfa("Bağlantı geçersiz veya süresi dolmuş", "Telegram'da /bloglari_bagla yazarak yeni bağlantı iste.", 400);
  const s = SAGLAYICILAR[g.k];
  const kimlik = env[s.kimlik];
  if (!kimlik || !env[s.sir]) return sayfa(`${s.ad} uygulaması henüz kurulmadı`, "Önce uygulama kimliğinin Cloudflare'e girilmesi gerekiyor.", 400);
  const blog = ((blogAgi || {})[g.m] || {})[g.k] || {};
  const p = new URLSearchParams({
    client_id: kimlik,
    redirect_uri: `${url.origin}/oauth/geri`,
    response_type: "code",
    state: `${g.veri}.${g.imz}`,
    ...s.izinParam(blog),
  });
  return Response.redirect(`${s.izin}?${p}`, 302);
}

// GET /oauth/geri?code=...&state=...  → anahtarı al, şifrele, sakla
export async function geriDonus(url, env, blogAgi, bildir) {
  const hata = url.searchParams.get("error");
  if (hata) return sayfa("İzin verilmedi", `Platform şunu bildirdi: ${esc(hata)}. Telegram'dan bağlantıyı tekrar deneyebilirsin.`, 400);
  const g = await durumCoz(env, url.searchParams.get("state"));
  if (!g) return sayfa("Bağlantı geçersiz veya süresi dolmuş", "Telegram'da /bloglari_bagla yazarak yeni bağlantı iste.", 400);
  if (await env.KV.get(`oauth-kullanildi:${g.n}`)) return sayfa("Bu bağlantı zaten kullanıldı", "Blog zaten bağlı olabilir. Telegram'da /bloglari_bagla ile durumu görebilirsin.", 400);
  const code = url.searchParams.get("code");
  if (!code) return sayfa("Kod gelmedi", "Platform izin kodu göndermedi. Tekrar dene.", 400);

  const s = SAGLAYICILAR[g.k];
  const r = await fetch(s.jeton, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded", Accept: "application/json" },
    body: new URLSearchParams({
      grant_type: "authorization_code", code, client_id: env[s.kimlik], client_secret: env[s.sir],
      redirect_uri: `${url.origin}/oauth/geri`,
    }),
  });
  const v = await r.json().catch(() => ({}));
  if (!r.ok || !v.access_token) return sayfa(`${s.ad} anahtarı alınamadı`, `Platform cevabı: ${esc(v.error_description || v.error || r.status)}`, 502);
  if (g.k === "blogger" && !v.refresh_token) return sayfa("Blogger kalıcı izin vermedi", "Tekrar dene; izin ekranında bütün kutuları onayla.", 502);

  const blog = ((blogAgi || {})[g.m] || {})[g.k] || {};
  // Doğru hesap mı? İzin, hedef blogun sahibi olmayan bir hesaptan geldiyse kaydetme (yayın 403 alır).
  const sahiplik = await sahiplikKontrol(g.k, v.access_token, blog, v);
  if (sahiplik) {
    return sayfa(`${s.ad}: yanlış hesap`, `${esc(sahiplik)}<br><br>Tarayıcıda ${esc(String(blog.hesap || "").split(" ")[0] || "doğru")} hesabıyla giriş yapıp aynı bağlantıya tekrar tıkla.`, 409);
  }
  const kayit = {
    marka: g.m, kanal: g.k, zaman: Date.now(),
    yenileme: v.refresh_token || "",
    erisim: g.k === "blogger" ? "" : v.access_token,
    bitis: v.expires_in ? Date.now() + Number(v.expires_in) * 1000 : 0,
    ek: ekBilgi(g.k, blog, v),
  };
  await env.KV.put(`kanal:${g.m}:${g.k}`, await sifrele(env, JSON.stringify(kayit)));
  await env.KV.put(`oauth-kullanildi:${g.n}`, "1", { expirationTtl: 3 * 86400 });
  if (bildir) await bildir(`✅ ${s.ad} bağlandı: ${g.m} (${blog.adres || ""})`);
  return sayfa(`${s.ad} bağlandı ✅`, `${esc(g.m)} — ${esc(blog.adres || "")}. Bu sekmeyi kapatabilirsin.`, 200);
}

function ekBilgi(kanal, blog, v) {
  if (kanal === "blogger") return { blog_id: String(blog.blog_id || "") };
  if (kanal === "wordpress") return { site: String(v.blog_id || hostAl(v.blog_url) || hostAl(blog.adres)) };
  return { blog: hostAl(blog.adres) };
}

// --- Sahiplik kontrolü: izin veren hesap hedef bloga yazabiliyor mu? null = tamam, metin = sorun ----------------
export async function sahiplikKontrol(kanal, erisim, blog, v = {}) {
  const hedef = hostAl(blog.adres);
  const al = async (u) => {
    const r = await fetch(u, { headers: { Authorization: `Bearer ${erisim}`, Accept: "application/json" } });
    return { ok: r.ok, durum: r.status, j: await r.json().catch(() => ({})) };
  };
  try {
    if (kanal === "tumblr") {
      const { ok, durum, j } = await al("https://api.tumblr.com/v2/user/info");
      if (!ok) return `Tumblr hesap bilgisi okunamadı (${durum}).`;
      const kul = (j.response || {}).user || {};
      // Yeni Tumblr adresleri "www.tumblr.com/<ad>" biçiminde gelebilir; blog adı (name) her zaman güvenilir.
      const bloglar = (kul.blogs || []).map((b) => `${String(b.name || "").toLowerCase()}.tumblr.com`);
      if (!bloglar.includes(hedef)) {
        return `Bu izin "${kul.name || "?"}" Tumblr hesabından geldi; ${hedef} bu hesabın blogları arasında yok (${bloglar.join(", ") || "blog yok"}).`;
      }
      return null;
    }
    if (kanal === "wordpress") {
      // WordPress.com anahtarı tek bir siteye bağlıdır. Hangi siteye ait olduğunu sor; hedef değilse yanlış bağlantı.
      const site = v.blog_id || (v.ek && v.ek.site) || "";
      if (site) {
        const s = await al(`https://public-api.wordpress.com/rest/v1.1/sites/${encodeURIComponent(site)}?fields=ID,URL`);
        const gelen = hostAl((s.j || {}).URL || "");
        if (s.ok && gelen && gelen !== hedef) return `Bu anahtar ${gelen} sitesine ait; beklenen ${hedef}. Doğru siteyi seçerek yeniden bağla.`;
      }
      const gelen = hostAl(v.blog_url || "");
      if (v.blog_url && gelen !== hedef) return `İzin ${gelen} sitesi için verildi; beklenen ${hedef}.`;
      const { ok, j } = await al(`https://public-api.wordpress.com/rest/v1.1/sites/${hedef}?fields=ID,URL,capabilities`);
      if (!ok) return `WordPress sitesi bu hesapla açılamadı (${hedef}).`;
      if (j.capabilities && j.capabilities.publish_posts === false) return `Bu hesabın ${hedef} sitesinde yayın yetkisi yok.`;
      return null;
    }
    if (kanal === "blogger") {
      const { ok, durum, j } = await al("https://www.googleapis.com/blogger/v3/users/self/blogs?fields=items(id,url)");
      if (!ok) return `Blogger blog listesi okunamadı (${durum}).`;
      const idler = (j.items || []).map((b) => String(b.id));
      if (blog.blog_id && !idler.includes(String(blog.blog_id))) {
        return `Bu Google hesabı ${hedef} blogunun yazarı değil (hesaptaki bloglar: ${(j.items || []).map((b) => hostAl(b.url)).join(", ") || "yok"}).`;
      }
      return null;
    }
  } catch (e) {
    return `Kontrol yapılamadı: ${e && e.message ? e.message : e}`;
  }
  return null;
}

// Telegram /bloglari_kontrol: bağlı her blogu gerçek izinle dener; yanlış hesaptan bağlananları siler ve yeni bağlantı verir.
export async function kontrolMesaji(env, koken, blogAgi) {
  const bagli = await bagliListe(env);
  const satirlar = ["🔎 Blog bağlantı kontrolü (yazı yayınlanmaz):", ""];
  let sorun = 0;
  for (const [marka, bloglar] of Object.entries(blogAgi || {})) {
    if (marka.startsWith("_") || marka === "notlar" || typeof bloglar !== "object") continue;
    for (const [kanal, b] of Object.entries(bloglar)) {
      if (!SAGLAYICILAR[kanal]) continue;
      const ad = `${marka} · ${SAGLAYICILAR[kanal].ad} (${hostAl(b.adres)})`;
      if (!(bagli[marka] || []).includes(kanal)) {
        sorun++;
        satirlar.push(`❌ ${ad}: bağlı değil → ${await baglantiUret(env, koken, marka, kanal)}`);
        continue;
      }
      const j = await jetonVer(env, marka, kanal);
      const hata = j.hata ? `anahtar alınamadı (${j.hata})` : await sahiplikKontrol(kanal, j.erisim, b, { ek: j.ek });
      if (!hata) { satirlar.push(`✅ ${ad}`); continue; }
      sorun++;
      await env.KV.delete(`kanal:${marka}:${kanal}`);
      const hesap = String(b.hesap || "").split(" ")[0];
      satirlar.push(`❌ ${ad}: ${hata}`, `   ${hesap} hesabıyla giriş yapıp yeniden bağla → ${await baglantiUret(env, koken, marka, kanal)}`);
    }
  }
  satirlar.push("", sorun ? `${sorun} blog yeniden bağlanmalı. Bağlantılar 48 saat geçerli.` : "Hepsi doğru hesapla bağlı, yayına hazır.");
  return satirlar.join("\n");
}

// --- Çalıştırıcı uçları ----------------------------------------------------------
export async function bagliListe(env) {
  const liste = await env.KV.list({ prefix: "kanal:" });
  const sonuc = {};
  for (const k of liste.keys) {
    const [, marka, kanal] = k.name.split(":");
    (sonuc[marka] = sonuc[marka] || []).push(kanal);
  }
  return sonuc;
}

// POST /kanal/jeton {marka, kanal} → {erisim, ek}
export async function jetonVer(env, marka, kanal, simdi = Date.now()) {
  const ham = await env.KV.get(`kanal:${marka}:${kanal}`);
  if (!ham) return { hata: "bağlı değil" };
  const k = JSON.parse(await coz(env, ham));
  const s = SAGLAYICILAR[kanal];
  if (kanal === "wordpress") return { erisim: k.erisim, ek: k.ek };
  if (k.erisim && k.bitis && k.bitis - simdi > 120000) return { erisim: k.erisim, ek: k.ek };
  if (!k.yenileme) return { hata: "yenileme anahtarı yok; yeniden bağlanmalı" };
  const r = await fetch(s.jeton, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded", Accept: "application/json" },
    body: new URLSearchParams({ grant_type: "refresh_token", refresh_token: k.yenileme, client_id: env[s.kimlik], client_secret: env[s.sir] }),
  });
  const v = await r.json().catch(() => ({}));
  if (!r.ok || !v.access_token) return { hata: `yenilenemedi: ${v.error_description || v.error || r.status}` };
  k.erisim = v.access_token;
  k.bitis = simdi + Number(v.expires_in || 3000) * 1000;
  if (v.refresh_token) k.yenileme = v.refresh_token; // Tumblr her yenilemede yenisini verir
  await env.KV.put(`kanal:${marka}:${kanal}`, await sifrele(env, JSON.stringify(k)));
  return { erisim: k.erisim, ek: k.ek };
}

// Telegram /bloglari_bagla metni
export async function baglantiMesaji(env, koken, blogAgi) {
  const bagli = await bagliListe(env);
  const satirlar = ["🔗 Blog bağlantıları (48 saat geçerli). Her birine tıkla, açılan sayfada doğru hesabın açık olduğundan emin ol ve İzin ver'e bas.", ""];
  const eksikUygulama = [];
  for (const [kanal, s] of Object.entries(SAGLAYICILAR)) if (!env[s.kimlik] || !env[s.sir]) eksikUygulama.push(s.ad);
  for (const [marka, bloglar] of Object.entries(blogAgi || {})) {
    if (marka.startsWith("_") || marka === "notlar" || typeof bloglar !== "object") continue;
    satirlar.push(`— ${marka.toUpperCase()}`);
    for (const [kanal, b] of Object.entries(bloglar)) {
      if (!SAGLAYICILAR[kanal]) continue;
      const hesap = String(b.hesap || "").split(" ")[0];
      if ((bagli[marka] || []).includes(kanal)) satirlar.push(`✅ ${SAGLAYICILAR[kanal].ad}: bağlı`);
      else satirlar.push(`${SAGLAYICILAR[kanal].ad} (${hesap}): ${await baglantiUret(env, koken, marka, kanal)}`);
    }
    satirlar.push("");
  }
  if (eksikUygulama.length) satirlar.push(`⚠️ Henüz kurulmamış uygulama: ${eksikUygulama.join(", ")} — bu bağlantılar o kurulana kadar çalışmaz.`);
  return satirlar.join("\n");
}

// --- Şifreleme (AES-GCM, anahtar KAPI_SECRET'tan türetilir) ------------------------
async function anahtar(env) {
  const ozet = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(`${env.KAPI_SECRET}:kanal:v1`));
  return crypto.subtle.importKey("raw", ozet, "AES-GCM", false, ["encrypt", "decrypt"]);
}
export async function sifrele(env, metin) {
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const s = new Uint8Array(await crypto.subtle.encrypt({ name: "AES-GCM", iv }, await anahtar(env), new TextEncoder().encode(metin)));
  return `${b64url(iv)}.${b64url(s)}`;
}
export async function coz(env, ham) {
  const [iv, s] = String(ham).split(".");
  const d = await crypto.subtle.decrypt({ name: "AES-GCM", iv: b64urlCoz(iv) }, await anahtar(env), b64urlCoz(s));
  return new TextDecoder().decode(d);
}
async function imza(env, veri) {
  const k = await crypto.subtle.importKey("raw", new TextEncoder().encode(`${env.KAPI_SECRET}:oauth`), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return b64url(new Uint8Array(await crypto.subtle.sign("HMAC", k, new TextEncoder().encode(veri)))).slice(0, 43);
}

// --- Yardımcılar ------------------------------------------------------------------
function b64url(bayt) {
  let s = "";
  for (const b of bayt) s += String.fromCharCode(b);
  return btoa(s).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}
function b64urlCoz(s) {
  const t = String(s).replace(/-/g, "+").replace(/_/g, "/");
  return Uint8Array.from(atob(t + "===".slice((t.length + 3) % 4)), (c) => c.charCodeAt(0));
}
function rastgele(n) { return b64url(crypto.getRandomValues(new Uint8Array(n))); }
export function hostAl(u) {
  try { return new URL(u).host; } catch (e) { return ""; }
}
function esc(s) { return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); }
function sayfa(baslik, metin, status) {
  const html = `<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${esc(baslik)}</title><body style="font-family:system-ui,sans-serif;max-width:520px;margin:15vh auto;padding:0 20px;line-height:1.6"><h2>${esc(baslik)}</h2><p>${metin}</p></body></html>`;
  return new Response(html, { status, headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store", "Referrer-Policy": "no-referrer" } });
}
