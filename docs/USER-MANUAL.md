<!-- SPDX-License-Identifier: MIT OR Apache-2.0 -->

# Use the Fonts

For people who write, design or build a website. On Beonux the fonts are there already, and every app lists them.

## Which One to Take

| For | Take | Folder |
| :--- | :--- | :--- |
| Text on a screen, forms, small labels | Beonux Sans | [beonux-sans](../fonts/beonux-sans) |
| Titles | Beonux Display | [beonux-display](../fonts/beonux-display) |
| Long reading and quiet titles | Beonux Serif | [beonux-serif](../fonts/beonux-serif) |
| Terminals and code | Beonux Sans Mono | [beonux-sans-mono](../fonts/beonux-sans-mono) |
| Other scripts, symbols and emoji | Beonux Sans, with the name of the script | [beonux-sans-languages](../fonts/beonux-sans-languages) |

The [typography guide](TYPOGRAPHY.md) has sizes and weights.

## Put Them on Your Computer

Get the files first. **Code**, then **Download ZIP**, on [the page of this repository](https://github.com/beonux/beonux-fonts/tree/feat/v0.0.1) does it without Git.

- **Linux:** copy the `.ttf` files you want into `~/.local/share/fonts`, then run `fc-cache -f`.
- **macOS:** open a `.ttf` file and choose **Install**.
- **Windows:** right-click a `.ttf` file and choose **Install**.

Start the app again if it does not list them. To take a font away, delete its files, or remove it in Font Book or the font settings.

## On a Website

Take the `.woff2` files from [fonts/web](../fonts/web) and serve them from your own address:

```css
@font-face {
  font-family: "Beonux Sans";
  src: url("/fonts/NAME.woff2") format("woff2");
  font-display: swap;
}
```

## What You May Do

The fonts are under the SIL Open Font License. You may use them for anything, paid work too, and put them into documents, apps and websites. You may not sell a font by itself. A changed font needs another name than "Beonux". Keep the `OFL.txt` beside a font that you pass on.

## When Something Looks Wrong

Say in [an issue](https://github.com/beonux/beonux-fonts/issues) which letter, which font and which app, with a picture.
