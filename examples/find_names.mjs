// Find domain names for a description: node find_names.mjs "A booking app for dog walkers"
import { randomUUID } from "node:crypto";

const API = "https://api.namingfox.com/v1";
const headers = { Authorization: `Bearer ${process.env.NAMINGFOX_KEY}`, "Content-Type": "application/json" };

async function call(path, options = {}) {
  const answer = await fetch(API + path, { ...options, headers: { ...headers, ...options.headers } });
  if (!answer.ok) throw new Error(`${answer.status}: ${await answer.text()}`);
  return answer.json();
}

const description = process.argv[2] ?? "A booking app for dog walkers in small towns.";
let search = await call("/searches", {
  method: "POST",
  headers: { "Idempotency-Key": randomUUID() },
  body: JSON.stringify({ description, rules: { target: 3 } }),
});
while (search.status === "running") {
  await new Promise((resolve) => setTimeout(resolve, 10_000));
  search = await call(`/searches/${search.id}`);
}

if (search.status === "failed") throw new Error(search.error);
for (const name of search.names) {
  console.log(`${name.score.toFixed(1)}  ${name.domain}\n     ${name.reasoning}\n`);
}
