# Add your game

You need a game people can open with a link. No link yet? Start with [Put your game online](docs/host-your-game.md).

## 1. Make a folder

Name it after your game, in small letters with dashes, like `gumdrop-dash`. Put two files in it.

**`game.json`**, with your own text between the quotes:

```json
{
  "name": "Gumdrop Dash",
  "maker": "YourName",
  "description": "Run, jump and grab every gumdrop before the syrup catches you.",
  "link": "https://yourname.github.io/gumdrop-dash/",
  "status": "Playable"
}
```

- `maker` is the name shown on the page. Use a nickname if you like.
- `description` is 20 to 200 characters. If the game is for adults, start it with `18+`.
- `link` starts with `https://`.
- `status` is `Playable`, `In testing` or `In development`.

**A picture** named `picture.png`, `picture.jpg` or `picture.webp`. A square screenshot looks best. It must be at least
192 pixels wide and high, and no bigger than 1 MB.

## 2. Send it

1. Press **Fork** at the top of this repo, then **Create fork**.
2. In your fork, open the `games` folder and choose **Add file**, then **Upload files**.
3. Drag your whole folder in and press **Commit changes**.
4. Press **Contribute**, then **Open pull request**, then **Create pull request**.

A check looks at your files and says what to fix, if anything. Then someone from Candyland tries your game and adds it.
The page updates a few minutes later. To change your entry, send a new pull request the same way.

## Rules

- You made the game, or everyone who made it agrees. The picture is yours to use.
- The game doesn't ask players for passwords, payments or private details.
- Nothing hateful or illegal, and no real people without their permission.
- You keep all rights to your game. You let Candyland Labs show its name, picture and description.

## Your privacy

Everything here is public, including your GitHub username and the email address on your commits. To hide the address, turn
on **Keep my email addresses private** in GitHub under **Settings**, **Emails**, before you upload anything.
