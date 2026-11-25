// Kontrol kapısı testleri — `node --test kapi/test/`
import { test, beforeEach } from "node:test";
import assert from "node:assert/strict";
import kapi, { yerelZaman, gunUyar, saatTiki, serbestKomutAnla } from "../src/index.js";

// --- Sahte KV ---------------------------------------------------------------
class SahteKV {
  constructor() { this.m = new Map(); }
  async get(k) { return this.m.has(k) ? this.m.get(k).v : null; }
  async put(k, v, o = {}) { this.m.set(k, { v, md: o.metadata }); }
  async delete(k) { this.m.delete(k); }
  async list({ prefix }) {
    return { keys: [...this.m.entries()].filter(([k]) => k.startsWith(prefix)).map(([name, e]) => ({ name, metadata: e.md })) };
  }
}

// --- Sahte dış dünya (Telegram + GitHub) ------------------------------------
let cagrilar;
let agentsJson;
let githubDurum;
beforeEach(() => {
  cagrilar = [];
  githubDurum = 204;
  agentsJson = {
    agents: {
      "site-sagligi": { ad: "Site Sağlığı", aktif: true, seviye: 0, takvim: [{ saat: "07:30", gunler: "her-gun", gorev: "gunluk-kontrol" }] },
      "sosyal-medya": { ad: "Sosyal Medya", aktif: false, seviye: 1, takvim: [{ saat: "07:30", gunler: "her-gun", gorev: "x" }] },
      "yonetici": { ad: "Yönetici", aktif: true, seviye: 1, takvim: [{ saat: "09:00", gunler: "pzt", gorev: "haftalik-karne" }] },
    },
  };
  globalThis.fetch = async (url, init = {}) => {
    const govde = init.body ? JSON.parse(init.body) : null;
    cagrilar.push({ url: String(url), govde });
    if (String(url).includes("api.telegram.org")) return new Response(JSON.stringify({ ok: true, result: { message_id: 1 } }));
    if (String(url).endsWith("/dispatches")) return new Response(null, { status: githubDurum });
    if (String(url).includes("/contents/config/agents.json")) return new Response(JSON.stringify(agentsJson));
    return new Response("{}", { status: 404 });
  };
});

const SAHIP = "111";
function ortam(ek = {}) {
  return { KV: new SahteKV(), TELEGRAM_BOT_TOKEN: "bot", TELEGRAM_CHAT_ID: SAHIP, KAPI_SECRET: "sir", GITHUB_TOKEN: "gh", GITHUB_REPO: "m/agent-merkezi", ...ek };
}
const ctx = { waitUntil() {} };

async function webhookSirri() {
  const ozet = await crypto.subtle.digest("SHA-256", new TextEncoder().encode("sir:telegram"));
  return [...new Uint8Array(ozet)].map((b) => b.toString(16).padStart(2, "0")).join("").slice(0, 48);
}
async function telegramGonder(env, guncelleme, sir) {
  return kapi.fetch(new Request("https://k.dev/telegram", {
    method: "POST", body: JSON.stringify(guncelleme),
    headers: { "X-Telegram-Bot-Api-Secret-Token": sir ?? (await webhookSirri()) },
  }), env, ctx);
}
const mesaj = (text, id = SAHIP) => ({ message: { message_id: 5, chat: { id: Number(id) }, text } });
const dispatchler = () => cagrilar.filter((c) => c.url.endsWith("/dispatches")).map((c) => c.govde);
const telegramlar = () => cagrilar.filter((c) => c.url.includes("api.telegram.org"));

// --- Zaman ------------------------------------------------------------------
test("Bükreş saati yaz/kış saatinde doğru", () => {
  assert.equal(yerelZaman(new Date("2026-11-23T06:30:00Z")).dilim, "08:30"); // kış UTC+2
  assert.equal(yerelZaman(new Date("2026-07-01T05:30:00Z")).dilim, "08:30"); // yaz UTC+3
  assert.equal(yerelZaman(new Date("2026-11-23T06:44:00Z")).dilim, "08:30");
  assert.equal(yerelZaman(new Date("2026-11-23T06:30:00Z")).gun, "pzt");
});

test("gün eşleştirme", () => {
  assert.ok(gunUyar("her-gun", "paz"));
  assert.ok(gunUyar("pzt,per", "per"));
  assert.ok(!gunUyar("pzt,per", "sal"));
});

// --- Güvenlik ---------------------------------------------------------------
test("yanlış webhook sırrı reddedilir", async () => {
  const r = await telegramGonder(ortam(), mesaj("selam"), "yanlis");
  assert.equal(r.status, 401);
});

test("çalıştırıcı uçları parolasız açılmaz", async () => {
  const r = await kapi.fetch(new Request("https://k.dev/durum"), ortam(), ctx);
  assert.equal(r.status, 401);
});

test("yabancı kullanıcı yok sayılır", async () => {
  await telegramGonder(ortam(), mesaj("merhaba", "999"));
  assert.equal(cagrilar.length, 0);
});

test("chat ID yokken /start kişiye ID'sini söyler", async () => {
  await telegramGonder(ortam({ TELEGRAM_CHAT_ID: "" }), mesaj("/start", "555"));
  assert.match(telegramlar()[0].govde.text, /555/);
});

// --- Mesajlar ---------------------------------------------------------------
test("patronun mesajı Yönetici'ye gider", async () => {
  await telegramGonder(ortam(), mesaj("dün ne oldu?"));
  assert.deepEqual(dispatchler()[0], { event_type: "mesaj", client_payload: { metin: "dün ne oldu?", mesaj_id: 5 } });
  assert.match(telegramlar().at(-1).govde.text, /Yönetici'ye iletildi/);
});

test("GitHub'a ulaşılamazsa patrona söylenir", async () => {
  githubDurum = 500;
  await telegramGonder(ortam(), mesaj("selam"));
  assert.match(telegramlar().at(-1).govde.text, /iletilemedi/);
});

test("DUR ve DEVAM", async () => {
  const env = ortam();
  await telegramGonder(env, mesaj("dur"));
  assert.equal(JSON.parse(await env.KV.get("durum")).durduruldu, true);
  await telegramGonder(env, mesaj("/devam"));
  assert.equal(JSON.parse(await env.KV.get("durum")).durduruldu, false);
  assert.equal(dispatchler().length, 0);
});

// --- Onay akışı -------------------------------------------------------------
async function onayOlustur(env) {
  const r = await kapi.fetch(new Request("https://k.dev/onay", {
    method: "POST", headers: { Authorization: "Bearer sir" },
    body: JSON.stringify({ agent: "sosyal-medya", agent_ad: "Sosyal Medya", baslik: "Pizza <kutu>", ozet: "Ö", icerik: "İ",
      foto_url: "https://a.ro/a.jpg", eylem: { tur: "meta_paylas" } }),
  }), env, ctx);
  return (await r.json()).id;
}
const dugme = (id, k, kim = SAHIP) => ({ callback_query: { id: "cb", from: { id: Number(kim) }, data: `o|${id}|${k}`, message: { message_id: 9, chat: { id: Number(SAHIP) } } } });

test("onay oluşturulur, düğmeli mesaj gider, HTML kaçışlı", async () => {
  const env = ortam();
  const id = await onayOlustur(env);
  assert.match(id, /^[a-f0-9]{8}$/);
  const son = telegramlar().at(-1).govde;
  assert.match(son.text, /Pizza &lt;kutu&gt;/);
  assert.equal(son.reply_markup.inline_keyboard[0].length, 3);
  assert.ok(telegramlar().some((t) => t.url.endsWith("/sendPhoto")));
  const d = await (await kapi.fetch(new Request("https://k.dev/durum", { headers: { Authorization: "Bearer sir" } }), env, ctx)).json();
  assert.equal(d.bekleyen_onaylar.length, 1);
});

test("onayla düğmesi GitHub'ı tetikler ve iki kez basılamaz", async () => {
  const env = ortam();
  const id = await onayOlustur(env);
  await telegramGonder(env, dugme(id, "e"));
  assert.deepEqual(dispatchler()[0], { event_type: "onay-sonucu", client_payload: { onay_id: id, karar: "evet" } });
  await telegramGonder(env, dugme(id, "e"));
  assert.equal(dispatchler().length, 1);
});

test("başkası düğmeye basamaz", async () => {
  const env = ortam();
  const id = await onayOlustur(env);
  await telegramGonder(env, dugme(id, "e", "999"));
  assert.equal(dispatchler().length, 0);
});

test("sistem durmuşken onay uygulanmaz", async () => {
  const env = ortam();
  const id = await onayOlustur(env);
  await env.KV.put("durum", JSON.stringify({ durduruldu: true }));
  await telegramGonder(env, dugme(id, "e"));
  assert.equal(dispatchler().length, 0);
});

test("düzelt: sonraki mesaj not olarak gider", async () => {
  const env = ortam();
  const id = await onayOlustur(env);
  await telegramGonder(env, dugme(id, "d"));
  await telegramGonder(env, mesaj("daha kısa yaz"));
  assert.deepEqual(dispatchler()[0], { event_type: "onay-sonucu", client_payload: { onay_id: id, karar: "duzelt", not: "daha kısa yaz" } });
  await telegramGonder(env, mesaj("normal mesaj"));
  assert.equal(dispatchler()[1].event_type, "mesaj");
});

// --- Saat ve nöbetçi --------------------------------------------------------
test("zamanı gelen aktif agent bir kez başlatılır; pasif olan başlatılmaz", async () => {
  const env = ortam();
  const an = new Date("2026-11-23T05:30:00Z"); // 07:30 Bükreş
  await saatTiki(env, an);
  await saatTiki(env, an); // çift tetik koruması
  const d = dispatchler();
  assert.equal(d.length, 1);
  assert.deepEqual(d[0].client_payload, { agent: "site-sagligi", gorev: "gunluk-kontrol", kaynak: "takvim" });
});

test("günü uymayan iş başlamaz (haftalık karne salı günü yok)", async () => {
  const env = ortam();
  await saatTiki(env, new Date("2026-11-24T07:00:00Z")); // salı 09:00
  assert.equal(dispatchler().length, 0);
});

test("sistem durmuşken takvim çalışmaz", async () => {
  const env = ortam();
  await env.KV.put("durum", JSON.stringify({ durduruldu: true }));
  await saatTiki(env, new Date("2026-11-23T05:30:00Z"));
  assert.equal(dispatchler().length, 0);
});

test("nöbetçi: 90 dakikada nabız gelmezse bir kez alarm verir", async () => {
  const env = ortam();
  await saatTiki(env, new Date("2026-11-23T05:30:00Z"));
  await saatTiki(env, new Date("2026-11-23T07:00:00Z")); // 09:00 → 90 dk sonra
  await saatTiki(env, new Date("2026-11-23T07:15:00Z"));
  const alarmlar = telegramlar().filter((t) => /bitirmedi/.test(t.govde.text || ""));
  assert.equal(alarmlar.length, 1);
});

test("nöbetçi: nabız geldiyse alarm yok", async () => {
  const env = ortam();
  await saatTiki(env, new Date("2026-11-23T05:30:00Z"));
  await env.KV.put("nabiz:site-sagligi", JSON.stringify({ zaman: new Date("2026-11-23T05:33:00Z").getTime(), basarili: true }));
  await saatTiki(env, new Date("2026-11-23T07:00:00Z"));
  assert.equal(telegramlar().filter((t) => /bitirmedi/.test(t.govde.text || "")).length, 0);
});


test("serbest yazılı iş istekleri tanınır", () => {
  for (const m of ["sosyal medya hazırla", "Örnek sosyal medya hazırla", "sosyal medya üret", "emmar için paylaşım üret",
                   "ambalajshop pizza kutusu için instagram gönderisi hazırla", "siteleri kontrol et", "Sosyal medya çalıştır"]) {
    assert.ok(serbestKomutAnla(m), m);
  }
  assert.equal(serbestKomutAnla("sosyal medya hazırla").agent, "sosyal-medya");
  assert.equal(serbestKomutAnla("siteleri kontrol et").agent, "site-sagligi");
});

test("soru, ayar ve olumsuz cümle Yönetici'ye kalır", () => {
  for (const m of ["sosyal medya ne durumda?", "sosyal medya hazırladı mı", "bugün paylaşım hazırlama",
                   "sosyal medyayı 12:00'ye al", "sosyal medyayı durdur", "sosyal medya paylaşımları nasıl gidiyor",
                   "selam", "dün ne oldu", "sosyal medya ve blog hazırla", "sosyal medyayı seviye 2 yap"]) {
    assert.equal(serbestKomutAnla(m), null, m);
  }
});

test("serbest iş isteği aktif agent'ı hemen başlatır, pasifse Yönetici'ye gider", async () => {
  agentsJson.agents["sosyal-medya"].aktif = true;
  await telegramGonder(ortam(), mesaj("emmar için sosyal medya hazırla"));
  const d = dispatchler()[0];
  assert.equal(d.event_type, "agent-calistir");
  assert.equal(d.client_payload.agent, "sosyal-medya");
  assert.match(d.client_payload.gorev, /patronun isteği: "emmar için sosyal medya hazırla"/);
  assert.match(telegramlar().at(-1).govde.text, /Sosyal Medya başladı/);

  cagrilar = [];
  agentsJson.agents["sosyal-medya"].aktif = false;
  await telegramGonder(ortam(), mesaj("sosyal medya hazırla"));
  assert.equal(dispatchler()[0].event_type, "mesaj");
});


test("görsel yükleme parolalı, okuma herkese açık", async () => {
  const env = ortam();
  const jpeg = Buffer.from([0xff, 0xd8, 0xff, 0xe0, 1, 2, 3]).toString("base64");
  const yetkisiz = await kapi.fetch(new Request("https://k.dev/gorsel", { method: "POST", body: JSON.stringify({ veri_b64: jpeg }) }), env, ctx);
  assert.equal(yetkisiz.status, 401);
  const r = await kapi.fetch(new Request("https://k.dev/gorsel", { method: "POST", body: JSON.stringify({ veri_b64: jpeg }),
    headers: { Authorization: "Bearer sir" } }), env, ctx);
  const { url } = await r.json();
  assert.match(url, /^https:\/\/k\.dev\/gorsel\/[a-f0-9]{32}\.jpg$/);
  const g = await kapi.fetch(new Request(url), env, ctx);
  assert.equal(g.status, 200);
  assert.equal(g.headers.get("Content-Type"), "image/jpeg");
  const png = Buffer.from([0x89, 0x50, 0x4e, 0x47]).toString("base64");
  const red = await kapi.fetch(new Request("https://k.dev/gorsel", { method: "POST", body: JSON.stringify({ veri_b64: png }),
    headers: { Authorization: "Bearer sir" } }), env, ctx);
  assert.equal(red.status, 400);
  assert.equal((await kapi.fetch(new Request("https://k.dev/gorsel/" + "0".repeat(32) + ".jpg"), env, ctx)).status, 404);
});


test("ChatGPT oturumu: saklama parolalı, kilit tek sahipli", async () => {
  const env = ortam();
  const istek = (yol, govde, parola = true) => kapi.fetch(new Request("https://k.dev" + yol, {
    method: govde ? "POST" : "GET", body: govde ? JSON.stringify(govde) : undefined,
    headers: parola ? { Authorization: "Bearer sir" } : {} }), env, ctx);
  assert.equal((await istek("/codex/auth", null, false)).status, 401);
  assert.equal((await (await istek("/codex/auth")).json()).veri, "");
  await istek("/codex/auth", { veri: "x".repeat(40) });
  assert.equal((await (await istek("/codex/auth")).json()).veri, "x".repeat(40));
  assert.equal((await (await istek("/codex/kilit", { sahip: "a" })).json()).ok, true);
  assert.equal((await (await istek("/codex/kilit", { sahip: "b" })).json()).ok, false);
  await istek("/codex/kilit-birak", { sahip: "b" });
  assert.equal((await (await istek("/codex/kilit", { sahip: "b" })).json()).ok, false);
  await istek("/codex/kilit-birak", { sahip: "a" });
  assert.equal((await (await istek("/codex/kilit", { sahip: "b" })).json()).ok, true);
});

test("/chatgpt_bagla bağlantı işini başlatır", async () => {
  await telegramGonder(ortam(), mesaj("/chatgpt_bagla"));
  assert.equal(dispatchler()[0].event_type, "codex-giris");
});


test("onaylanan paylaşım en etkili saate planlanır ve saati gelince yayınlanır", async () => {
  const env = ortam();
  const sabahErken = new Date("2026-11-24T05:00:00Z"); // Bükreş 07:00
  const gercekDate = globalThis.Date;
  class SahteTarih extends gercekDate { constructor(...a) { super(...(a.length ? a : [sabahErken.getTime()])); } static now() { return sabahErken.getTime(); } }
  globalThis.Date = SahteTarih;
  try {
    const r = await kapi.fetch(new Request("https://k.dev/onay", { method: "POST", headers: { Authorization: "Bearer sir" },
      body: JSON.stringify({ agent: "sosyal-medya", baslik: "Ferroshop · test", eylem: { tur: "meta_paylas" }, paylasim_saati: "09:30" }) }), env, ctx);
    const { id } = await r.json();
    cagrilar = [];
    await telegramGonder(env, { callback_query: { id: "c1", from: { id: Number(SAHIP) }, data: `o|${id}|e`,
      message: { chat: { id: Number(SAHIP) }, message_id: 9 } } });
    assert.equal(dispatchler().length, 0, "09:30'dan önce yayınlanmamalı");
    assert.ok(await env.KV.get(`plan:${id}`));
  } finally { globalThis.Date = gercekDate; }
  // 09:00 → henüz değil, 09:30 → yayınla
  await saatTiki(env, new Date("2026-11-24T07:00:00Z"));
  assert.equal(dispatchler().filter((d) => d.event_type === "onay-sonucu").length, 0);
  await saatTiki(env, new Date("2026-11-24T07:30:00Z"));
  const d = dispatchler().filter((x) => x.event_type === "onay-sonucu");
  assert.equal(d.length, 1);
  assert.equal(await env.KV.get(`plan:${(d[0].client_payload || {}).onay_id}`), null);
});

test("/tekrar_dene sadece onaylanıp hata alan işleri yeniden uygular", async () => {
  const env = ortam();
  const koy = (id, durum) => env.KV.put(`onay:${id}`, JSON.stringify({ id, agent: "blog-yazari", baslik: `B${id}`, durum, zaman: Date.now() }),
    { metadata: { durum, agent: "blog-yazari", baslik: `B${id}`, zaman: Date.now() } });
  await koy("aaaaaaaa", "hata");
  await koy("bbbbbbbb", "bekliyor");
  await koy("cccccccc", "reddedildi");
  await telegramGonder(env, mesaj("/tekrar_dene"));
  const d = dispatchler();
  assert.equal(d.length, 1);
  assert.deepEqual(d[0], { event_type: "onay-sonucu", client_payload: { onay_id: "aaaaaaaa", karar: "evet" } });
  assert.equal(JSON.parse(await env.KV.get("onay:aaaaaaaa")).durum, "onaylandi");
  assert.equal(JSON.parse(await env.KV.get("onay:bbbbbbbb")).durum, "bekliyor");
});

test("karar verilen onayın kartı sohbetten silinir", async () => {
  const env = ortam();
  const id = await onayOlustur(env);
  assert.deepEqual(JSON.parse(await env.KV.get(`onay:${id}`)).mesajlar, [1, 1]); // foto + metin
  await telegramGonder(env, dugme(id, "h"));
  const silinen = telegramlar().filter((t) => t.url.endsWith("/deleteMessage")).map((t) => t.govde.message_id);
  assert.ok(silinen.includes(1) && silinen.includes(9));
  assert.deepEqual(JSON.parse(await env.KV.get(`onay:${id}`)).mesajlar, []);
});

test("/temizle eski bekleyenleri kaldırır, yenilere dokunmaz", async () => {
  const env = ortam();
  const eski = Date.now() - 5 * 3600 * 1000;
  await env.KV.put("onay:aaaaaaaa", JSON.stringify({ id: "aaaaaaaa", baslik: "E", durum: "bekliyor", zaman: eski, mesajlar: [77] }),
    { metadata: { durum: "bekliyor", baslik: "E", zaman: eski } });
  const yeni = await onayOlustur(env);
  await telegramGonder(env, mesaj("/temizle"));
  assert.equal(JSON.parse(await env.KV.get("onay:aaaaaaaa")).durum, "suresi_doldu");
  assert.equal(JSON.parse(await env.KV.get(`onay:${yeni}`)).durum, "bekliyor");
  assert.ok(telegramlar().some((t) => t.url.endsWith("/deleteMessage") && t.govde.message_id === 77));
});
