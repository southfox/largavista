# Largavista roadmap

Proof of concept for iOS and Android, scoped to Bariloche. Efforts for M1–M6 are the concept's rough single-platform prototype estimates for an experienced developer; building Android in parallel adds roughly as much again, minus the shared geo spec and fixtures. M0 is new to this plan.

| Milestone | Effort | Goal |
|---|---|---|
| M0 Foundation | 2–3 days | Repository, both app skeletons, CI, and the Ventus dependency on iOS and Android. |
| M1 Sensors | 2–3 days | Camera, GPS, altitude, compass and orientation on both platforms, with honest accuracy figures. |
| M2 Projection | 3–5 days | Geographic objects around the user projected onto the camera view. |
| M3 Selection and object info | 2–3 days | Zoom as an information filter, tapping a label, and the object details sheet. |
| M4 Routes and Windguru | 3–5 days | Reach mode (mapped routes) and Wind at the destination via Ventus. |
| M5 Terrain and offline | 5–10 days | Line-of-sight with a terrain model, offline region packs, the companion map and heading calibration. |
| M6 Meet mode | 3–5 days | Friends who voluntarily share their position appear in the camera view. |
| M7 Field validation (Bariloche) | ongoing | On-site tests that decide whether the POC works outdoors. |
| M8 Web funnel and App Clip | 3–5 days | The web is only a door into the native apps: a landing page, an iOS App Clip with a taste of the camera view, and a straight path to the App Store and Google Play. |
| M9 Wearables (reduced mode) | spikes, 2–4 days each | Reduced Largavista for devices that don't yet let apps draw in front of the eyes: answer by voice or on a small screen. |

## M0 Foundation

Repository, both app skeletons, CI, and the Ventus dependency on iOS and Android.

- **iOS app skeleton and LargavistaGeo package** (iOS): Create the SwiftUI app and a local `LargavistaGeo` Swift package for the projection engine, following the Ventus layout.
- **Android app skeleton and :geo module** (android): Create the Compose app and a pure-Kotlin `:geo` module for the projection engine, mirroring the Ventus Android setup.
- **Use VentusCore for Windguru on iOS** (iOS, windguru): Depend on `github.com/southfox/ventus` via SwiftPM and use its Windguru client instead of reimplementing it.
- **Reuse the Ventus Windguru client on Android** (android, windguru): The Ventus Android Windguru client lives inside its `:app` module (`org.forescoop.ventus.data`). It needs to become a library module Largavista can consume.
- **CI for iOS and Android** (ci, iOS, android): Build and test both apps on every pull request, reusing the Ventus workflows where possible.
- **Bariloche reference dataset and test fixtures** (geo-engine, data): A small, versioned set of known points around Bariloche shared by the iOS and Android geo tests, so both engines produce the same numbers.

## M1 Sensors

Camera, GPS, altitude, compass and orientation on both platforms, with honest accuracy figures.

- **Camera preview with known field of view (iOS)** (iOS): Full-screen AVFoundation preview and the horizontal/vertical field of view for the active lens and zoom.
- **Camera preview with known field of view (Android)** (android): CameraX preview and the field of view from camera characteristics.
- **Position, altitude and heading (iOS)** (iOS): CoreLocation for position, altitude and true heading; CoreMotion for attitude.
- **Position, altitude and heading (Android)** (android): FusedLocationProvider for position, rotation vector sensor for attitude, magnetic declination for true north.
- **Sensor debug HUD** (iOS, android, ui): A toggleable overlay with raw values so field tests can tell sensor error from projection error.

## M2 Projection

Geographic objects around the user projected onto the camera view.

- **Overpass query and regional cache** (data): Fetch peaks, islands, lakes, glaciers, refuges and viewpoints within a radius and cache them per region.
- **ENU projection engine (LargavistaGeo)** (iOS, geo-engine): WGS84 → ECEF → local East-North-Up, then azimuth/elevation and screen projection.
- **ENU projection engine (:geo, Kotlin)** (android, geo-engine): Same engine in Kotlin, validated against the same fixtures as iOS.
- **Camera label overlay** (iOS, android, ui): Labels with name, elevation and distance pinned to their objects and following the phone smoothly.
- **Label decluttering** (geo-engine, ui): Too many labels overlap at wide angles. Rank by prominence and distance and stack vertically.

## M3 Selection and object info

Zoom as an information filter, tapping a label, and the object details sheet.

- **Zoom as an information filter** (iOS, android, ui): Zooming narrows the FOV and progressively removes unrelated labels, revealing smaller ones near the centre.
- **Object details sheet** (iOS, android, ui): Tap a label to open its sheet: elevation, distance, bearing, line of sight, and actions.
- **Wikidata enrichment** (data): Short description, country and image credit from Wikidata via the OSM `wikidata` tag.
- **Border uncertainty near AR–CL boundary** (safety, geo-engine): Near the international boundary, show uncertainty instead of claiming one country.

## M4 Routes and Windguru

Reach mode (mapped routes) and Wind at the destination via Ventus.

- **Routing client (OpenRouteService)** (data): Hiking routes to a selected object: distance, climb, estimated time, difficulty. GraphHopper as fallback.
- **Reach overlay** (iOS, android, ui): Draw the route into the camera view and show the Reach sheet.
- **Wind at the destination (iOS)** (iOS, windguru): Windguru forecast for the selected object's coordinates through VentusCore.
- **Wind at the destination (Android)** (android, windguru): Same as iOS using the Ventus Android core module.
- **Route safety copy** (safety): Copy and UI rules so a mapped trail is never presented as open or safe.

## M5 Terrain and offline

Line-of-sight with a terrain model, offline region packs, the companion map and heading calibration.

- **DEM tiles and line-of-sight** (geo-engine, data): Hide objects behind terrain using a digital elevation model (OpenTopography / Copernicus GLO-30).
- **Offline Bariloche region pack** (data): One download with objects, DEM, routes and map tiles for the POC area.
- **Companion map with field-of-view cone** (iOS, android, ui): MapLibre map showing position, FOV cone, objects and borders.
- **Skyline heading calibration** (geo-engine, ui): Generate the terrain skyline for the current view and let the user align it to correct compass error.

## M6 Meet mode

Friends who voluntarily share their position appear in the camera view.

- **Firebase project and sharing model** (data, safety): Minimal backend for opt-in position sharing with expiry.
- **Meet overlay and sheet** (iOS, android, ui): Show shared friends as pins with distance, direction and freshness.
- **Background sharing** (iOS, android): Keep sharing while the app is in the background, within platform rules.

## M7 Field validation (Bariloche)

On-site tests that decide whether the POC works outdoors.

- **Field test: Cerro Campanario** (field-test): Identify mountains, islands and lakes from the summit viewpoint.
- **Field test: Cerro Catedral** (field-test): Identify destinations, refuges and available trails from the base.
- **Field test: Nahuel Huapi shore** (field-test): Identify destinations from the shore and explore wind conditions.
- **Accuracy report** (field-test, geo-engine): Summarise measured errors per platform and device and decide on next steps.

## M8 Web funnel and App Clip

The web is only a door into the native apps: a landing page, an iOS App Clip with a taste of the camera view, and a straight path to the App Store and Google Play.

- **Landing page that routes to the native apps** (web): A small site whose only job is to send people to the right store, with a short demo of what Largavista does.
- **iOS App Clip: identify what you're looking at** (iOS, app-clip): A lightweight App Clip that opens the camera, labels the main peaks and islands around one viewpoint, and invites the user to install the full app.
- **App Clip Codes and QR signs at Bariloche viewpoints** (app-clip, field-test): Invocation URLs per viewpoint (Cerro Campanario, Cerro Catedral, Puerto Pañuelo) printed as App Clip Codes / QR codes.
- **Android path without Instant Apps** (android, web): Google Play Instant was shut down in December 2025, so Android has no App Clip equivalent. Decide the Android funnel.

## M9 Wearables (reduced mode)

Reduced Largavista for devices that don't yet let apps draw in front of the eyes: answer by voice or on a small screen.

- **Direction query API for reduced modes** (geo-engine): Given position and a heading, return the few objects in a narrow cone, ranked and phrased for voice or a watch screen. Shared by every wearable mode.
- **AirPods head-tracked audio mode (iOS)** (iOS, wearables): Turn your head and hear what you're facing. Head attitude from AirPods, absolute north from the phone's compass.
- **Apple Watch point-to-identify** (watchOS, wearables): Raise the wrist toward a peak; the watch shows what lies that way. Digital Crown steps through objects in the cone.
- **Meta glasses spike (Wearables Device Access Toolkit)** (iOS, android, wearables): The toolkit (public preview) streams the glasses' camera to the phone app; it does not let apps draw on the Ray-Ban Display HUD. Answer through the glasses' audio.
- **Android XR glasses spike (Jetpack Projected)** (android, wearables): Android XR SDK has augmented-experience APIs for audio and display glasses, projected from the phone app. Prototype a minimal label/voice experience.

## Out of scope for the POC

Accounts, subscriptions, AI, continuous live tracking, Air mode, and AR in the browser (the web only routes people to the native apps, M8). Full AR on glasses waits until a platform lets apps draw in front of the eyes; until then M9 covers voice and watch modes. Vision Pro is out while its main-camera access is enterprise-only. Geography mode beyond border uncertainty, and Water mode beyond wind at the destination, come after field validation.
