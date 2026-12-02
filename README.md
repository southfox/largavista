<h1 align="center">Largavista</h1>

<p align="center">Explore the world by pointing at it.</p>

<p align="center">
  <img src="https://img.shields.io/badge/platforms-iOS%20%7C%20Android-lightgrey" alt="Platforms">
  <img src="https://img.shields.io/badge/status-proof%20of%20concept-orange" alt="Status">
  <a href="LICENSE"><img src="https://img.shields.io/github/license/southfox/largavista" alt="License"></a>
</p>

Largavista is a camera-first geospatial explorer for iOS and Android. Point the phone at the landscape and it names what you see (peaks, islands, lakes, glaciers, refuges), tells you how far away it is, whether a mapped route reaches it, what the wind is doing there, and where friends who chose to share their position are.

**Point → Identify → Understand → Navigate → Connect.** The camera is the main interface; the map is the companion.

## Status

Proof of concept, scoped to **San Carlos de Bariloche and Nahuel Huapi** for field testing (Cerro Campanario, Cerro Catedral, the Nahuel Huapi shore). No accounts, subscriptions or AI in the first POC.

- Roadmap and milestones: [docs/ROADMAP.md](docs/ROADMAP.md) · [GitHub milestones](https://github.com/southfox/largavista/milestones) · [Project board](https://github.com/users/southfox/projects/6)
- Mockups: [view in the browser](https://southfox.github.io/largavista/mockups/) (GitHub Pages) · [source](docs/mockups/index.html). iOS/Android switch and iPhone Duo layouts.

## How it works

No AI is needed to start. Five inputs drive the projection: GPS position, altitude, compass heading, device attitude (pitch/roll) and the camera's field of view.

1. Fetch geographic objects around the user (OpenStreetMap via Overpass, cached per region).
2. Convert them to a local East-North-Up frame.
3. Compute azimuth and elevation angle for each object.
4. Drop objects hidden by terrain (DEM line-of-sight).
5. Project the visible ones onto the camera frame and keep them in place as the phone moves.

Compass error grows with distance (3° at 10 km ≈ 524 m sideways), so a later milestone adds skyline matching to correct heading.

## Platforms and Ventus

| | iOS | Android |
|---|---|---|
| UI | SwiftUI | Jetpack Compose |
| Position / heading | CoreLocation, CoreMotion | FusedLocationProvider, SensorManager rotation vector |
| Camera | AVFoundation (ARKit optional) | CameraX (ARCore optional) |
| Maps | MapLibre Native | MapLibre Native |
| Windguru forecasts | `VentusCore` from [southfox/ventus](https://github.com/southfox/ventus) via SwiftPM | Ventus core module from [southfox/ventus](https://github.com/southfox/ventus) via Gradle |

Windguru access is **not** reimplemented here: both apps reuse the Ventus clients. On iOS that depends on Ventus extracting `VentusCore` (southfox/ventus#221); on Android it needs the Windguru client moved out of Ventus's `:app` module into a library module.

ARKit geo-tracking is deliberately not a requirement: it depends on Apple localization imagery and network access that remote Patagonia may not have.

## Layout

```
iOS/        SwiftUI app + LargavistaGeo package (projection engine)
Android/    Compose app + :geo module
docs/       Roadmap, concept notes, mockups
```

## Safety

A direct bearing is not a route. A mapped trail is not necessarily open or safe, especially in winter, on glaciers or near international borders. Shared positions are opt-in, timestamped and marked when stale. Air mode, if ever built, is situational information only, never flight guidance.

## License

MIT, see [LICENSE](LICENSE).
