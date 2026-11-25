// Blog bağlantıları (OAuth izin alıcı) testleri
import { test, beforeEach } from "node:test";
import assert from "node:assert/strict";
import kapi from "../src/index.js";
import { baglantiUret, jetonVer, coz } from "../src/kanallar.js";

class SahteKV {
  constructor() { this.m = new Map(); }
  async get(k) { return this.m.has(k) ? this.m.get(k).v : null; }
  async put(k, v, o = {}) { this.m.set(k, { v, md: o.metadata }); }
  async delete(k) { this.m.delete(k); }
  async list({ prefix }) { return { keys: [...this.m.keys()].filter((k) => k.startsWith(prefix)).map((name) => ({ name })) }; }
}

const BLOG_AGI = {
  _aciklama: "x",
  ambalajshop: {
    blogger: { adres: "https://ghidulambalajelor.blogspot.com", blog_id: "363", hesap: "novapakro@gmail.com" },
    wordpress: { adres: "https://horecalazi.wordpress.com", hesap: "novapakro@gmail.com" },
    tumblr: { adres: "https://sfaturideambalare.tumblr.com", hesap: "cloudflare-gmail" },
  },
  notlar: ["..."],
};
let cagrilar, jetonCevabi, tumblrKullanici, tumblrBlog;
beforeEach(() => {
  tumblrKullanici = "matiskutu"; tumblrBlog = "sfaturideambalare";
  cagrilar = [];
  jetonCevabi = { access_token: "ERISIM1", refresh_token: "YENILEME1", expires_in: 2520 };
  globalThis.fetch = async (url, init = {}) => {
    const u = String(url);
    cagrilar.push({ url: u, govde: init.body ? String(init.body) : "" });
    if (u.includes("/contents/config/blog-agi.json")) return new Response(JSON.stringify(BLOG_AGI));
    if (u.includes("api.telegram.org")) return new Response(JSON.stringify({ ok: true }));
    if (u.includes("api.tumblr.com/v2/user/info")) return new Response(JSON.stringify({ response: { user: { name: tumblrKullanici, blogs: [{ name: tumblrBlog, url: `https://www.tumblr.com/${tumblrBlog}` }] } } }));
    if (u.includes("blogger/v3/users/self/blogs")) return new Response(JSON.stringify({ items: [{ id: "363", url: "https://ghidulambalajelor.blogspot.com/" }] }));
    if (u.includes("public-api.wordpress.com/rest/v1.1/sites/")) return new Response(JSON.stringify({ ID: 1, URL: "https://horecalazi.wordpress.com", capabilities: { publish_posts: true } }));
    if (u.includes("token")) return new Response(JSON.stringify(jetonCevabi), { status: jetonCevabi.access_token ? 200 : 400 });
    return new Response("{}", { status: 404 });
  };
});
const ortam = (ek = {}) => ({
  KV: new SahteKV(), TELEGRAM_BOT_TOKEN: "bot", TELEGRAM_CHAT_ID: "111", KAPI_SECRET: "sir", GITHUB_TOKEN: "gh", GITHUB_REPO: "m/a",
  GOOGLE_CLIENT_ID: "gid", GOOGLE_CLIENT_SECRET: "gsec", WP_CLIENT_ID: "wid", WP_CLIENT_SECRET: "wsec",
  TUMBLR_CLIENT_ID: "tid", TUMBLR_CLIENT_SECRET: "tsec", ...ek,
});
const ctx = { waitUntil() {} };
const istek = (yol, init) => kapi.fetch(new Request(`https://k.dev${yol}`, init), init?.env, ctx);

async function bagla(env, kanal) {
  const link = await baglantiUret(env, "https://k.dev", "ambalajshop", kanal);
  const r1 = await kapi.fetch(new Request(link), env, ctx);
  assert.equal(r1.status, 302);
  const hedef = new URL(r1.headers.get("Location"));
  const state = hedef.searchParams.get("state");
  return { hedef, r2: await kapi.fetch(new Request(`https://k.dev/oauth/geri?code=KOD&state=${encodeURIComponent(state)}`), env, ctx), state };
}

test("bağlantı platform izin sayfasına doğru parametrelerle yönlendirir", async () => {
  const env = ortam();
  const { hedef } = await bagla(env, "blogger");
  assert.equal(hedef.origin + hedef.pathname, "https://accounts.google.com/o/oauth2/v2/auth");
  assert.equal(hedef.searchParams.get("client_id"), "gid");
  assert.equal(hedef.searchParams.get("redirect_uri"), "https://k.dev/oauth/geri");
  assert.equal(hedef.searchParams.get("access_type"), "offline");
  assert.equal(hedef.searchParams.get("login_hint"), "novapakro@gmail.com");
  const wp = (await bagla(ortam(), "wordpress")).hedef;
  assert.equal(wp.searchParams.get("blog"), "horecalazi.wordpress.com");
});

test("geri dönüş anahtarı ŞİFRELİ saklar, düz metin KV'de yok; bağlantı tek kullanımlık", async () => {
  const env = ortam();
  const { r2, state } = await bagla(env, "tumblr");
  assert.equal(r2.status, 200);
  const ham = await env.KV.get("kanal:ambalajshop:tumblr");
  assert.ok(ham && !ham.includes("ERISIM1") && !ham.includes("YENILEME1"));
  const kayit = JSON.parse(await coz(env, ham));
  assert.equal(kayit.yenileme, "YENILEME1");
  assert.equal(kayit.ek.blog, "sfaturideambalare.tumblr.com");
  const tekrar = await kapi.fetch(new Request(`https://k.dev/oauth/geri?code=KOD&state=${encodeURIComponent(state)}`), env, ctx);
  assert.equal(tekrar.status, 400);
});

test("imzası bozuk ya da süresi geçmiş bağlantı reddedilir", async () => {
  const env = ortam();
  const link = await baglantiUret(env, "https://k.dev", "ambalajshop", "blogger");
  const bozuk = link.slice(0, -3) + "AAA";
  assert.equal((await kapi.fetch(new Request(bozuk), env, ctx)).status, 400);
  const eski = await baglantiUret(env, "https://k.dev", "ambalajshop", "blogger", Date.now() - 49 * 3600 * 1000);
  assert.equal((await kapi.fetch(new Request(eski), env, ctx)).status, 400);
});

test("uygulama kimliği girilmemişse bağlantı açıklayıcı hata verir", async () => {
  const env = ortam({ TUMBLR_CLIENT_ID: "" });
  const link = await baglantiUret(env, "https://k.dev", "ambalajshop", "tumblr");
  const r = await kapi.fetch(new Request(link), env, ctx);
  assert.equal(r.status, 400);
  assert.match(await r.text(), /henüz kurulmadı/);
});

test("Tumblr jetonu süresi dolunca yenilenir ve yeni yenileme anahtarı saklanır", async () => {
  const env = ortam();
  await bagla(env, "tumblr");
  const ilk = await jetonVer(env, "ambalajshop", "tumblr");
  assert.equal(ilk.erisim, "ERISIM1");
  jetonCevabi = { access_token: "ERISIM2", refresh_token: "YENILEME2", expires_in: 2520 };
  const sonra = await jetonVer(env, "ambalajshop", "tumblr", Date.now() + 3600 * 1000);
  assert.equal(sonra.erisim, "ERISIM2");
  const k = JSON.parse(await coz(env, await env.KV.get("kanal:ambalajshop:tumblr")));
  assert.equal(k.yenileme, "YENILEME2");
});

test("Blogger her istekte kısa ömürlü erişim anahtarı üretir; blog_id döner", async () => {
  const env = ortam();
  await bagla(env, "blogger");
  jetonCevabi = { access_token: "G-ERISIM", expires_in: 3599 };
  const v = await jetonVer(env, "ambalajshop", "blogger");
  assert.equal(v.erisim, "G-ERISIM");
  assert.equal(v.ek.blog_id, "363");
});

test("/kanal uçları kapı parolası olmadan çalışmaz; liste ve jeton parolayla çalışır", async () => {
  const env = ortam();
  await bagla(env, "wordpress");
  assert.equal((await kapi.fetch(new Request("https://k.dev/kanal/liste"), env, ctx)).status, 401);
  const yet = { Authorization: "Bearer sir", "Content-Type": "application/json" };
  const liste = await (await kapi.fetch(new Request("https://k.dev/kanal/liste", { headers: yet }), env, ctx)).json();
  assert.deepEqual(liste, { ambalajshop: ["wordpress"] });
  const j = await (await kapi.fetch(new Request("https://k.dev/kanal/jeton", { method: "POST", headers: yet, body: JSON.stringify({ marka: "ambalajshop", kanal: "wordpress" }) }), env, ctx)).json();
  assert.equal(j.erisim, "ERISIM1");
});

test("Telegram /bloglari_bagla bağlantıları ve eksik uygulamayı listeler", async () => {
  const env = ortam({ WP_CLIENT_ID: "" });
  const sir = [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode("sir:telegram")))].map((b) => b.toString(16).padStart(2, "0")).join("").slice(0, 48);
  await kapi.fetch(new Request("https://k.dev/telegram", { method: "POST", headers: { "X-Telegram-Bot-Api-Secret-Token": sir },
    body: JSON.stringify({ message: { message_id: 1, chat: { id: 111 }, text: "/bloglari_bagla" } }) }), env, ctx);
  const tgCagri = cagrilar.find((c) => c.url.includes("api.telegram.org"));
  const metin = JSON.parse(tgCagri.govde).text;
  assert.match(metin, /AMBALAJSHOP/);
  assert.match(metin, /https:\/\/k\.dev\/baglan\?d=/);
  assert.match(metin, /Henüz kurulmamış uygulama: WordPress\.com/);
});

test("gizlilik sayfası herkese açık HTML döner", async () => {
  const env = ortam();
  const r = await kapi.fetch(new Request("https://k.dev/gizlilik"), env, ctx);
  assert.equal(r.status, 200);
  assert.match(r.headers.get("Content-Type"), /text\/html/);
  const metin = await r.text();
  assert.match(metin, /NOVAPAK AMBALAJE SRL/);
  assert.match(metin, /Privacy policy/);
});


test("yanlış Tumblr hesabından gelen izin kaydedilmez, açıklayıcı sayfa döner", async () => {
  const env = ortam();
  tumblrKullanici = "baskasi"; tumblrBlog = "baska-blog";
  const { r2 } = await bagla(env, "tumblr");
  assert.equal(r2.status, 409);
  assert.match(await r2.text(), /sfaturideambalare\.tumblr\.com bu hesabın blogları arasında yok/);
  assert.equal(await env.KV.get("kanal:ambalajshop:tumblr"), null);
});
