# Telegram setup — step by step

1. Open https://t.me/BotFather in Telegram and send `/newbot`.
2. Choose display name `Gather` (or another available name) and a unique username ending in `bot`.
3. Copy the token into `.env` as `BOT_TOKEN`. Never paste it into chat, commit it, or share screenshots containing it.
4. Set `BOT_USERNAME` without the `@`.
5. In BotFather, use `/setdescription`, `/setabouttext` and `/setuserpic` to configure the bot.
6. Once the app has a public HTTPS URL, use `/setmenubutton` or the Mini App settings in BotFather to configure the web app URL. You can also configure the Main Mini App from the bot settings.
7. Create a Telegram group named Gather Gomel. In group settings, enable Topics (forum mode).
8. Add the bot as an administrator with only the permissions needed to create/manage topics, send messages and invite users. Do not grant unrelated permissions.
9. Set `GATHER_GROUP_CHAT_ID` in `.env` after obtaining the group ID through a trusted bot/admin utility or bot update. Keep the group private/unlisted during testing.
10. A user must start the bot before the bot can send them private reminders. Build an explicit opt-in for notifications.

## Important
- Telegram Mini App requests must use HTTPS in the real Telegram client.
- The backend must validate the raw `Telegram.WebApp.initData` on every authenticated request. Do not trust `initDataUnsafe`.
- The bot token is a server-side secret. The frontend must never receive it.
- Forum topics in one shared supergroup are visible to group members; they are not event-private.
- Test with a second Telegram account before opening the group.
