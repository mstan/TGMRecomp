# Tetris The Grand Master

A basic native PC stand-up of **Tetris The Grand Master**, demonstrating the
[Sony ZN-2 recompiler](https://github.com/mstan/sonyzn2).

This is an early proof-of-concept player with limited compatibility and polish.

## Gameplay

![TGM gameplay](docs/screenshots/tgm-gameplay-01.png)

![TGM gameplay](docs/screenshots/tgm-gameplay-02.png)

![TGM gameplay](docs/screenshots/tgm-gameplay-03.png)

## Play on Windows

Download the Windows player ZIP from [Releases](https://github.com/mstan/TGMRecomp/releases),
extract it, and run `TGMRecomp.exe`.

Select your original TGM game ROM archive, matching ZN-2 BIOS archive and QSound
firmware in the launcher, then press **Play**. The player ships compiled game
code; these original inputs are required to run it.

## About this project

TGM is the first supported title in the ZN-2 ecosystem. This repository contains
the game consumer; shared board support and developer tools live in
[sonyzn2](https://github.com/mstan/sonyzn2).

## License

See [LICENSE](LICENSE). Tetris The Grand Master is the property of its respective rights holders.
