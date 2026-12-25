// Cloudflare Worker alternative to app.py — same endpoints, no Python host needed.
// Secrets (Worker secrets, never in code): TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID,
// RELAY_SECRET, PING_SLUG. Optional KV binding OFFSET_KV for queue offset persistence;
// without KV the offset is kept in memory (best-effort, may reset on isolate recycle).
let memOffset = 0;
const json = (code, obj) => new Response(JSON.stringify(obj), { status: code, headers: { "Content-Type": "application/json" } });
async function tg(env, method, payload) {
  const r = await fetch(`https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/${method}`, {
    method: "POST", headers: { "Content-Type": "application/json", "User-Agent": "muse-telegram-relay/1.0" },
    body: JSON.stringify(payload),
  });
  return new Response(await r.text(), { status: r.status, headers: { "Content-Type": "application/json" } });
}
async function getOffset(env) {
  if (env.OFFSET_KV) return parseInt((await env.OFFSET_KV.get("offset")) || "0", 10);
  return memOffset;
}
async function setOffset(env, v) {
  if (env.OFFSET_KV) await env.OFFSET_KV.put("offset", String(v)); else memOffset = v;
}
async function updates(env, advance) {
  const offset = await getOffset(env);
  const r = await fetch(`https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/getUpdates?offset=${offset}&timeout=0`,
    { headers: { "User-Agent": "muse-telegram-relay/1.0" } });
  const data = await r.json();
  const items = (data.result || []).filter(u => String(u.message?.chat?.id) === String(env.TELEGRAM_CHAT_ID));
  if (advance && (data.result || []).length)
    await setOffset(env, Math.max(...data.result.map(u => u.update_id)) + 1);
  return items;
}
export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const authed = env.RELAY_SECRET && req.headers.get("Authorization") === `Bearer ${env.RELAY_SECRET}`;
    try {
      if (url.pathname === "/health") return json(200, { status: "ok" });
      if (url.pathname.startsWith("/ping/")) {
        if (!env.PING_SLUG || url.pathname !== `/ping/${env.PING_SLUG}`) return json(404, { error: "not found" });
        return json(200, { pending: (await updates(env, false)).length > 0 });
      }
      if (url.pathname === "/queue") {
        if (!authed) return json(403, { error: "unauthorized" });
        const msgs = (await updates(env, true)).map(u => ({ update_id: u.update_id, text: u.message?.text || "", date: u.message?.date }));
        return json(200, { ok: true, messages: msgs });
      }
      if (req.method === "POST" && (url.pathname === "/notify" || url.pathname === "/send-file")) {
        if (!authed) return json(403, { error: "unauthorized" });
        const data = await req.json();
        if (url.pathname === "/notify")
          return tg(env, "sendMessage", { chat_id: env.TELEGRAM_CHAT_ID, text: data.text });
        const filename = String(data.filename || "file").split(/[\/]/).pop().replace(/["\r\n]/g, "");
        const caption = String(data.caption || "").replace(/[\r\n]/g, " ");
        const bytes = Uint8Array.from(atob(data.content_b64), c => c.charCodeAt(0));
        const form = new FormData();
        form.append("chat_id", env.TELEGRAM_CHAT_ID);
        form.append("caption", caption);
        form.append("document", new Blob([bytes]), filename);
        const r = await fetch(`https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/sendDocument`,
          { method: "POST", headers: { "User-Agent": "muse-telegram-relay/1.0" }, body: form });
        return new Response(await r.text(), { status: r.status, headers: { "Content-Type": "application/json" } });
      }
      return json(404, { error: "not found" });
    } catch (e) {
      return json(502, { ok: false, error: String(e) });
    }
  },
};
