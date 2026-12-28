# UI style guide

This guide records the current look of the kiosk UI, mainly from `kiosk_ui/index.html`, `kiosk_ui/styles.css` and `kiosk_ui/emoji.css`. Follow it when adding a screen, changing a component or redesigning the interface.

## Design principles

- The UI is a kiosk web app for a medical robot: clean, friendly, clear and easy to touch.
- The overall feeling is modern, bright, soft and trustworthy, with little decoration.
- Users can be patients, doctors or hospital staff, so controls must be large, quick to read and hard to confuse.
- UI text is short, direct and in Vietnamese.

## Main colors

Use teal and light blue on a white or very light background.

```css
:root {
  --page-bg: #eaf5f6;
  --paper: #ffffff;
  --surface: #f6fbfb;
  --surface-strong: #e2f3f4;
  --ink: #102a34;
  --muted: #52707a;
  --line: #c7dde0;
  --accent: #0f9b9a;
  --accent-strong: #077a83;
  --accent-soft: #d9f4f2;
  --blue: #2177d1;
  --danger: #d92d20;
  --success: #098f61;
}
```

Rules:

- Backgrounds are white or very pale teal. Do not use a dark background.
- The main color is teal `#0f9b9a`. Use the darker teal `#077a83` for primary states.
- Main text is near-black teal `#102a34`. Secondary text is `#52707a`.
- Errors and warnings use red `#d92d20`. Success uses green `#098f61`.
- Blue `#2177d1` is available for map details, routes and secondary information.

## Background and app frame

- The whole app sits in `.robot-frame` with a 16:9 ratio, like the screen mounted on the robot.
- The outer frame has a dark teal border `#0c2c35`, very large rounded corners and a deep shadow.
- The page background has a light teal gradient and a faint grid texture.
- On portrait and mobile screens, remove the frame border and set the radius to `0` so the app fills the screen.

```css
.robot-frame {
  aspect-ratio: 16 / 9;
  border: clamp(10px, 1.2vw, 18px) solid #0c2c35;
  border-radius: clamp(34px, 3vw, 58px);
  background: var(--paper);
  box-shadow: 0 28px 70px rgba(21, 73, 83, 0.18);
}
```

## Typography

- Main font stack: `"Segoe UI", Tahoma, Arial, "Noto Sans", "Helvetica Neue", sans-serif`.
- Text is large and bold, to suit a touch screen.
- Main headings use font weight `800` to `850` with a tight line height of `0.98` to `1.05`.
- Subtitles and body text use font weight `600` to `750` in `--muted`.
- Eyebrow labels are uppercase, font weight `850` to `900`, in `--accent-strong`.
- Avoid small text. The UI must be readable from a distance.

## Layout

- Use CSS Grid for the main layout.
- The home screen has three areas: the header with logo and clock, the main content with the primary button, and a row of secondary actions.
- Buttons and tiles usually have an icon and text. The icon sits in a rounded square.
- Sub-screens use `.screen-panel`: a slightly transparent white panel with a thin border and a soft shadow.
- Use `clamp()` for padding, gaps, font sizes and icon sizes, so the UI scales with the kiosk screen.
- On mobile and portrait screens, collapse to one column and use the full viewport.

## Components

### Primary button

- Large, with a teal gradient, white text and a very large radius.
- On hover it rises slightly with `translateY(-2px)` and gets a stronger shadow.
- Use it for the most important action on the screen, for example *Lấy thuốc* ("Get medicine").

```css
background: linear-gradient(135deg, var(--accent), var(--accent-strong) 62%, #045861);
border-radius: 42px;
box-shadow: 0 24px 48px rgba(7, 122, 131, 0.28);
```

### Action tile

- Nearly transparent white background, `rgba(255, 255, 255, 0.86-0.94)`.
- `--line` border, `30px` radius and a soft shadow.
- The icon slot uses `--surface-strong` with a `22px` radius.
- The text has a large bold `strong` line and a short description in `small`.
- Used for voice mode, the guide, the doctor area, the map, manual code entry and QR scanning.

### Panel and modal

- A panel floats above the background with generous inset and padding.
- Slightly transparent white background, thin border and soft shadow.
- The close button is a pale red square with the Close icon and a `22px` radius.
- The panel header has an uppercase label and a large heading.

### Forms and settings

- Inputs and selects are tall, with a `20px` radius and a very pale teal background.
- Focus uses a teal border and a light glow.
- Settings are split into separate cards. Each card has an uppercase label and a bold title.
- The footer has a white or gray secondary button and a teal primary button.

### Voice overlay

- Full-screen overlay with a teal and white gradient.
- A large, recognizable robot face with gentle animation: breathing, blinking, pupil movement and talking.
- The voice state is set through `data-state`: `idle`, `listening`, `processing`, `speaking` or `error`.
- The status text is very large, with a smaller transcript below it.

## Robot face

The face in this app is neither a Unicode emoji nor a flat icon. It is a robot mascot drawn with HTML and CSS in the center of the voice overlay, with eyes, brows, cheeks, a mouth and small expression marks.

Keep these qualities:

- Cute but still clean and technical, to suit a medical robot.
- Large eyes and a clear expression, so that it looks like it is listening.
- Teal and cyan as the main colors, with a little pink on the cheeks.
- Not a childish cartoon, no heavy 3D style and no default yellow emoji.
- Very large and central on the voice screen. Other UI must not cover it.

### Structure

- `.voice-emoji`: large container with an aspect ratio of about `1.45` and a soft `drop-shadow`.
- `.bot-face`: wide transparent face with asymmetric rounded corners, shaped like a robot head.
- `.bot-eye`: two large round eyes, very pale teal, with a white highlight and an inner shadow.
- `.bot-pupil`: round pupil with several radial gradients, a dark center and a glowing teal rim.
- `.bot-brow`: glowing cyan brow line, slightly tilted to show emotion.
- `.bot-cheek`: pink radial-gradient cheeks with a light blur and medium-high opacity.
- `.bot-mouth`: dark pink-red mouth with a gray-teal border, animated while speaking.
- `.bot-expression-mark`: cyan marks on both sides of the eyes, used sparingly.

### Face colors

```css
/* Cyan/teal glow */
#47eee5;
#7df5f5;
#82f5f4;
#ccfffb;

/* Eye and neutral details */
#f9fcff;
#030812;
#6d8087;
#6e858e;

/* Cheek and mouth */
#ff7f9d;
#ff7894;
#642539;
#351823;
```

Color rules:

- Prefer bright cyan or teal for the eyes and brows, to match the brand color.
- Pink cheeks are only an accent and must not become a main color.
- The mouth is dark pink or red, so that people can see when the robot is speaking.
- The glow is soft, never harsh neon.

### Expressions

Use `data-state` on `.voice-overlay` and `data-expression` on `.voice-emoji`.

- `idle`: happy and friendly, status *Sẵn sàng nghe* ("Ready to listen").
- `listening`: gentle breathing and brighter eyes, as if concentrating.
- `processing`: gentle up-and-down movement and a neutral mouth, as if thinking.
- `speaking`: gentle breathing, brighter cheeks and an animated mouth.
- `error`: brows change direction and the mouth looks sad, but the tone stays gentle.

Add new expressions only when they are needed, and base them on `happy`, `neutral` or `sad`.

### Animation

Keep the animations light and slow:

- `voiceBreath`: small scale change, about `1 -> 1.035 -> 1`.
- `voiceThink`: moves up by about `8px` while processing.
- `botNaturalLook`: slow pupil movement that makes the robot look alive.
- `botFocusLook`: slightly brighter eyes while listening or processing.
- `botBlink`: an occasional blink, about every `7s`.
- `botCheekIdle` and `botCheekBloom`: small changes in cheek opacity and blur.
- `botLipTalk`: changes the width and height of the mouth while speaking.

Motion rules:

- Motion should make the robot feel alive without distracting the user.
- Apart from the mouth while speaking, avoid fast continuous animation.
- Always respect `prefers-reduced-motion: reduce`.

### Markup

Keep this structure if the face has to be rebuilt:

```html
<div id="voiceEmoji" class="voice-emoji" data-expression="happy" aria-hidden="true">
  <div class="bot-face">
    <span class="bot-brow bot-brow-left"></span>
    <span class="bot-brow bot-brow-right"></span>
    <span class="bot-expression-mark bot-expression-mark-left"></span>
    <span class="bot-expression-mark bot-expression-mark-right"></span>
    <span class="bot-cheek bot-cheek-left"></span>
    <span class="bot-cheek bot-cheek-right"></span>
    <div class="bot-eye bot-eye-left">
      <span class="bot-pupil"></span>
    </div>
    <div class="bot-eye bot-eye-right">
      <span class="bot-pupil"></span>
    </div>
    <span class="bot-mouth"></span>
  </div>
</div>
```

### What to avoid

- Do not replace the face with a default yellow emoji.
- Do not use a raster mascot unless it is necessary. The CSS face is easier to animate by state.
- Do not add many small details to the face, because the kiosk is read from a distance.
- Do not make the eyes or materials too realistic. The face stays flat and soft with a light glow.
- Do not shrink the face to a small icon. It is the main character of the voice overlay.

## Icons and assets

- Use the PNG icons in `kiosk_ui/assets/Icon`.
- Icons in use: `Back.png`, `Close.png`, `Data.png`, `Doctor.png`, `Done.png`, `huong_dan.png` (guide), `logo-3i.png`, `Map.png`, `Mic.png`, `Next.png`, `Play.png`, `QR.png` and `Setting.png`.
- An icon always sits in a 1:1 slot with `object-fit: contain`.
- Provide a text or simple character fallback in case an icon fails to load.

## Radius and shadow

```css
--radius-xl: 42px;
--radius-lg: 30px;
--radius-md: 18px;
--shadow: 0 28px 70px rgba(21, 73, 83, 0.18);
--soft-shadow: 0 16px 36px rgba(20, 68, 78, 0.12);
```

Rules:

- Large rounded corners are part of the app's identity.
- Shadows are soft and tinted teal-gray. Avoid heavy black shadows.
- Small cards use `--soft-shadow`. The app frame uses `--shadow`.

## Motion and interaction

- Transitions are short and soft: `160ms - 180ms ease`.
- Hover raises cards and buttons by `-2px`.
- A pressed keypad key may move down by `1px`.
- The loading indicator is a teal spinner with 12 bars.
- Support `prefers-reduced-motion: reduce`.

## Responsive behavior

- Landscape and kiosk: keep the 16:9 ratio and center the app in the viewport.
- Portrait and mobile: full viewport, no outer border, all grids in one column.
- On small screens, the settings grid becomes one column and the panel scrolls.
- Use `minmax(0, 1fr)`, `clamp()` and `min()` to prevent text overflow.

## Do and don't

Do:

- Use teal, white and pale teal as the main colors.
- Make buttons large, clear and easy to touch.
- Pair icons with text for actions.
- Keep text short and direct.
- Use slightly transparent white cards and panels with soft shadows.
- Keep headings large and bold, so they can be read from a distance.

Don't:

- Switch to a dark theme.
- Use purple, orange or black gradients as main colors.
- Add decoration beyond the grid and the light background gradient.
- Use small buttons, thin text or targets that are hard to touch.
- Break the 16:9 kiosk frame in `kiosk_ui`.
- Use small or sharp corners on main components.

## Templates for new components

A new action button:

```html
<button class="home-tool" type="button">
  <span class="icon-slot home-icon-slot">
    <img src="/robot/static/assets/Icon/YourIcon.png" alt="" data-optional-icon />
  </span>
  <span>
    <strong>Short title</strong>
    <small>One-line description</small>
  </span>
</button>
```

A new sub-screen:

```html
<section class="screen" data-screen="new-screen">
  <div class="screen-panel">
    <button class="close-button" type="button" data-close aria-label="Đóng">
      <img src="/robot/static/assets/Icon/Close.png" alt="" data-optional-icon />
      <span aria-hidden="true">×</span>
    </button>
    <header class="screen-header">
      <p>Feature group</p>
      <h2>Screen title</h2>
    </header>
  </div>
</section>
```

## Short version

Key phrases to remember: `medical kiosk`, `touch-first`, `teal soft UI`, `large bold Vietnamese typography`, `white translucent cards`, `rounded robot frame`, `icon + text action tiles`, `calm clinical technology`.
