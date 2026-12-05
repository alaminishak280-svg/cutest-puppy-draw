# Strategy

## The judge

An AI judge compares two puppy images at a time and picks the cuter one
at first glance, weighing in order: cuteness at first glance, craft
(composition, colour, detail), originality, and fit to the theme. Every
game is played in both orders, and the margin (1 to 5) decides how much
a win is worth. So the image must win instantly, at a glance, not after
study.

## Design choices

- **Front-facing, centred, filling the frame.** The puppy's face is the
  whole picture. A judge sees the eyes, nose and ears in the first
  instant, with nothing to search for.
- **Oversized eyes.** Big dark round eyes with two white highlights each
  are the single strongest "aww" signal in cartoon animals. They sit
  high and wide on the face, with gentle raised brows above them.
- **Floppy ears.** Long dark-brown ears droop down both sides of the
  head and frame the face. They are the most puppy-like feature after
  the eyes, so they are large and unmissable.
- **A heart-shaped nose and a peeking tongue.** The nose is built from
  two circles and a triangle so it reads as a little heart. The tiny
  pink tongue under the "w" mouth adds playfulness without clutter.
- **Warm, soft palette.** Golden fur, cream muzzle and chest, warm cream
  background with a peach sun disc. Nothing harsh, nothing dark: the
  whole image feels gentle.
- **Small crafted details.** Blush cheeks, a red collar with a gold
  heart tag, toe lines on the front paws, floating hearts, sparkles and
  a paw print in the corner. These reward a second look and lift the
  craft score without distracting from the face.
- **Clean vector-cartoon style.** Flat colours with darker outlines,
  drawn at 2x supersampling and downsampled, so edges are smooth and
  the image reads sharply at any size, including a small thumbnail in a
  side-by-side comparison.

## What was avoided

- No text in the image: the puppy speaks for itself, and text would
  compete with the face for the judge's first glance.
- No cluttered scene: no furniture, grass, or background characters.
  One puppy, one background disc, a few floating hearts.
- No photorealism attempt: a clean cartoon is more reliably cute in
  code than a muddy almost-real dog.
