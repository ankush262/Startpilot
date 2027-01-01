# Marketing Agent · Sana — LinkedIn

Sana generates LinkedIn posts from your startup profile, queues them for your
approval, and posts automatically once approved.

## Dummy check (works today, no account needed)
1. Open **Marketing · Sana** in StartPilot.
2. Enter a topic → **Generate 3 posts** (story / educational / announcement).
3. Edit a card → **Approve & post now**.
4. You get a simulated publish with a `dummy-…` post ID. Nothing touches
   LinkedIn. This is how you check the full flow safely with a dummy setup.

## Connect a real (or dummy) LinkedIn account — official API only
Never share your LinkedIn password or token in chat or GitHub. Sana only uses
LinkedIn's official API with an OAuth access token stored in Vercel env.

1. Create an app at <https://www.linkedin.com/developers/apps> (use your dummy
   account first if you want to test).
2. Add products: **Share on LinkedIn** + **Sign In with LinkedIn using OpenID
   Connect**. Request scope `w_member_social`.
3. Complete OAuth for the account and get:
   - access token → `LINKEDIN_ACCESS_TOKEN`
   - person URN (`urn:li:person:XXXX`, from `GET /v2/userinfo` `sub`) →
     `LINKEDIN_PERSON_URN`
4. Vercel → project **startpilot** → Settings → Environment Variables → add
   both (Production). Redeploy.
5. Marketing page pill flips to **LinkedIn connected**; approved posts now
   publish for real via `POST https://api.linkedin.com/rest/posts`.

Tokens expire (~60 days) — regenerate and update the Vercel env var.

## Safety
- Approval gate: nothing publishes until you approve, unless you explicitly
  turn on **Auto-approve**.
- Scheduling: serverless has no guaranteed cron, so due approved posts
  publish when the queue is checked (opening the Marketing page). For exact
  timing later, add Vercel Cron hitting `GET /api/v1/agents/marketing/queue`.
- Queue storage is sqlite in `/tmp` on Vercel — ephemeral across cold starts.
  Move to Postgres before relying on long schedules.
- LLM writing: set `GEMINI_API_KEY` (or OpenAI/OpenRouter) + 
  `DEFAULT_AI_PROVIDER` in Vercel env; without it Sana uses strong templates.

## Endpoints
`POST /api/v1/agents/marketing/generate-post` · `/rewrite` ·
`GET /calendar` · `GET /status` · `POST/GET /queue` ·
`POST /queue/{id}/approve` · `POST /queue/{id}/publish` · `DELETE /queue/{id}`
