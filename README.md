# Price Alerts: iPhone setup
Do this in Safari on github.com (if a button is missing, tap "aA" or the page menu, then Request Desktop Website).

## 1. Account and repository
1. Sign up free at github.com and verify your email.
2. Tap + then New repository. Name: price-alerts. Choose Public. Tick "Add a README". Create.

## 2. Upload
1. In the Files app, tap the ZIP to unzip it.
2. In the repository: Add file > Upload files > choose your files. Select ALL files in the price-alerts folder. Commit changes.
3. The Files app hides the .github folder, so create the workflow by hand: open workflow-copy.txt, Select All, Copy. On GitHub: Add file > Create new file. Name it exactly .github/workflows/alerts.yml , paste, Commit.

## 3. Website
Settings > Pages > Source: Deploy from a branch > main, / (root) > Save. After a few minutes open https://YOURNAME.github.io/price-alerts/

## 4. ntfy topic
On your site, scroll down, tap Generate topic, and copy it.
In the ntfy app: + > paste the topic > Subscribe. Allow notifications. Keep the server as ntfy.sh.

## 5. Finnhub key
Sign up free at finnhub.io and copy the API key from the dashboard.

## 6. Secrets
Repository > Settings > Secrets and variables > Actions > New repository secret:
- NTFY_TOPIC = your topic
- FINNHUB_API_KEY = your key
- COINGECKO_API_KEY = optional free "Demo" key from coingecko.com (add it if you see CoinGecko errors)

## 7. Test
Actions tab (enable workflows if asked) > Price alerts > Run workflow > leave the test box ticked > Run. A notification should arrive within a minute or two.

## 8. Home Screen
Open your site in Safari > Share > Add to Home Screen > Add. Open the app from the new icon.

## 9. Token so the app can save alerts
GitHub > your picture > Settings > Developer settings > Personal access tokens > Fine-grained tokens > Generate.
Repository access: Only select repositories > price-alerts. Permissions: Contents = Read and write. Nothing else. Generate and copy.
In the Home Screen app: enter yourname/price-alerts and the token > Connect.

# Limits, honestly
- Not real-time. Checks are scheduled every 15 minutes but GitHub may delay or skip runs. A dip between two checks is missed. Do not rely on this for trading decisions.
- "Highest price" means the highest seen by these checks since the alert was created (editing resets it).
- A triggered alert re-arms only after the price moves back about 0.5 (percent or percentage points) past your line.
- Stocks: Finnhub free tier covers US stocks. When the market is closed you see the last price.
- The repository is public: anyone can see your watchlist, alert levels and prices. Secrets stay hidden. Never type your topic, key or token into a file.
- The token is stored in this app on your iPhone and can change this repository. Delete it on GitHub if the phone is lost. It expires on the date you chose.
- GitHub can disable schedules in inactive public repositories (60 days). The app saves state each run, but if checks stop, open Actions and enable the workflow again.
- CoinGecko, Finnhub, ntfy.sh and GitHub free tiers have rate limits and can change. A failed check is not notified; look at "Last check" in the app.
