export const CHANGELOG = [
  {
    version: "1.0.4",
    date: "2026-12-14",
    changes: [
      "Logo position now has an Anchor: Left edge, Centre or Right edge. When you change the logo Size, it grows away from that point, so a centred logo stays centred. Themes you built before keep their current position.",
      "Centre horizontally and Centre on screen now set the anchor to Centre.",
    ],
  },
  {
    version: "1.0.3",
    date: "2026-12-09",
    changes: [
      "New Themes now get lowercase IDs in the form author_themename, and the Mod ID ends in _42. Their folders and files are lowercase too, so they work on Linux and Steam Deck. Themes you built before keep their IDs and names.",
      "Added an Author tag field. The Theme ID uses the first 12 letters and digits of your Author name, and a note tells you when it was shortened.",
      "A new Theme must have an Author, and the default Theme name is no longer accepted, so two Themes cannot share an ID.",
      "New Themes name their fonts, music and licence files by type (font_1, music_1), which keeps file paths short enough for Windows.",
      "Fixed the desktop tool deleting workshop.txt when it rebuilt a Theme.",
      "The preview now says it does not play Videos.",
      "Added a link to report a bug or send feedback to the web Builder's Help.",
    ],
  },
  {
    version: "1.0.2",
    date: "2026-12-04",
    changes: [
      "Added a Sequential playback option to offer, preselect or force playing your music tracks in order. Needs Menu Theme Framework 1.0.4.",
      "Added an option to colour the border of the cards. Needs Menu Theme Framework 1.0.4.",
      "Generated Themes no longer add a load order setting to mod.info.",
    ],
  },
  {
    version: "1.0.1",
    date: "2026-11-30",
    changes: [
      "Added button text colour, with a second colour for text on the Inverted Hover box.",
      "Added a colour for the card hover outline.",
      "Added an option to show the Strip bar behind the Carousel.",
      "Added the Raised Button Layout, which moves the Zomboid button list up towards the middle of the screen.",
      "Added Stacked Horizontal Button Offset, to move the Stacked layout's buttons left or right.",
      "Added an option to hide the main menu logo by default.",
      "Added Logo Stroke, an outline around the logo with your choice of colour and thickness.",
      "Added a colour and opacity for the hover box.",
      "The preview now shows the hover box on the Strip and Carousel.",
      "Added clickable links and pictures to the Credits tab.",
      "The 'Built with Menu Theme Builder' credit is now a link to the Builder.",
      "Card caption bars now sit inside the card border.",
      "The preview now shows Menu Theme Framework's new default arrows.",
      "Added a warning when dark button text may be unreadable on the Strip or Carousel layout.",
      "Fixed the load order setting written to mod.info.",
    ],
  },
  {
    version: "1.0.0",
    date: "2026-11-25",
    changes: [
      "Initial release.",
    ],
  },
];
