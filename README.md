# Project Aces — F-16CM Block 40

The F-16 Fighting Falcon aircraft pack for Project Zomboid Build 42. It adds a flyable airframe, an interactive cockpit, ground servicing, and an aircraft that can be found and unpacked at compatible airfields.

## Documentation

Browse the [F-16 Wiki](https://github.com/i218/ZomboidAcesCore-F16cm-B40/wiki).

- [F-16 and Rafale loadouts in Ace Combat Zero, 7 and 8 (RU)](docs/ACE-COMBAT-LOADOUTS.ru.md)

- [F-16 operation and controls (RU)](docs/F16-OPERATIONS.ru.md)
- [F-16 stores, ammunition, cargo and maintenance (RU)](docs/F16-EQUIPMENT.ru.md)
- [Creating a Project Aces aircraft pack (RU)](https://github.com/i218/ZomboidAcesCore/blob/main/docs/AIRCRAFT-AUTHORING.ru.md)

## Downloads and requirements

Install [Project Aces Core](https://github.com/i218/ZomboidAcesCore) and the game ZIP from [Releases](https://github.com/i218/ZomboidAcesCore-F16cm-B40/releases). The separate sources ZIP contains approved source assets and build tools. The Core integration with Zombie Buddy enables the full flight experience. Assisted isometric flight is available without it.

## Release checks

From the repository root, run `python tests/VisualAssetTests.py` and `lua5.1 tests/IsometricRegistrationTests.lua` to check the generated isometric catalogue, its packaged assets and Java material registration. Both checks run before the release workflow packages a push.

Run **F-16 checks** from the GitHub Actions tab to execute the same checks without packaging or publishing a release.

For shader changes, run `tests/F16ShaderCheck.java` with a compatible JDK, the installed game's `projectzomboid.jar` on the classpath and `--enable-native-access=ALL-UNNAMED`. Pass the F-16 `42/media/shaders` directory and then Core's `42/media/shaders` directory. The check compiles and links each F-16 material in a hidden OpenGL window.

## License

See [permissions and third-party notices](LICENSE.md).
