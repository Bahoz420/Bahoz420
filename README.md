<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <img src="assets/hero-light.svg" width="100%" alt="Mahere, founder of Fluxera. I design and build privacy-first apps for iPhone and Android, from the model on the device to the backend at the edge.">
</picture>

I run [Fluxera](https://fluxera.us), a small software studio that builds its own apps and software for clients. I take an app the whole way: interface, native code, on-device models, the backend at the edge and the store listing. With my team partner [Canni](https://github.com/Canni22) I run [Code Labor](https://code-labor.com), where we built Lumino and other projects together. Canni made most of Lumino's design and all of its sounds.

## What leaves the phone

Most of what I build runs on the device. Each diagram shows where that line is and what crosses it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/velum-dark.svg">
  <img src="assets/velum-light.svg" width="100%" alt="Velum. On the phone: the photo library is read through the Photos framework, SigLIP 2 computes one embedding per photo with Core ML on the Neural Engine, a SQLite index keeps every photo checked once, small linear category heads decide, and hits move to the Hidden album protected by Face ID. Off the phone: nothing. Only retrained heads, a few KB of JSON, come in over the air.">
</picture>

[**Velum**](https://velum.fluxera.us) finds the photos on an iPhone that not everyone should see and moves them into the Hidden album that iOS protects with Face ID. The classifiers are our own: linear heads on SigLIP 2, trained from openly licensed images in our own pipeline, running through Core ML on the Neural Engine. [App Store](https://apps.apple.com/app/id6822656401)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/appxpose-dark.svg">
  <img src="assets/appxpose-light.svg" width="100%" alt="AppXpose. On the phone: the APK and manifest are read in-process, DEX extraction runs in parallel, 270+ tracker signatures decide by pattern matching, results land in a local App Index. Only HMAC-signed match results without personal data cross to the edge, where a Cloudflare Worker with D1 computes a deterministic pre-score and Claude explains the findings without deciding. The report and new tracker signatures, confirmed across devices, come back.">
</picture>

[**AppXpose**](https://appxpose.app) unpacks an app on your Android phone and matches its code against 270+ tracker signatures. Pattern matching decides, the language model only explains. New trackers are confirmed across many devices and reach every phone without an app update. On iPhone it reads the App Privacy Report instead. [App Store](https://apps.apple.com/app/id6832552962) and [Google Play](https://play.google.com/store/apps/details?id=com.appxpose.app)

Also live: [**Lumino**](https://lumino.fluxera.us), a cosmic pet for iPhone that Canni and I built at Code Labor, drawn with Skia on the UI thread and translated into twenty languages. [App Store](https://apps.apple.com/app/id6818081961)

## Open source

[**ReNotify**](https://github.com/Bahoz420/ReNotify-App-OpenSource) keeps every notification on Android, including the ones you swiped away, and puts any of them back with its original time and icon. Every feature is free, no ads, GPLv3, with signed APKs on the releases page. Kotlin, Jetpack Compose, Room. [Google Play](https://play.google.com/store/apps/details?id=com.renotify.android)

## How I work

- **On the device first.** If data does not need to leave the phone, it stays there. Velum has no server at all.
- **Rules decide, models explain.** Where a result has to be right, code decides. A language model only puts it into words.
- **Updates without a store release.** Model heads, tracker signatures and game updates reach phones over the air.
- **Stores as code.** Listings, screenshots, in-app events and ad campaigns go through the App Store Connect and Apple Ads APIs from scripts.
- **Security tooling of my own.** Every repository is scanned for leaked secrets each night, and AI agents on my machine work behind a guard that logs and flags their tool calls.

## Stack

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/stack-dark.svg">
  <img src="assets/stack-light.svg" width="100%" alt="Stack, grouped by where it runs. On the phone: Android with Kotlin, Jetpack Compose, Room, Hilt and Glance; iPhone with Swift, Core ML, StoreKit and background tasks; cross-platform with Expo, React Native, Skia and Reanimated; on-device ML with SigLIP 2 embeddings and our own heads. At the edge: Cloudflare Workers, D1, R2 and Pages; Astro, React and TypeScript; Claude for explanations only. Around it: Python, Node.js, GitHub Actions, EAS Build and Update, App Store Connect API.">
</picture>

## Activity

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/activity-dark.svg">
  <img src="assets/activity-light.svg" width="100%" alt="Contributions over the last year, one bar per week, private repositories included.">
</picture>

## Contact

Write to dev@fluxera.us or find me on [X](https://x.com/Mahere_Fluxera). The studio is at [fluxera.us](https://fluxera.us).
