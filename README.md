# ShipLoop daily poster

Posts one puzzle Reel a day to your Instagram account. 14 Reels are ready, so it runs for 2 weeks.
It does not follow, like or comment: bots doing that can get an account restricted.

## One-time setup (needs your logins, about 30 minutes)

1. Instagram: the account must be a Professional (creator or business) account.
2. GitHub: create a new PUBLIC repository and upload everything in this folder,
   including the hidden `.github` folder.
3. Repository Settings > Pages: deploy from branch `main`, folder `/docs`.
4. developers.facebook.com: create an app, add the Instagram product
   ("API setup with Instagram login"), add your Instagram account, and generate an access token
   with content publishing allowed.
5. Repository Settings > Secrets and variables > Actions: add a secret named `IG_TOKEN`
   and paste the token. Never put the token in a file.
6. Actions tab > Daily Reel > Run workflow. This publishes the first Reel immediately.

After that it runs every evening by itself.

## Upkeep

- The token expires after about 60 days. Generate a new one and update the secret.
- More Reels: add entries to `puzzles.json`, run `python generate.py` (needs Pillow and ffmpeg),
  and upload the new videos in `docs/`.
- If you post `rsa-3233` by hand, delete that entry from `puzzles.json` so it is not repeated.
- GitHub may start scheduled runs late.
