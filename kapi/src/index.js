// ============================================================================
// AGENT MERKEZİ — KONTROL KAPISI (Cloudflare Worker)
//
// Görevleri:
//   1. Telegram kapısı: patronun mesajlarını ve onay düğmelerini 7/24 alır.
//   2. Saat: her 15 dakikada agent takvimini kontrol eder, zamanı gelen agent'ı başlatır.
//   3. Nöbetçi: zamanında bitmeyen işi fark eder, alarm verir.
//   4. Durum merkezi: DUR/DEVAM bayrağı, onay kuyruğu, agent nabızları (KV'de).
//
// Ortam değişkenleri (Cloudflare panelinde):
//   KV                   : KV namespace bağlantısı
//   TELEGRAM_BOT_TOKEN   : (gizli) BotFather'dan alınan jeton
//   TELEGRAM_CHAT_ID     : patronun Telegram chat ID'si
//   KAPI_SECRET          : (gizli) GitHub ile kapı arasındaki ortak parola
//   GITHUB_TOKEN         : (gizli) yalnızca bu depo için, Contents: Read and write izinli jeton
//   GITHUB_REPO          : "kullanici/agent-merkezi"
// ============================================================================

import { baglan, geriDonus, bagliListe, jetonVer, baglantiMesaji, kontrolMesaji, SAGLAYICILAR } from "./kanallar.js";

const TZ = "Europe/Bucharest";
const GUN_KODLARI = { Sun: "paz", Mon: "pzt", Tue: "sal", Wed: "car", Thu: "per", Fri: "cum", Sat: "cmt" };
const NOBET_GECIKME_DK = 90; // bu kadar dakikada bitmeyen iş için alarm
const ONAY_OMRU_SN = 7 * 86400;

export default {
  async fetch(request, env, ctx) {
    try {
      return await yonlendir(request, env, ctx);
    } catch (e) {
      return json({ hata: String(e && e.message ? e.message : e) }, 500);
    }
  },
  async scheduled(event, env, ctx) {
    ctx.waitUntil(saatTiki(env, new Date(event.scheduledTime)));
  },
};

// ---------------------------------------------------------------------------
// Yönlendirme
// ---------------------------------------------------------------------------
async function yonlendir(request, env, ctx) {
  const url = new URL(request.url);
  const yol = url.pathname.replace(/\/+$/, "") || "/";
  const yontem = request.method;

  if (yol === "/" && yontem === "GET") return new Response("Agent Merkezi kapısı çalışıyor.");

  // Blog bağlantı uygulamasının (Google/WordPress/Tumblr izin ekranı) herkese açık gizlilik sayfası.
  if (yol === "/gizlilik" && yontem === "GET") {
    return new Response(GIZLILIK_HTML, { headers: { "Content-Type": "text/html; charset=utf-8" } });
  }

  if (yol === "/telegram" && yontem === "POST") {
    const beklenen = await webhookSirri(env);
    if (request.headers.get("X-Telegram-Bot-Api-Secret-Token") !== beklenen) return json({ hata: "yetkisiz" }, 401);
    const guncelleme = await request.json();
    await telegramIsle(env, guncelleme, url.origin);
    return json({ ok: true });
  }

  if (yol === "/kurulum" && yontem === "GET") {
    if (url.searchParams.get("anahtar") !== env.KAPI_SECRET) return json({ hata: "yetkisiz" }, 401);
    return json(await kurulumYap(env, url.origin));
  }

  // Üretilen sosyal medya görselleri: herkese açık ama tahmin edilemez adres (Telegram ve Meta buradan okur).
  const gorselEslesme = yol.match(/^\/gorsel\/([a-f0-9]{32})\.jpg$/);
  if (gorselEslesme && (yontem === "GET" || yontem === "HEAD")) {
    const veri = await env.KV.get(`gorsel:${gorselEslesme[1]}`, { type: "arrayBuffer" });
    if (!veri) return new Response("bulunamadı", { status: 404 });
    return new Response(yontem === "HEAD" ? null : veri, {
      headers: { "Content-Type": "image/jpeg", "Cache-Control": "public, max-age=86400" },
    });
  }

  // Blog bağlantıları (OAuth): patronun tıkladığı imzalı bağlantı ve platformun geri dönüşü. Herkese açık ama
  // imzasız/süresi geçmiş istek hiçbir şey yapmaz; anahtarlar şifreli saklanır.
  if (yol === "/baglan" && yontem === "GET") return baglan(url, env, await blogAgiGetir(env).catch(() => ({})));
  if (yol === "/oauth/geri" && yontem === "GET") {
    return geriDonus(url, env, await blogAgiGetir(env).catch(() => ({})), (m) => yaz(env, m));
  }

  // Buradan sonrası yalnızca GitHub tarafındaki çalıştırıcı içindir.
  if (!yetkili(request, env)) return json({ hata: "yetkisiz" }, 401);

  // ChatGPT (Codex) oturumu: çalıştırıcının şifrelediği auth.json burada durur (kapı içeriği çözemez).
  if (yol === "/codex/auth" && yontem === "GET") return json({ veri: (await env.KV.get("codex:auth")) || "" });
  if (yol === "/codex/auth" && yontem === "POST") {
    const g = await request.json();
    if (typeof g.veri !== "string" || g.veri.length < 20 || g.veri.length > 200000) return json({ hata: "geçersiz" }, 400);
    await env.KV.put("codex:auth", g.veri);
    await env.KV.put("codex:auth-zaman", String(Date.now()));
    return json({ ok: true });
  }
  if (yol === "/codex/kilit" && yontem === "POST") {
    const g = await request.json();
    const mevcut = await env.KV.get("codex:kilit");
    if (mevcut && mevcut !== g.sahip) return json({ ok: false });
    await env.KV.put("codex:kilit", String(g.sahip || ""), { expirationTtl: 1200 });
    return json({ ok: true });
  }
  if (yol === "/codex/kilit-birak" && yontem === "POST") {
    const g = await request.json();
    if ((await env.KV.get("codex:kilit")) === g.sahip) await env.KV.delete("codex:kilit");
    return json({ ok: true });
  }

  if (yol === "/gorsel" && yontem === "POST") {
    const g = await request.json();
    let bayt;
    try { bayt = Uint8Array.from(atob(g.veri_b64 || ""), (c) => c.charCodeAt(0)); } catch (e) { return json({ hata: "geçersiz veri" }, 400); }
    if (bayt.length < 3 || bayt[0] !== 0xff || bayt[1] !== 0xd8) return json({ hata: "sadece JPEG kabul edilir" }, 400);
    if (bayt.length > 8 * 1024 * 1024) return json({ hata: "görsel 8 MB'tan büyük" }, 400);
    const id = [...crypto.getRandomValues(new Uint8Array(16))].map((b) => b.toString(16).padStart(2, "0")).join("");
    await env.KV.put(`gorsel:${id}`, bayt.buffer, { expirationTtl: 90 * 86400 });
    return json({ url: `${url.origin}/gorsel/${id}.jpg` });
  }

  if (yol === "/durum" && yontem === "GET") return json(await durumOzeti(env));

  // Blog kanalları: hangileri bağlı + yayın anında kısa ömürlü erişim anahtarı (kalıcı anahtar kapıdan çıkmaz).
  if (yol === "/kanal/liste" && yontem === "GET") return json(await bagliListe(env));
  if (yol === "/kanal/jeton" && yontem === "POST") {
    const g = await request.json();
    if (!SAGLAYICILAR[g.kanal] || !/^[a-z0-9-]+$/.test(String(g.marka || ""))) return json({ hata: "geçersiz" }, 400);
    const v = await jetonVer(env, g.marka, g.kanal);
    return json(v, v.hata ? 409 : 200);
  }

  if (yol === "/nabiz" && yontem === "POST") {
    const g = await request.json();
    if (!g.agent) return json({ hata: "agent gerekli" }, 400);
    await env.KV.put(`nabiz:${g.agent}`, JSON.stringify({
      zaman: Date.now(),
      basarili: !!g.basarili,
      gorev: kisalt(g.gorev || "", 60),
      ozet: kisalt(g.ozet || "", 300),
    }));
    return json({ ok: true });
  }

  if (yol === "/onay" && yontem === "POST") {
    const g = await request.json();
    const kayit = await onayOlustur(env, g);
    return json({ id: kayit.id });
  }

  const onayEslesme = yol.match(/^\/onay\/([a-f0-9]{8})(\/sonuc)?$/);
  if (onayEslesme) {
    const id = onayEslesme[1];
    const kayit = await onayGetir(env, id);
    if (!kayit) return json({ hata: "bulunamadı" }, 404);
    if (!onayEslesme[2] && yontem === "GET") return json(kayit);
    if (onayEslesme[2] && yontem === "POST") {
      const g = await request.json();
      kayit.durum = g.durum || kayit.durum;
      kayit.sonuc = kisalt(g.aciklama || "", 500);
      kayit.sonuc_zamani = Date.now();
      await onayKaydet(env, kayit);
      return json({ ok: true });
    }
  }

  return json({ hata: "bulunamadı" }, 404);
}

// ---------------------------------------------------------------------------
// Telegram
// ---------------------------------------------------------------------------
async function telegramIsle(env, g, koken = "") {
  if (g.callback_query) return dugmeIsle(env, g.callback_query);
  const m = g.message;
  if (!m || !m.chat) return;
  const chatId = m.chat.id;
  const metin = (m.text || m.caption || "").trim();

  // İlk kurulum: chat ID henüz girilmediyse kişiye kendi ID'sini söyle.
  if (!env.TELEGRAM_CHAT_ID) {
    await tg(env, "sendMessage", {
      chat_id: chatId,
      text: `Merhaba! Chat ID'niz: ${chatId}\nBu sayıyı Cloudflare'de TELEGRAM_CHAT_ID olarak girin.`,
    });
    return;
  }
  if (!sahipMi(env, chatId)) return; // yabancılar sessizce yok sayılır
  if (!metin) {
    await yaz(env, "Şimdilik sadece yazılı mesajları anlıyorum.");
    return;
  }

  const buyuk = metin.toLocaleUpperCase("tr-TR");
  if (buyuk === "DUR") return komutDur(env);
  if (buyuk === "DEVAM") return komutDevam(env);

  if (metin.startsWith("/")) {
    const parcalar = metin.split(/\s+/);
    const komut = parcalar[0].split("@")[0].toLowerCase();
    const arguman = parcalar.slice(1);
    switch (komut) {
      case "/start":
      case "/yardim": return yaz(env, YARDIM_METNI);
      case "/durum": return komutDurum(env);
      case "/dur": return komutDur(env);
      case "/devam": return komutDevam(env);
      case "/onaylar": return komutOnaylar(env);
      case "/feed_kontrol": {
        const ok = await dagit(env, "feed-kontrol", {});
        return yaz(env, ok ? "📦 Ürün listeleri kontrol ediliyor..." : "⚠️ Başlatılamadı.");
      }
      case "/meta_kontrol": {
        const ok = await dagit(env, "meta-kontrol", {});
        return yaz(env, ok ? "🔎 Facebook/Instagram bağlantısı kontrol ediliyor (paylaşım yapılmaz)..." : "⚠️ Başlatılamadı.");
      }
      case "/chatgpt_bagla": {
        const ok = await dagit(env, "codex-giris", {});
        return yaz(env, ok ? "🔗 ChatGPT bağlantısı hazırlanıyor. 1-2 dakika içinde giriş linki ve kod gelecek."
                           : "⚠️ Başlatılamadı (GitHub'a ulaşılamadı). Biraz sonra tekrar deneyin.");
      }
      case "/bloglari_bagla": {
        if (!koken) return yaz(env, "⚠️ Kapı adresi bulunamadı.");
        return yaz(env, await baglantiMesaji(env, koken, await blogAgiGetir(env)));
      }
      case "/bloglari_kontrol": {
        if (!koken) return yaz(env, "⚠️ Kapı adresi bulunamadı.");
        return yaz(env, await kontrolMesaji(env, koken, await blogAgiGetir(env)));
      }
      case "/temizle": {
        const n = await eskiOnaylariTemizle(env, 2);
        return yaz(env, n ? `🧹 2 saatten eski ${n} bekleyen iş kuyruktan kaldırıldı ve kartları silindi (yayınlanmayacaklar).` : "🧹 Temizlenecek eski iş yok.");
      }
      case "/tekrar_dene": return komutTekrarDene(env);
      case "/agentlar": return komutAgentlar(env);
      case "/calistir": return komutCalistir(env, arguman);
      case "/iptal": {
        await env.KV.delete("duzeltme_bekleyen");
        return yaz(env, "Tamam, bekleyen düzeltme iptal edildi.");
      }
      default: return yaz(env, "Bu komutu tanımıyorum. /yardim yazabilirsiniz.");
    }
  }

  // Düzeltme notu bekleniyorsa bu mesaj o nottur.
  const bekleyen = await env.KV.get("duzeltme_bekleyen");
  if (bekleyen) {
    await env.KV.delete("duzeltme_bekleyen");
    const kayit = await onayGetir(env, bekleyen);
    if (kayit) {
      kayit.durum = "duzeltiliyor";
      kayit.duzeltme_notu = kisalt(metin, 1500);
      await onayKaydet(env, kayit);
      const ok = await dagit(env, "onay-sonucu", { onay_id: bekleyen, karar: "duzelt", not: kisalt(metin, 1500) });
      return yaz(env, ok ? `✏️ Not iletildi. ${kayit.agent_ad || kayit.agent} taslağı düzeltip yeniden onaya sunacak.`
                         : "⚠️ Not iletilemedi (GitHub'a ulaşılamadı). Biraz sonra tekrar deneyin.");
    }
  }

  // Açık iş isteği mi? ("sosyal medya hazırla", "emmar için paylaşım üret", "siteleri kontrol et")
  // → Yönetici'yi beklemeden ilgili agent hemen başlar. Soru, ayar, olumsuz cümle → Yönetici'ye gider.
  const istek = serbestKomutAnla(metin);
  if (istek) {
    if ((await durumGetir(env)).durduruldu) return yaz(env, "🔴 Sistem durdurulmuş. Önce DEVAM yazın.");
    let a = null;
    try { a = ((await agentlariGetir(env)).agents || {})[istek.agent]; } catch (e) { a = null; }
    if (a && a.aktif) {
      const varsayilan = a.takvim && a.takvim[0] ? a.takvim[0].gorev : "manuel";
      const gorev = kisalt(`${varsayilan} · patronun isteği: "${metin}"`, 300);
      const ok = await dagit(env, "agent-calistir", { agent: istek.agent, gorev, kaynak: "manuel" });
      return yaz(env, ok ? `▶️ ${a.ad} başladı.
İsteğiniz: "${kisalt(metin, 200)}"
Sonuç birkaç dakika içinde gelecek.`
                         : "⚠️ Başlatılamadı (GitHub'a ulaşılamadı). Biraz sonra tekrar deneyin.");
    }
  }

  // Diğer her şey Yönetici'ye gider.
  const ok = await dagit(env, "mesaj", { metin: kisalt(metin, 3000), mesaj_id: m.message_id });
  await yaz(env, ok ? "⏳ Yönetici'ye iletildi, birazdan cevap gelecek."
                    : "⚠️ Mesaj iletilemedi (GitHub'a ulaşılamadı). Biraz sonra tekrar deneyin.");
}

// --- Serbest yazılı komut tanıma (yapay zekâ değil, sabit kurallar; emin değilse null → Yönetici) ---
function sadeTr(metin) {
  return metin.toLocaleLowerCase("tr-TR")
    .replace(/ı/g, "i").replace(/ş|ș|ş/g, "s").replace(/ğ/g, "g").replace(/ü/g, "u").replace(/ö/g, "o")
    .replace(/ç/g, "c").replace(/ț|ţ/g, "t").replace(/ă|â/g, "a").replace(/î/g, "i")
    .normalize("NFKD").replace(/[\u0300-\u036f]/g, "");
}
const SERBEST_AGENTLAR = [
  ["sosyal-medya", /sosyal medya|paylasim|\bpost|instagram|facebook|gonderi/],
  ["site-sagligi", /site sagli|siteleri? kontrol|site kontrol|siteler(i)? (acik|calisiyor)/],
  ["seo-analist", /\bseo\b|anahtar kelime|siralama/],
  ["rakip-takip", /rakip/],
  ["blog-yazari", /\bblog/],
];
const SERBEST_EYLEM = /(hazirla|uret|olustur|calistir|baslat|kontrol et|yaz\b|yazsin|yap\b|yapsin|cikar\b|cikart|getir|bak\b|baksin)/;
const SERBEST_OLUMSUZ = /(hazirla|uret|olustur|calistir|baslat|yaz|yap|cikar|getir|bak)(ma|me)\w*|durdur|iptal|kapat|sil\b|kaldir|degistir|\bayar|saat|seviye|\baktif|pasif/;
const SERBEST_SORU = /\?|\bnasil\b|\bne durumda|\bneden\b|\bniye\b|\bkac\b|\bhangi\b|\b(mi|mu)(\b|sin|yim|yiz|dir)|\bne zaman/;

export function serbestKomutAnla(metin) {
  const s = sadeTr(metin || "").trim();
  if (!s || s.length > 400) return null;
  if (SERBEST_SORU.test(s) || SERBEST_OLUMSUZ.test(s) || !SERBEST_EYLEM.test(s)) return null;
  const bulunan = SERBEST_AGENTLAR.filter(([, re]) => re.test(s)).map(([ad]) => ad);
  return bulunan.length === 1 ? { agent: bulunan[0] } : null;
}

const YARDIM_METNI = [
  "🧭 Agent Merkezi",
  "",
  "Normal yazın: mesajınız Yönetici'ye gider ve size cevap verir.",
  "İş isteklerini de düz yazabilirsiniz, ilgili agent hemen başlar:",
  "• \"sosyal medya hazırla\" · \"emmar için paylaşım üret\" · \"siteleri kontrol et\"",
  "",
  "Hızlı komutlar:",
  "/durum — sistem durumu ve son çalışmalar",
  "/onaylar — onay bekleyen işler",
  "/agentlar — ekip ve takvim",
  "/calistir <agent> — bir agent'ı hemen çalıştır",
  "/dur veya DUR — bütün agent'ları durdur",
  "/devam veya DEVAM — yeniden başlat",
  "/iptal — bekleyen düzeltme notunu iptal et",
  "/chatgpt_bagla — görseller için ChatGPT hesabını bağla (bir kere)",
  "/meta_kontrol — Facebook/Instagram bağlantısını paylaşmadan dene",
  "/feed_kontrol — sitelerin ürün listeleri okunabiliyor mu",
  "/bloglari_bagla — 9 blogun otomatik yayın izinlerini ver (bir kere)",
  "/bloglari_kontrol — blog bağlantıları doğru hesapla mı, yayın yapabilir mi kontrol et",
  "/tekrar_dene — onayladığın ama hata alan işleri (ör. blog yayını) aynı içerikle yeniden uygula",
  "/temizle — 2 saatten eski bekleyen onayları kuyruktan kaldır (20 saati geçenler zaten kendiliğinden kalkar)",
].join("\n");

async function komutDurum(env) {
  const d = await durumOzeti(env);
  const satirlar = [];
  satirlar.push(d.durduruldu ? `🔴 Sistem DURDURULDU (${saatYaz(d.durdurma_zamani)})` : "🟢 Sistem çalışıyor");
  satirlar.push(`📥 Bekleyen onay: ${d.bekleyen_onaylar.length}`);
  const nabizlar = Object.entries(d.nabizlar);
  if (nabizlar.length) {
    satirlar.push("", "Son çalışmalar:");
    for (const [ad, n] of nabizlar) {
      satirlar.push(`${n.basarili ? "✅" : "❌"} ${ad} — ${saatYaz(n.zaman)}${n.gorev ? " · " + n.gorev : ""}`);
    }
  } else {
    satirlar.push("", "Henüz kayıtlı çalışma yok.");
  }
  return yaz(env, satirlar.join("\n"));
}

async function komutDur(env) {
  await env.KV.put("durum", JSON.stringify({ durduruldu: true, zaman: Date.now() }));
  return yaz(env, "🔴 Bütün agent'lar durduruldu. Takvimli işler çalışmayacak, onaylar uygulanmayacak.\nYeniden başlatmak için DEVAM yazın.");
}

async function komutDevam(env) {
  await env.KV.put("durum", JSON.stringify({ durduruldu: false, zaman: Date.now() }));
  return yaz(env, "🟢 Sistem yeniden çalışıyor.");
}

async function komutOnaylar(env) {
  const d = await durumOzeti(env);
  if (!d.bekleyen_onaylar.length) return yaz(env, "Onay bekleyen iş yok. 👍");
  // En yeniler önce; hepsi tek listede görünsün, düğmeli kartlar en yeni 10 için gelsin.
  const liste = [...d.bekleyen_onaylar].sort((a, b) => (b.zaman || 0) - (a.zaman || 0));
  const saat = (z) => z ? new Date(z).toLocaleString("tr-TR", { timeZone: "Europe/Bucharest", day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" }) : "?";
  await yaz(env, [`📥 Onay bekleyen ${liste.length} iş (en yeni önce):`, ...liste.map((o, i) => `${i + 1}. ${saat(o.zaman)} · ${o.baslik}`),
    liste.length > 10 ? "\nDüğmeli kartlar en yeni 10 iş için geliyor." : ""].join("\n"));
  for (const o of liste.slice(0, 10).reverse()) {
    const kayit = await onayGetir(env, o.id);
    if (kayit) await onayMesajiGonder(env, kayit, true);
  }
}

async function komutAgentlar(env) {
  let kayit;
  try { kayit = await agentlariGetir(env); } catch (e) { return yaz(env, "⚠️ Agent listesi okunamadı: " + e.message); }
  const satirlar = ["👥 Ekip:"];
  for (const [ad, a] of Object.entries(kayit.agents || {})) {
    const takvim = (a.takvim || []).map((t) => `${t.saat} ${t.gunler}`).join(", ") || "takvim yok";
    satirlar.push(`${a.aktif ? "🟢" : "⚪️"} ${a.ad} (${ad}) — seviye ${a.seviye} — ${takvim}`);
  }
  satirlar.push("", "Seviye: 0 rapor · 1 taslak+onay · 2 otomatik");
  return yaz(env, satirlar.join("\n"));
}

async function komutCalistir(env, arguman) {
  const ad = (arguman[0] || "").toLowerCase();
  if (!ad) return yaz(env, "Kullanım: /calistir <agent> [görev]\nÖrnek: /calistir site-sagligi");
  if ((await durumGetir(env)).durduruldu) return yaz(env, "🔴 Sistem durdurulmuş. Önce DEVAM yazın.");
  let kayit;
  try { kayit = await agentlariGetir(env); } catch (e) { return yaz(env, "⚠️ Agent listesi okunamadı: " + e.message); }
  const a = (kayit.agents || {})[ad];
  if (!a) return yaz(env, `"${ad}" adında agent yok. /agentlar ile listeye bakın.`);
  const gorev = arguman.slice(1).join(" ") || (a.takvim && a.takvim[0] ? a.takvim[0].gorev : "manuel");
  const ok = await dagit(env, "agent-calistir", { agent: ad, gorev, kaynak: "manuel" });
  return yaz(env, ok ? `▶️ ${a.ad} başlatıldı (${gorev}).` : "⚠️ Başlatılamadı (GitHub'a ulaşılamadı).");
}

async function dugmeIsle(env, cq) {
  const cevapla = (text) => tg(env, "answerCallbackQuery", { callback_query_id: cq.id, text });
  if (!sahipMi(env, cq.from && cq.from.id)) return cevapla("Yetkiniz yok.");
  const [tur, id, karar] = String(cq.data || "").split("|");
  if (tur === "x") return cevapla("Bu iş sonuçlandı.");
  if (tur !== "o" || !id) return cevapla("Geçersiz düğme.");

  const kayit = await onayGetir(env, id);
  if (!kayit) return cevapla("Bu onayın süresi dolmuş.");
  if (kayit.durum === "planlandi" && karar === "h") {
    kayit.durum = "reddedildi";
    if (cq.message && !(kayit.mesajlar || []).includes(cq.message.message_id)) kayit.mesajlar = [...(kayit.mesajlar || []), cq.message.message_id];
    await kartlariSil(env, kayit);
    await onayKaydet(env, kayit);
    await env.KV.delete(`plan:${id}`);
    await dagit(env, "onay-sonucu", { onay_id: id, karar: "hayir" });
    return cevapla("Planlı paylaşım iptal edildi");
  }
  if (kayit.durum !== "bekliyor") return cevapla(`Bu iş zaten sonuçlanmış: ${kayit.durum}`);
  if ((await durumGetir(env)).durduruldu && karar === "e") return cevapla("Sistem durdurulmuş. Önce DEVAM yazın.");

  const mesaj = cq.message;
  // Karar verilen işin kartı sohbetten kalkar (sonuç ayrıca "Uygulandı" mesajıyla gelir).
  const dugmeleriKaldir = async () => {
    if (mesaj && !(kayit.mesajlar || []).includes(mesaj.message_id)) {
      kayit.mesajlar = [...(kayit.mesajlar || []), mesaj.message_id];
    }
    await kartlariSil(env, kayit);
    await onayKaydet(env, kayit);
  };

  if (karar === "e" && kayit.paylasim_saati) {
    // En etkili saate kadar beklet: saati geçtiyse hemen paylaşılır.
    const z = yerelZaman(new Date());
    if (z.dakika < dakikaya(kayit.paylasim_saati)) {
      kayit.durum = "planlandi";
      kayit.plan = { tarih: z.tarih, saat: kayit.paylasim_saati };
      await onayKaydet(env, kayit);
      await env.KV.put(`plan:${id}`, "1", { metadata: kayit.plan, expirationTtl: 3 * 86400 });
      if (mesaj && !(kayit.mesajlar || []).includes(mesaj.message_id)) kayit.mesajlar = [...(kayit.mesajlar || []), mesaj.message_id];
      await planSatiriBirak(env, kayit);
      await onayKaydet(env, kayit);
      return cevapla(`${kayit.paylasim_saati}'da paylaşılacak`);
    }
  }
  if (karar === "e") {
    kayit.durum = "onaylandi";
    await onayKaydet(env, kayit);
    const ok = await dagit(env, "onay-sonucu", { onay_id: id, karar: "evet" });
    if (!ok) {
      kayit.durum = "bekliyor";
      await onayKaydet(env, kayit);
      return cevapla("GitHub'a ulaşılamadı, tekrar deneyin.");
    }
    await dugmeleriKaldir();
    return cevapla("Onaylandı");
  }
  if (karar === "h") {
    kayit.durum = "reddedildi";
    await onayKaydet(env, kayit);
    await dagit(env, "onay-sonucu", { onay_id: id, karar: "hayir" });
    await dugmeleriKaldir();
    return cevapla("İptal edildi");
  }
  if (karar === "d") {
    kayit.durum = "duzeltme_bekliyor";
    await onayKaydet(env, kayit);
    await env.KV.put("duzeltme_bekleyen", id, { expirationTtl: 86400 });
    await dugmeleriKaldir();
    await yaz(env, "✏️ Ne değişsin? Bir sonraki mesajınız düzeltme notu olarak iletilecek. (Vazgeçmek için /iptal)");
    return cevapla("Notunuzu yazın");
  }
  return cevapla("Geçersiz düğme.");
}

// ---------------------------------------------------------------------------
// Onay kuyruğu
// ---------------------------------------------------------------------------
async function onayOlustur(env, g) {
  if (!g || !g.agent || !g.baslik) throw new Error("agent ve baslik gerekli");
  const id = rastgeleId();
  const kayit = {
    id,
    agent: String(g.agent),
    agent_ad: kisalt(g.agent_ad || g.agent, 40),
    baslik: kisalt(g.baslik, 120),
    ozet: kisalt(g.ozet || "", 600),
    icerik: kisalt(g.icerik || "", 3200),
    foto_url: g.foto_url && /^https:\/\//.test(g.foto_url) ? g.foto_url : null,
    eylem: g.eylem || null,
    kaynak_dosya: g.kaynak_dosya || null,
    paylasim_saati: /^\d{2}:\d{2}$/.test(g.paylasim_saati || "") ? g.paylasim_saati : null,
    durum: "bekliyor",
    zaman: Date.now(),
  };
  await onayKaydet(env, kayit);
  await onayMesajiGonder(env, kayit, false);
  return kayit;
}

async function onayMesajiGonder(env, kayit, hatirlatma) {
  const satirlar = [
    `${hatirlatma ? "🔁" : "🟡"} <b>ONAY BEKLİYOR</b> — ${esc(kayit.agent_ad)}`,
    `<b>${esc(kayit.baslik)}</b>`,
  ];
  if (kayit.paylasim_saati) satirlar.push(`⏰ Onaylarsan ${kayit.paylasim_saati}'da paylaşılır (saat geçtiyse hemen).`);
  if (kayit.ozet) satirlar.push("", esc(kayit.ozet));
  if (kayit.icerik) satirlar.push("", "<i>İçerik:</i>", esc(kayit.icerik));
  const metin = kisalt(satirlar.join("\n"), 4000);
  const klavye = { inline_keyboard: [[
    { text: "✅ Onayla", callback_data: `o|${kayit.id}|e` },
    { text: "✏️ Düzelt", callback_data: `o|${kayit.id}|d` },
    { text: "❌ İptal", callback_data: `o|${kayit.id}|h` },
  ]] };
  await kartlariSil(env, kayit); // aynı işin eski kartı (hatırlatma/listeleme) sohbette ikinci kez durmasın
  const ids = [];
  if (kayit.foto_url) {
    const f = await tg(env, "sendPhoto", { chat_id: env.TELEGRAM_CHAT_ID, photo: kayit.foto_url, caption: kisalt(kayit.baslik, 900) });
    if (f && f.result && f.result.message_id) ids.push(f.result.message_id);
  }
  const m = await tg(env, "sendMessage", { chat_id: env.TELEGRAM_CHAT_ID, text: metin, parse_mode: "HTML", reply_markup: klavye, disable_web_page_preview: true });
  if (m && m.result && m.result.message_id) ids.push(m.result.message_id);
  kayit.mesajlar = ids;
  await onayKaydet(env, kayit);
}

// Sohbeti temiz tutmak için: karar verilen / süresi dolan işin kartlarını siler.
async function kartlariSil(env, kayit) {
  for (const mid of kayit.mesajlar || []) {
    await tg(env, "deleteMessage", { chat_id: env.TELEGRAM_CHAT_ID, message_id: mid });
  }
  kayit.mesajlar = [];
}

// Planlanan paylaşım: büyük kart yerine tek satır + Vazgeç düğmesi kalır.
async function planSatiriBirak(env, kayit) {
  await kartlariSil(env, kayit);
  const m = await tg(env, "sendMessage", {
    chat_id: env.TELEGRAM_CHAT_ID, text: `⏰ ${kayit.paylasim_saati}'da paylaşılacak: ${kayit.baslik}`,
    reply_markup: { inline_keyboard: [[{ text: "❌ Vazgeç", callback_data: `o|${kayit.id}|h` }]] },
  });
  if (m && m.result && m.result.message_id) kayit.mesajlar = [m.result.message_id];
}

// Bekleyen iş belli bir süreden eskiyse kuyruktan düşer (eski görsel/fiyat yayına çıkmasın, sohbet şişmesin).
const ONAY_ZAMAN_ASIMI_SAAT = 20;
async function eskiOnaylariTemizle(env, saat = ONAY_ZAMAN_ASIMI_SAAT) {
  const sinir = Date.now() - saat * 3600 * 1000;
  const liste = await env.KV.list({ prefix: "onay:" });
  let sayi = 0;
  for (const k of liste.keys) {
    const md = k.metadata || {};
    if (md.durum !== "bekliyor" || !md.zaman || md.zaman > sinir) continue;
    const kayit = await onayGetir(env, k.name.slice(5));
    if (!kayit || kayit.durum !== "bekliyor") continue;
    await kartlariSil(env, kayit);
    kayit.durum = "suresi_doldu";
    await onayKaydet(env, kayit);
    sayi++;
  }
  return sayi;
}

// Patronun ONAYLADIĞI ama uygulanırken hata alan işleri (ör. blog bağlantısı düzeltildikten sonra) aynı içerikle
// yeniden uygular. Onaylanmamış hiçbir şeye dokunmaz.
async function komutTekrarDene(env) {
  const liste = await env.KV.list({ prefix: "onay:" });
  const sinir = Date.now() - 48 * 3600 * 1000;
  const denenen = [];
  for (const k of liste.keys) {
    const md = k.metadata || {};
    if (md.durum !== "hata" || (md.zaman && md.zaman < sinir)) continue;
    const kayit = await onayGetir(env, k.name.slice(5));
    if (!kayit || kayit.durum !== "hata") continue;
    kayit.durum = "onaylandi";
    await onayKaydet(env, kayit);
    if (await dagit(env, "onay-sonucu", { onay_id: kayit.id, karar: "evet" })) denenen.push(kayit.baslik);
    else { kayit.durum = "hata"; await onayKaydet(env, kayit); }
  }
  return yaz(env, denenen.length
    ? `🔁 Onaylanmış ama hata almış ${denenen.length} iş yeniden uygulanıyor:\n• ${denenen.join("\n• ")}\nSonuç birazdan gelecek.`
    : "Yeniden denenecek (onaylanmış ama hata almış) iş yok.");
}

async function onayGetir(env, id) {
  const ham = await env.KV.get(`onay:${id}`);
  return ham ? JSON.parse(ham) : null;
}

async function onayKaydet(env, kayit) {
  await env.KV.put(`onay:${kayit.id}`, JSON.stringify(kayit), {
    expirationTtl: ONAY_OMRU_SN,
    metadata: { durum: kayit.durum, agent: kayit.agent, baslik: kayit.baslik, zaman: kayit.zaman },
  });
}

// ---------------------------------------------------------------------------
// Durum
// ---------------------------------------------------------------------------
async function durumGetir(env) {
  const ham = await env.KV.get("durum");
  return ham ? JSON.parse(ham) : { durduruldu: false };
}

async function durumOzeti(env) {
  const durum = await durumGetir(env);
  const bekleyen_onaylar = [];
  const liste = await env.KV.list({ prefix: "onay:" });
  for (const k of liste.keys) {
    const md = k.metadata || {};
    if (md.durum === "bekliyor" || md.durum === "duzeltme_bekliyor") {
      bekleyen_onaylar.push({ id: k.name.slice(5), agent: md.agent, baslik: md.baslik, zaman: md.zaman, durum: md.durum });
    }
  }
  bekleyen_onaylar.sort((a, b) => (a.zaman || 0) - (b.zaman || 0));
  const nabizlar = {};
  const nliste = await env.KV.list({ prefix: "nabiz:" });
  for (const k of nliste.keys) {
    const ham = await env.KV.get(k.name);
    if (ham) nabizlar[k.name.slice(6)] = JSON.parse(ham);
  }
  return { durduruldu: !!durum.durduruldu, durdurma_zamani: durum.zaman || null, bekleyen_onaylar, nabizlar };
}

// ---------------------------------------------------------------------------
// Saat ve nöbetçi (her 15 dakikada bir)
// ---------------------------------------------------------------------------
export async function saatTiki(env, simdi) {
  const z = yerelZaman(simdi);
  let kayit;
  try {
    kayit = await agentlariGetir(env);
  } catch (e) {
    await alarmBirKez(env, `alarm:github-okuma:${z.tarih}:${z.saat.slice(0, 2)}`,
      `⚠️ Kapı, GitHub'dan agent listesini okuyamadı: ${e.message}`);
    return { hata: e.message };
  }
  const durum = await durumGetir(env);
  const baslatilan = [];

  // 0) Saati gelen planlı paylaşımlar
  if (!durum.durduruldu) {
    const planlar = await env.KV.list({ prefix: "plan:" });
    for (const k of planlar.keys) {
      const p = k.metadata || {};
      const vakti = p.tarih < z.tarih || (p.tarih === z.tarih && z.dakika >= dakikaya(p.saat || "00:00"));
      if (!vakti) continue;
      const id = k.name.slice(5);
      const kayit = await onayGetir(env, id);
      if (!kayit || kayit.durum !== "planlandi") { await env.KV.delete(k.name); continue; }
      kayit.durum = "onaylandi";
      await kartlariSil(env, kayit);
      await onayKaydet(env, kayit);
      if (await dagit(env, "onay-sonucu", { onay_id: id, karar: "evet" })) {
        await env.KV.delete(k.name);
        baslatilan.push(`paylasim:${id}`);
      } else {
        kayit.durum = "planlandi";
        await onayKaydet(env, kayit);
      }
    }
  }

  try { await eskiOnaylariTemizle(env); } catch (e) { /* temizlik başarısız olsa da takvim çalışsın */ }

  for (const [ad, a] of Object.entries(kayit.agents || {})) {
    if (!a.aktif) continue;
    for (const t of a.takvim || []) {
      const anahtar = `calisti:${ad}:${z.tarih}:${t.saat}`;

      // 1) Zamanı geldiyse başlat
      if (!durum.durduruldu && t.saat === z.dilim && gunUyar(t.gunler, z.gun)) {
        if (!(await env.KV.get(anahtar))) {
          const ok = await dagit(env, "agent-calistir", { agent: ad, gorev: t.gorev, kaynak: "takvim" });
          if (ok) {
            await env.KV.put(anahtar, JSON.stringify({ zaman: simdi.getTime() }), { expirationTtl: 3 * 86400 });
            baslatilan.push(ad);
          } else {
            await alarmBirKez(env, `alarm:baslatma:${ad}:${z.tarih}:${t.saat}`,
              `⚠️ ${a.ad} (${t.saat}) başlatılamadı: GitHub'a ulaşılamadı.`);
          }
        }
      }

      // 2) Nöbet: başlatılmış ama zamanında bitmemiş iş var mı?
      const dilimDk = dakikaya(t.saat);
      const gecen = z.dakika - dilimDk;
      if (gecen >= NOBET_GECIKME_DK && gecen < NOBET_GECIKME_DK + 6 * 60) {
        const calisti = await env.KV.get(anahtar);
        if (calisti) {
          const baslama = JSON.parse(calisti).zaman;
          const nabizHam = await env.KV.get(`nabiz:${ad}`);
          const nabiz = nabizHam ? JSON.parse(nabizHam) : null;
          if (!nabiz || nabiz.zaman < baslama) {
            await alarmBirKez(env, `alarm:gecikme:${ad}:${z.tarih}:${t.saat}`,
              `⚠️ ${a.ad}, ${t.saat} işini ${NOBET_GECIKME_DK} dakikada bitirmedi. GitHub > Actions sayfasına bakmak gerekebilir.`);
          }
        }
      }
    }
  }
  return { baslatilan };
}

export function gunUyar(gunler, gun) {
  if (!gunler || gunler === "her-gun") return true;
  return String(gunler).split(",").map((s) => s.trim().toLowerCase()).includes(gun);
}

export function yerelZaman(tarih) {
  const parcalar = Object.fromEntries(
    new Intl.DateTimeFormat("en-US", {
      timeZone: TZ, year: "numeric", month: "2-digit", day: "2-digit",
      hour: "2-digit", minute: "2-digit", weekday: "short", hourCycle: "h23",
    }).formatToParts(tarih).map((p) => [p.type, p.value])
  );
  const saat = Number(parcalar.hour);
  const dakika = Number(parcalar.minute);
  const dilimDakika = Math.floor(dakika / 15) * 15;
  return {
    tarih: `${parcalar.year}-${parcalar.month}-${parcalar.day}`,
    saat: `${pad(saat)}:${pad(dakika)}`,
    dilim: `${pad(saat)}:${pad(dilimDakika)}`,
    gun: GUN_KODLARI[parcalar.weekday],
    dakika: saat * 60 + dakika,
  };
}

function dakikaya(hhmm) {
  const [s, d] = String(hhmm).split(":").map(Number);
  return s * 60 + d;
}

async function alarmBirKez(env, anahtar, metin) {
  if (await env.KV.get(anahtar)) return;
  await env.KV.put(anahtar, "1", { expirationTtl: 2 * 86400 });
  await yaz(env, metin);
}

// ---------------------------------------------------------------------------
// GitHub
// ---------------------------------------------------------------------------
async function dagit(env, olay, yuk) {
  const r = await fetch(`https://api.github.com/repos/${env.GITHUB_REPO}/dispatches`, {
    method: "POST",
    headers: githubBasliklari(env),
    body: JSON.stringify({ event_type: olay, client_payload: yuk }),
  });
  return r.status === 204;
}

async function agentlariGetir(env) {
  const r = await fetch(`https://api.github.com/repos/${env.GITHUB_REPO}/contents/config/agents.json`, {
    headers: { ...githubBasliklari(env), Accept: "application/vnd.github.raw+json" },
  });
  if (!r.ok) throw new Error(`GitHub ${r.status}`);
  return JSON.parse(await r.text());
}

async function blogAgiGetir(env) {
  const r = await fetch(`https://api.github.com/repos/${env.GITHUB_REPO}/contents/config/blog-agi.json`, {
    headers: { ...githubBasliklari(env), Accept: "application/vnd.github.raw+json" },
  });
  if (!r.ok) throw new Error(`GitHub ${r.status}`);
  return JSON.parse(await r.text());
}

function githubBasliklari(env) {
  return {
    Authorization: `Bearer ${env.GITHUB_TOKEN}`,
    Accept: "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "agent-merkezi-kapi",
    "Content-Type": "application/json",
  };
}

// ---------------------------------------------------------------------------
// Kurulum: Telegram webhook ve komut menüsü
// ---------------------------------------------------------------------------
async function kurulumYap(env, koken) {
  const webhook = await tg(env, "setWebhook", {
    url: `${koken}/telegram`,
    secret_token: await webhookSirri(env),
    allowed_updates: ["message", "callback_query"],
    drop_pending_updates: true,
  });
  const komutlar = await tg(env, "setMyCommands", {
    commands: [
      { command: "durum", description: "Sistem durumu" },
      { command: "onaylar", description: "Onay bekleyen işler" },
      { command: "agentlar", description: "Ekip ve takvim" },
      { command: "calistir", description: "Bir agent'ı hemen çalıştır" },
      { command: "dur", description: "Bütün agent'ları durdur" },
      { command: "devam", description: "Yeniden başlat" },
      { command: "yardim", description: "Yardım" },
    ],
  });
  return { webhook, komutlar, not: "Şimdi Telegram'da botunuza /start yazın." };
}

// ---------------------------------------------------------------------------
// Yardımcılar
// ---------------------------------------------------------------------------
async function tg(env, yontem, govde) {
  const r = await fetch(`https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/${yontem}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(govde),
  });
  return r.json().catch(() => ({ ok: false }));
}

function yaz(env, metin) {
  return tg(env, "sendMessage", { chat_id: env.TELEGRAM_CHAT_ID, text: kisalt(metin, 4000), disable_web_page_preview: true });
}

function sahipMi(env, id) {
  return id !== undefined && id !== null && String(id) === String(env.TELEGRAM_CHAT_ID);
}

function yetkili(request, env) {
  const b = request.headers.get("Authorization") || "";
  return !!env.KAPI_SECRET && b === `Bearer ${env.KAPI_SECRET}`;
}

async function webhookSirri(env) {
  const veri = new TextEncoder().encode(`${env.KAPI_SECRET}:telegram`);
  const ozet = await crypto.subtle.digest("SHA-256", veri);
  return [...new Uint8Array(ozet)].map((b) => b.toString(16).padStart(2, "0")).join("").slice(0, 48);
}

function rastgeleId() {
  const b = new Uint8Array(4);
  crypto.getRandomValues(b);
  return [...b].map((x) => x.toString(16).padStart(2, "0")).join("");
}

function saatYaz(ms) {
  if (!ms) return "?";
  return new Intl.DateTimeFormat("tr-TR", { timeZone: TZ, day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" }).format(new Date(ms));
}

function esc(s) {
  return String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function kisalt(s, n) {
  s = String(s ?? "");
  return s.length > n ? s.slice(0, n - 1) + "…" : s;
}

function pad(n) {
  return String(n).padStart(2, "0");
}

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), { status, headers: { "Content-Type": "application/json; charset=utf-8" } });
}

// ---------------------------------------------------------------------------
// Gizlilik sayfası (izin ekranlarında bağlantısı verilir). Sadece gerçekte yapılanı anlatır.
// ---------------------------------------------------------------------------
const GIZLILIK_HTML = `<!DOCTYPE html>
<html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Novapak Blog Yayinci – Politica de confidențialitate / Privacy policy</title>
<style>body{font-family:system-ui,sans-serif;max-width:720px;margin:40px auto;padding:0 16px;line-height:1.6;color:#222}h1{font-size:1.4em}h2{font-size:1.1em;margin-top:2em}</style>
</head><body>
<h1>Novapak Blog Yayinci – Politica de confidențialitate</h1>
<p>Novapak Blog Yayinci este un instrument intern al NOVAPAK AMBALAJE SRL (București, România). Este folosit doar de echipa noastră pentru a publica articole informative pe blogurile proprii (Blogger, WordPress.com, Tumblr).</p>
<ul>
<li>Instrumentul accesează doar blogurile proprii pe care le conectăm noi, cu permisiunea de publicare a articolelor.</li>
<li>Cheile de acces primite sunt păstrate criptat și sunt folosite numai pentru publicarea articolelor noastre.</li>
<li>Nu colectăm date despre vizitatori, nu vindem și nu transmitem date către terți.</li>
<li>Accesul poate fi retras oricând din setările contului (Google, WordPress.com sau Tumblr).</li>
</ul>
<p>Contact: novapakro@gmail.com</p>
<h2>Privacy policy (English)</h2>
<p>Novapak Blog Yayinci is an internal tool of NOVAPAK AMBALAJE SRL (Bucharest, Romania), used only by our team to publish informational articles to our own blogs (Blogger, WordPress.com, Tumblr). It only accesses the blogs we connect ourselves, with permission to publish posts. Access keys are stored encrypted and used only to publish our own articles. We do not collect visitor data and do not sell or share any data with third parties. Access can be revoked at any time from the account settings (Google, WordPress.com or Tumblr).</p>
<p>Contact: novapakro@gmail.com</p>
</body></html>`;
