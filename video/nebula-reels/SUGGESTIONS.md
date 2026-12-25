# Suggestions for the next version

From the review of the second version against Nebula 0.6.7, on 2026-12-24. A tick marks what the third or a later version applies. Times are those of the final film.

## Blocks publishing

- [ ] **109 to 116 s:** replace the placeholder "Gravação de tela entra aqui" with a real screen recording, about 7 s and vertical. Pair registration or a section would show the most. Keep the master in `captures/` and a copy in `public/`, because `Film.tsx` loads files with `staticFile`.
- [ ] **All scenes:** record the narration.
- [ ] **58 s:** decide between "laser" and "drone e SLAM" in the narration. There is no laser scan in the film.

## Changes, best value first

- [ ] **31 s:** name the product: "Nebula: a nuvem pode ser maior que a memória." The word "nebula" already appears in large type at 31 s; the title does not name it.
- [ ] **0 to 3 s:** first title at about 0.3 s instead of 4.5 s. The narration has to start earlier too, so decide it with the narration.
- [ ] **All scenes:** keep labels away from the top and bottom, where Instagram puts its own interface. Test a draft on a phone.
- [x] **65 s:** one survey moves to the other, as in Nebula: the drone survey to the SLAM survey, then its scale.
- [ ] **74 s:** colour ground, then vegetation, and only then label the rest "Construção". No automatic building step was found.
- [ ] **82 to 86 s:** replace the height and width lines with "georreferenciada, em mm/px". The export is a georeferenced PNG without dimensions.
- [ ] **91 to 94 s:** make the illustration look like Nebula's preset: lit points on white with black edges.
- [ ] **108 s:** add DXF to "Exportar".
- [ ] **120 s:** "um commit" instead of "uma mudança no código". The 845 dots include 16 merges and about 360 documentation or maintenance commits.
- [ ] **132 s:** "Windows e macOS" near "Link na bio".

## Before launch

- The installers are not signed: Windows and macOS warn on the first launch.
- Tests on real GPU hardware and on projects with more than 2 billion points are pending. Do not quote numbers for "maior que a memória".
- The flight video needs `ffmpeg` on the computer; without it Nebula writes an image sequence.

## Left out

Against the client decisions in `docs/design/video/GUIA.md`, section 2: a 30 to 40 s cut, and a stated resolution with a scale bar.
