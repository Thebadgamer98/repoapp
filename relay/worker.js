// Feedback relay for the Railway History app.
// The app POSTs JSON here; this worker files it as a GitHub issue using ISSUES_TOKEN
// (a fine-grained token limited to Issues on this one repo, stored as a Worker secret).
// The token never ships in the APK.

const LIMITS = { summary: 120, description: 5000, article: 200, contact: 120, appInfo: 600 };

export default {
  async fetch(request, env) {
    if (request.method === "GET") return json({ ok: true, service: "railhistory-feedback" });
    if (request.method !== "POST") return json({ error: "Use POST" }, 405);

    if (env.RATE) {
      const ip = request.headers.get("cf-connecting-ip") || "unknown";
      const { success } = await env.RATE.limit({ key: ip });
      if (!success) return json({ error: "Too many submissions. Please wait a minute." }, 429);
    }

    let d;
    try {
      d = await request.json();
    } catch {
      return json({ error: "Invalid JSON" }, 400);
    }

    // Honeypot: the app always sends this empty.
    if (d.website) return json({ ok: true, number: 0 });

    const type = d.type === "feature" ? "feature" : d.type === "bug" ? "bug" : d.type === "article" ? "article" : null;
    if (!type) return json({ error: "type must be bug, feature or article" }, 400);

    const f = {};
    for (const [k, max] of Object.entries(LIMITS)) {
      const v = typeof d[k] === "string" ? d[k].trim() : "";
      if (v.length > max) return json({ error: `${k} is too long (max ${max})` }, 400);
      f[k] = v;
    }
    if (type === "article") {
      // Article request: the topic is required, notes are optional.
      if (f.summary.length < 3) return json({ error: "Please give a topic" }, 400);
      const aBody = [
        "### Topic",
        clean(f.summary),
        "### Notes and sources",
        clean(f.description) || "_No response_",
        "### Contact (optional)",
        clean(f.contact) || "_No response_",
        "---",
        "_Sent from the in-app Article request screen. Picked up from the queue by Claude; status shows in the app via labels `status:researching`, `status:review`, and closing the issue means published._",
      ].join("\n\n");
      return file(env, "[Article request] " + clean(f.summary), aBody, ["article-request", "via-app"]);
    }
    if (f.description.length < 3) return json({ error: "Please write a few words" }, 400);

    const summary = f.summary || f.description.split("\n")[0].slice(0, 70);
    const title = (type === "bug" ? "[Bug] " : "[Feature] ") + clean(summary);
    const body = [
      type === "bug" ? "### What happened?" : "### What would you like?",
      clean(f.description),
      "### Article",
      clean(f.article) || "_No response_",
      "### Contact (optional)",
      clean(f.contact) || "_No response_",
      "### App and device",
      "```text\n" + f.appInfo.replace(/`/g, "'") + "\n```",
      "---",
      "_Sent from the in-app Feedback screen without a GitHub account._",
    ].join("\n\n");

    return file(env, title, body, [type === "bug" ? "bug" : "enhancement", "feedback", "via-app"]);
  },
};

async function file(env, title, body, labels) {
  const res = await fetch(`https://api.github.com/repos/${env.REPO}/issues`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${env.ISSUES_TOKEN}`,
      Accept: "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "railhistory-feedback-relay",
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ title, body, labels }),
  });
  if (!res.ok) {
    console.log("GitHub error", res.status, await res.text());
    return json({ error: "Could not file the issue right now" }, 502);
  }
  const issue = await res.json();
  return json({ ok: true, number: issue.number, url: issue.html_url });
}

// Stop @mentions and #refs in user text from pinging people or linking other issues.
function clean(s) {
  return s.replace(/@/g, "@​").replace(/#(\d)/g, "#​$1");
}

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}
