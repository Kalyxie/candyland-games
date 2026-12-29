# Put your game online

GitHub Pages shows a repo as a website for free. Every change you push updates the game by itself. It works for games
that run in a browser.

## 1. Put the game in your own repo

1. On GitHub, press **+**, then **New repository**. Name it after your game and choose **Public**.
2. On the new repo's page, choose **uploading an existing file**, drag your game's files in and press **Commit changes**.
   The page that starts the game must be called `index.html` and sit at the top, not in a folder.
3. Link your files without a slash in front: `game.js`, not `/game.js`. Then the game works at any address.

## 2. Turn on Pages

1. In your repo, open **Settings**, then **Pages**.
2. Under **Build and deployment**, choose **Deploy from a branch**, then `main` and `/ (root)`, and press **Save**.
3. After a minute or two, your game is at `https://YOUR-USERNAME.github.io/YOUR-REPO/`.

That link is all you need to [add your game to the list](../CONTRIBUTING.md).

## 3. Get a Candyland address (optional)

Once your game is on the list, you can ask for a name like `yourgame.candyland-gaming.org`. Someone from Candyland
decides on each one. Keep to this order, so nobody else can take the name:

1. Ask in your pull request or in #gaming-chat, and wait for a yes.
2. On GitHub, open your **profile** settings (not the repo's), then **Pages**, then **Add a domain**. Enter your new name.
   GitHub shows a TXT record. Send us its name and value. They're safe to share.
3. We add the record and tell you. Press **Verify**.
4. In your **repo**, open **Settings**, then **Pages**. Enter the name under **Custom domain** and press **Save**. GitHub adds
   a file called `CNAME`. Leave it there.
5. Tell us, and we point the name at your game.
6. When GitHub's check passes, tick **Enforce HTTPS**. This can take up to a day.

After that, send a pull request that changes the `link` in your entry to the new address.

**Closing your game?** Tell us before you delete the repo or turn Pages off, so we can remove the name first.
