// Cloudflare Worker alternative. Set secrets: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, RELAY_SECRET
export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname === "/health") return Response.json({status:"ok"});
    if (req.headers.get("Authorization") !== "Bearer " + env.RELAY_SECRET)
      return Response.json({error:"unauthorized"},{status:403});
    const tg = (m, body, ct="application/json") =>
      fetch(`https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/${m}`,
        {method:"POST", headers:{"Content-Type":ct}, body});
    if (url.pathname === "/notify") {
      const {text} = await req.json();
      return tg("sendMessage", JSON.stringify({chat_id:env.TELEGRAM_CHAT_ID, text}));
    }
    if (url.pathname === "/send-file") {
      const {filename, content_b64, caption=""} = await req.json();
      const bytes = Uint8Array.from(atob(content_b64), c => c.charCodeAt(0));
      const form = new FormData();
      form.set("chat_id", env.TELEGRAM_CHAT_ID); form.set("caption", caption);
      form.set("document", new Blob([bytes]), filename);
      return fetch(`https://api.telegram.org/bot${env.TELEGRAM_BOT_TOKEN}/sendDocument`,
        {method:"POST", body:form});
    }
    if (url.pathname === "/queue") // stateless: pass ?offset=N, store returned next_offset yourself
      return tg("getUpdates", JSON.stringify({offset:Number(url.searchParams.get("offset")||0), timeout:0}));
    return Response.json({error:"not found"},{status:404});
  }
};
